import json
from db import get_conn

def build_report():
    with get_conn() as conn:
        rows = conn.execute("SELECT t.name, t.url, t.status, COUNT(c.id) AS total_checks, ROUND(AVG(c.ok)*100, 2) AS uptime_pct, ROUND(AVG(c.latency_ms), 1) AS avg_latency_ms FROM targets t LEFT JOIN checks c ON c.target_id = t.id GROUP BY t.id ORDER BY t.name").fetchall()
    return [dict(r) for r in rows]

if __name__ == "__main__":
    print(json.dumps(build_report(), indent=2))
