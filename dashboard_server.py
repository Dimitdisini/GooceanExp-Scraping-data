#!/usr/bin/env python3
"""
Gocean Global Seafood Buyer Harvester & Outreach Intelligence Engine
Local Dashboard Server backed by Google Sheets as Single Source of Truth
"""

import sys
import json
import os
import re
import shutil
import subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"
DASHBOARD_FILE = DATA_DIR / "buyers_dashboard.json"
CSV_FILE = EXPORTS_DIR / "gocean_us_seafood_buyers.csv"

SPREADSHEET_ID = "1OEZFJaYnK7sXxlCKepZ-6faYuze-5HBmbzj73NZJcIU"
SHEET_NAME = "US Seafood Buyers"
GSHEETS_BIN = shutil.which("gsheets") or "/Users/haimac/.gemini/config/plugins/gsheets/skills/gsheets/scripts/gsheets"
PORT = 8765


def _col_get(row, idx, default=""):
    return row[idx].strip() if idx < len(row) and row[idx] is not None else default


def fetch_buyers_from_sheet():
    """Reads live buyer rows from Google Sheets and syncs local cache."""
    try:
        res = subprocess.run(
            [GSHEETS_BIN, "readonly", "read", SPREADSHEET_ID, f"{SHEET_NAME}!A1:Q200", "--json"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if res.returncode != 0 or not res.stdout.strip():
            raise RuntimeError(res.stderr.strip() or "gsheets read failed")

        raw = json.loads(res.stdout)
        if len(raw) < 2:
            return []

        buyers = []
        for idx, r in enumerate(raw[1:], start=2):
            bid = _col_get(r, 0)
            cname = _col_get(r, 1)
            if not cname:
                continue
            conf_str = _col_get(r, 8, "0%").replace("%", "")
            conf_num = int(conf_str) if conf_str.isdigit() else 0
            s12m_str = _col_get(r, 11, "0")
            tot_str = _col_get(r, 12, "0")
            sups_raw = _col_get(r, 13, "")
            sups = [s.strip() for s in sups_raw.split(";") if s.strip()]
            region = _col_get(r, 3, "US")
            state = _col_get(r, 4, "") or region

            buyers.append({
                "id": bid or f"BUYER-{idx-1:03d}",
                "sheet_row": idx,
                "company_name": cname,
                "status": _col_get(r, 2, "Ready to Blast"),
                "region": region,
                "state": state,
                "website": _col_get(r, 5, ""),
                "phone": _col_get(r, 6, "") or "+62 821 2345 1174 (Gocean)",
                "primary_email": _col_get(r, 7, ""),
                "confidence_score": conf_num,
                "contact_type": _col_get(r, 9, ""),
                "mx_active": _col_get(r, 10, "Yes").lower() == "yes",
                "shipments_12m": int(s12m_str) if s12m_str.isdigit() else 0,
                "total_shipments": int(tot_str) if tot_str.isdigit() else 0,
                "indonesian_suppliers": sups,
                "commodities": _col_get(r, 14, ""),
                "address": _col_get(r, 15, "") or region,
                "product_sample": _col_get(r, 16, ""),
                "blasted_at": "",
                "notes": "",
            })

        DATA_DIR.mkdir(exist_ok=True)
        with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(buyers, f, indent=2, ensure_ascii=False)
        return buyers
    except Exception as exc:
        print(f"[!] Google Sheets read fallback ({exc})")
        if DASHBOARD_FILE.exists():
            with open(DASHBOARD_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []


def update_sheet_status(sheet_row: int, new_status: str) -> None:
    """Writes updated Status directly to Google Sheets cell C{sheet_row}."""
    try:
        subprocess.run(
            [GSHEETS_BIN, "mutate", "write", SPREADSHEET_ID, f"{SHEET_NAME}!C{sheet_row}", new_status],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except Exception as exc:
        print(f"[!] Google Sheets status write error (row {sheet_row}): {exc}")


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
            buyers = fetch_buyers_from_sheet()
            stats = {
                "total": len(buyers),
                "ready_to_blast": sum(1 for b in buyers if b.get("status") == "Ready to Blast"),
                "blasted": sum(1 for b in buyers if b.get("status") == "Blasted"),
                "replied": sum(1 for b in buyers if b.get("status") == "Replied"),
                "need_enrichment": sum(1 for b in buyers if b.get("status") == "Need Enrichment"),
                "total_12m_fcl": sum(b.get("shipments_12m", 0) for b in buyers),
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

        m = re.match(r"^/api/buyers/([^/]+)/status$", path)
        if m:
            buyer_id = m.group(1)
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode("utf-8"))
                new_status = payload.get("status")
                notes = payload.get("notes")

                buyers = fetch_buyers_from_sheet()
                updated = False
                for b in buyers:
                    if b.get("id") == buyer_id or b.get("company_name") == buyer_id:
                        if new_status:
                            b["status"] = new_status
                            if b.get("sheet_row"):
                                update_sheet_status(b["sheet_row"], new_status)
                            if new_status == "Blasted" and not b.get("blasted_at"):
                                b["blasted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M WIB")
                        if notes is not None:
                            b["notes"] = notes
                        updated = True
                        break

                if updated:
                    with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
                        json.dump(buyers, f, indent=2, ensure_ascii=False)
                    self._set_headers()
                    self.wfile.write(json.dumps({"success": True, "id": buyer_id}).encode())
                else:
                    self._set_headers(status=404)
                    self.wfile.write(json.dumps({"error": "Buyer not found"}).encode())
            except Exception as e:
                self._set_headers(status=400)
                self.wfile.write(json.dumps({"error": str(e)}).encode())

        elif path == "/api/blast":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode("utf-8")) if post_data else {}
                buyer_ids = set(payload.get("buyer_ids") or [])
                dry_run = bool(payload.get("dry_run", False))
                include_pattern = bool(payload.get("include_pattern", False))
                limit = payload.get("limit")
                app_password = (payload.get("app_password") or os.environ.get("GMAIL_APP_PASSWORD", "")).strip()
                sender_name = payload.get("sender_name") or "Gocean Export Team"
                sender_title = payload.get("sender_title") or "Export Sales"

                from engine.email_blaster import EmailBlaster
                import smtplib
                from email.message import EmailMessage

                blaster = EmailBlaster(sender_name=sender_name, sender_title=sender_title)
                buyers = fetch_buyers_from_sheet()

                allowed = {"Ready to Blast"}
                if include_pattern or buyer_ids:
                    allowed.add("Verify Email (Pattern)")

                targets = [
                    b for b in buyers
                    if (not buyer_ids or b.get("id") in buyer_ids)
                    and b.get("primary_email")
                    and b.get("status") in allowed
                ]
                if limit and int(limit) > 0:
                    targets = targets[:int(limit)]

                if dry_run:
                    previews = []
                    for b in targets[:10]:
                        row_like = {
                            "Company Name": b.get("company_name", ""),
                            "Target Commodities": b.get("commodities", ""),
                            "Existing Indonesian Suppliers": "; ".join(b.get("indonesian_suppliers", [])),
                        }
                        msg_data = blaster.build_message(row_like)
                        previews.append({"id": b["id"], "to": b["primary_email"], **msg_data})
                    self._set_headers()
                    self.wfile.write(json.dumps({"success": True, "dry_run": True, "count": len(targets), "previews": previews}).encode())
                    return

                if not app_password:
                    self._set_headers(status=400)
                    self.wfile.write(json.dumps({"error": "Missing Gmail App Password"}).encode())
                    return

                sent, failed = [], []
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
                    server.login(blaster.sender_email, app_password)
                    for b in targets:
                        row_like = {
                            "Company Name": b.get("company_name", ""),
                            "Target Commodities": b.get("commodities", ""),
                            "Existing Indonesian Suppliers": "; ".join(b.get("indonesian_suppliers", [])),
                        }
                        msg_data = blaster.build_message(row_like)
                        msg = EmailMessage()
                        msg["From"] = f"{sender_name} <{blaster.sender_email}>"
                        msg["To"] = b["primary_email"]
                        msg["Reply-To"] = blaster.sender_email
                        msg["Subject"] = msg_data["subject"]
                        msg.set_content(msg_data["body"])
                        try:
                            server.send_message(msg)
                            b["status"] = "Blasted"
                            b["blasted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M WIB")
                            if b.get("sheet_row"):
                                update_sheet_status(b["sheet_row"], "Blasted")
                            sent.append(b["id"])
                        except Exception as send_err:
                            failed.append({"id": b["id"], "error": str(send_err)})

                with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
                    json.dump(buyers, f, indent=2, ensure_ascii=False)

                self._set_headers()
                self.wfile.write(json.dumps({"success": True, "sent": sent, "failed": failed}).encode())
            except Exception as e:
                self._set_headers(status=500)
                self.wfile.write(json.dumps({"error": str(e)}).encode())

        else:
            self._set_headers(status=404)
            self.wfile.write(b'{"error": "Endpoint not found"}')


def run_server(port=PORT):
    server_address = ("", port)
    httpd = HTTPServer(server_address, DashboardHandler)
    print(f"\n[OK] Gocean Dashboard (Google Sheets Live) running at: http://localhost:{port}")
    print(f"[OK] Sheet ID: {SPREADSHEET_ID}\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Dashboard server stopped.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
