"""
B2B Buyer Harvester (Spreadsheet Template)
Module: Exporter (Spreadsheet-Ready CSV & JSON Generator, 23 Columns)
"""

import sys
import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    DATA_DIR,
    EXPORTS_DIR,
    COMPANY_SLUG,
    DEFAULT_COMMODITIES_STR,
    SENDER_NAME,
    SENDER_TITLE,
)
from engine.email_engine import EmailEngine
from engine.email_blaster import EmailBlaster


class Exporter:
    def __init__(self):
        self.email_engine = EmailEngine()
        self.blaster = EmailBlaster(sender_name=SENDER_NAME, sender_title=SENDER_TITLE)
        self.enriched_file = DATA_DIR / "enriched_buyers.json"
        self.harvested_file = DATA_DIR / "harvested_buyers.json"
        self.csv_output = EXPORTS_DIR / f"{COMPANY_SLUG}_buyers.csv"
        self.json_output = EXPORTS_DIR / f"{COMPANY_SLUG}_buyers.json"

    def export(self) -> str:
        input_file = self.enriched_file if self.enriched_file.exists() else self.harvested_file
        if not input_file.exists():
            print(f"[!] No data found to export in {DATA_DIR}. Run harvest & enrich first.")
            return ""

        with open(input_file, "r", encoding="utf-8") as f:
            buyers = json.load(f)

        rows = []
        for b in buyers:
            cname = b.get("company_name", "").strip()
            if not cname or cname.lower() in {"next", "mar", "izi", "ssc"}:
                continue

            email_info = self.email_engine.verify_and_score_buyer_emails(b)
            if not email_info["primary_email"] or not email_info["has_mx"]:
                continue

            conf_num = int(email_info["primary_confidence"])
            outreach_status = "Ready to Blast" if conf_num >= 80 else "Review Email"
            all_emails = [e for e in email_info.get("all_emails", []) if e != email_info["primary_email"]]
            alt_emails = ", ".join(all_emails[:4])

            region = b.get("region") or "US"
            suppliers_str = "; ".join(b.get("indonesian_suppliers", []))
            prod_sample = " | ".join(b.get("product_sample", [])) if b.get("product_sample") else ""
            commodities = b.get("target_commodities") or DEFAULT_COMMODITIES_STR

            # Skema 23 kolom identik dengan tab "Buyers" di Google Sheets Apps Script
            row = {
                "Buyer ID": "",
                "Company Name": cname,
                "Outreach Status": outreach_status,
                "Confidence Score": f"{conf_num}%",
                "Primary Contact Email": email_info["primary_email"],
                "PIC / Role Detected": email_info["contact_type"],
                "Alternate Emails": alt_emails,
                "MX Active": "Yes",
                "MX Provider": email_info.get("mx_provider", "Verified"),
                "Website": b.get("website", ""),
                "Corporate Phone": b.get("phone", ""),
                "Region": region,
                "12M Shipments (FCL)": b.get("shipments_12m", 0),
                "Total Shipments": b.get("total_shipments", 0),
                "Existing Suppliers": suppliers_str,
                "Target Commodities": commodities,
                "Product Sample": prod_sample,
                "Source Adapter": "CLI_IMPORTYETI",
                "Enrich Status": "ENRICHED",
                "Email Subject": "",
                "Email Body": "",
                "Last Sent At": "",
                "Notes": ""
            }
            rows.append(row)

        if not rows:
            print("[!] No buyers with verified emails found.")
            return ""

        df = pd.DataFrame(rows)
        df = df.sort_values(by="12M Shipments (FCL)", ascending=False).reset_index(drop=True)
        df["Buyer ID"] = [f"BUY-{i+1:04d}" for i in range(len(df))]

        df.to_csv(self.csv_output, index=False, encoding="utf-8-sig")
        print(f"[OK] Exported {len(df)} buyers to CSV (Spreadsheet-ready): {self.csv_output}")

        with open(self.json_output, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)
        print(f"[OK] Exported {len(df)} buyers to JSON: {self.json_output}")

        return str(self.csv_output)


if __name__ == "__main__":
    exporter = Exporter()
    exporter.export()
