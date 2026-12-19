import os
import unittest
from unittest.mock import patch
import db
import monitor
import report

class UptimeMonitorTests(unittest.TestCase):
    def setUp(self):
        db.DB_PATH = "test_uptime.db"
        if os.path.exists(db.DB_PATH):
            os.remove(db.DB_PATH)
        db.init_db()
        with db.get_conn() as conn:
            conn.execute("INSERT INTO targets (name, url) VALUES (?, ?)", ("Demo API", "https://example.test"))

    def tearDown(self):
        if os.path.exists(db.DB_PATH):
            os.remove(db.DB_PATH)

    def test_alert_after_three_failures_and_recovery(self):
        with patch.object(monitor, "ping_url", return_value=(500, 120.0, False, "HTTP 500")):
            monitor.run_once()
            monitor.run_once()
            self.assertEqual(report.build_report()[0]["status"], "UNKNOWN")
            monitor.run_once()
            self.assertEqual(report.build_report()[0]["status"], "DOWN")
        with patch.object(monitor, "ping_url", return_value=(200, 45.0, True, None)):
            monitor.run_once()
            summary = report.build_report()[0]
            self.assertEqual(summary["status"], "UP")
            self.assertEqual(summary["total_checks"], 4)
            self.assertEqual(summary["uptime_pct"], 25.0)

if __name__ == "__main__":
    unittest.main()
