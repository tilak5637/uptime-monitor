import time
import urllib.error
import urllib.request
from db import get_conn, init_db

FAILURE_THRESHOLD = 3
TIMEOUT_SECONDS = 5

DEFAULT_TARGETS = [
    ("Example Site", "https://example.com"),
    ("GitHub API", "https://github.com"),
    ("Test 500 Endpoint", "https://httpbin.org"),
]

def seed_targets():
    with get_conn() as conn:
        for name, url in DEFAULT_TARGETS:
            conn.execute(
                "INSERT OR IGNORE INTO targets (name, url) VALUES (?, ?)",
                (name, url),
            )

def ping_url(url):
    start = time.perf_counter()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "UptimeMonitor/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            code = resp.getcode()
            latency = round((time.perf_counter() - start) * 1000, 1)
            return code, latency, 200 <= code < 400, None
    except urllib.error.HTTPError as exc:
        latency = round((time.perf_counter() - start) * 1000, 1)
        return exc.code, latency, False, f"HTTP {exc.code}"
    except Exception as exc:
        latency = round((time.perf_counter() - start) * 1000, 1)
        return None, latency, False, str(exc)

def run_once():
    with get_conn() as conn:
        targets = conn.execute("SELECT * FROM targets").fetchall()
        for target in targets:
            code, latency, ok, error = ping_url(target["url"])
            conn.execute(
                """
                INSERT INTO checks (target_id, status_code, latency_ms, ok, error)
                VALUES (?, ?, ?, ?, ?)
                """,
                (target["id"], code, latency, int(ok), error),
            )

            if ok:
                failures = 0
                new_status = "UP"
                if target["status"] == "DOWN":
                    print(f"RECOVERED: {target['name']} ({latency} ms)")
            else:
                failures = target["consecutive_failures"] + 1
                new_status = (
                    "DOWN" if failures >= FAILURE_THRESHOLD else target["status"]
                )
                if failures == FAILURE_THRESHOLD:
                    print(
                        f"ALERT DOWN: {target['name']} failed "
                        f"{FAILURE_THRESHOLD} times ({error})"
                    )

            conn.execute(
                """
                UPDATE targets
                SET consecutive_failures = ?, status = ?
                WHERE id = ?
                """,
                (failures, new_status, target["id"]),
            )
            print(f"{target['name']}: code={code} latency={latency}ms status={new_status}")

if __name__ == "__main__":
    init_db()
    seed_targets()
    run_once()
