#!/usr/bin/env python3
"""
Gocean Global Seafood Buyer Harvester & Outreach Intelligence Engine
Local Dashboard Server with Real-time REST API
"""

import sys
import json
import os
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"
DASHBOARD_FILE = DATA_DIR / "buyers_dashboard.json"
CSV_FILE = EXPORTS_DIR / "gocean_us_seafood_buyers.csv"

PORT = 8765


class DashboardHandler(BaseHTTPRequestHandler):
    def _set_headers(self, content_type="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(status=204)

    def do_HEAD(self):
        self._set_headers("text/html; charset=utf-8", status=200)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/buyers":
            if not DASHBOARD_FILE.exists():
                self._set_headers(status=404)
                self.wfile.write(json.dumps({"error": "Dashboard data not found"}).encode())
                return

            with open(DASHBOARD_FILE, "r", encoding="utf-8") as f:
                buyers = json.load(f)

            # Compute stats
            stats = {
                "total": len(buyers),
                "ready_to_blast": sum(1 for b in buyers if b.get("status") == "Ready to Blast"),
                "blasted": sum(1 for b in buyers if b.get("status") == "Blasted"),
                "replied": sum(1 for b in buyers if b.get("status") == "Replied"),
                "need_enrichment": sum(1 for b in buyers if b.get("status") == "Need Enrichment"),
                "total_12m_fcl": sum(b.get("shipments_12m", 0) for b in buyers)
            }

            self._set_headers()
            self.wfile.write(json.dumps({"stats": stats, "buyers": buyers}, ensure_ascii=False).encode())

        elif path == "/api/export":
            if CSV_FILE.exists():
                with open(CSV_FILE, "rb") as f:
                    csv_data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=gocean_us_seafood_buyers.csv")
                self.end_headers()
                self.wfile.write(csv_data)
            else:
                self._set_headers(status=404)
                self.wfile.write(b'{"error": "CSV not generated yet"}')

        elif path == "/" or path == "/index.html":
            html_file = BASE_DIR / "dashboard.html"
            if html_file.exists():
                with open(html_file, "r", encoding="utf-8") as f:
                    content = f.read()
                self._set_headers("text/html; charset=utf-8")
                self.wfile.write(content.encode())
            else:
                self._set_headers("text/plain", status=404)
                self.wfile.write(b"Dashboard HTML not found")

        else:
            self._set_headers("text/plain", status=404)
            self.wfile.write(b"Not Found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # Route: /api/buyers/<id>/status
        m = re.match(r"^/api/buyers/([^/]+)/status$", path)
        if m:
            buyer_id = m.group(1)
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)

            try:
                payload = json.loads(post_data.decode("utf-8"))
                new_status = payload.get("status")
                notes = payload.get("notes")

                with open(DASHBOARD_FILE, "r", encoding="utf-8") as f:
                    buyers = json.load(f)

                updated = False
                for b in buyers:
                    if b.get("id") == buyer_id or b.get("company_name") == buyer_id:
                        if new_status:
                            b["status"] = new_status
                            if new_status == "Blasted" and not b.get("blasted_at"):
                                b["blasted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M WIB")
                        if notes is not None:
                            b["notes"] = notes
                        updated = True
                        break

                if updated:
                    with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
                        json.dump(buyers, f, indent=2, ensure_ascii=False)

                    # Update CSV
                    try:
                        import pandas as pd
                        df = pd.DataFrame([{
                            'ID': item['id'],
                            'Company Name': item['company_name'],
                            'Status': item['status'],
                            'State': item['state'],
                            'Website': item['website'],
                            'Primary Contact Email': item['primary_email'],
                            'Confidence Score': f"{item['confidence_score']}%",
                            'MX Active': 'Yes' if item['mx_active'] else 'No',
                            '12M Shipments (FCL)': item['shipments_12m'],
                            'Total Shipments': item['total_shipments'],
                            'Existing Indonesian Suppliers': '; '.join(item['indonesian_suppliers']),
                            'Blasted At': item['blasted_at'] or '-',
                            'Notes': item['notes']
                        } for item in buyers])
                        df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")
                    except:
                        pass

                    self._set_headers()
                    self.wfile.write(json.dumps({"success": True, "id": buyer_id}).encode())
                else:
                    self._set_headers(status=404)
                    self.wfile.write(json.dumps({"error": "Buyer not found"}).encode())

            except Exception as e:
                self._set_headers(status=400)
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self._set_headers(status=404)
            self.wfile.write(b'{"error": "Endpoint not found"}')


def run_server(port=PORT):
    server_address = ("", port)
    httpd = HTTPServer(server_address, DashboardHandler)
    print(f"\n[OK] Gocean Dashboard running at: http://localhost:{port}")
    print(f"[OK] Press Ctrl+C to stop the server.\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Dashboard server stopped.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
