"""
Gocean Global Seafood Buyer Harvester
Module: Exporter (CSV, JSON & Google Sheets Format Generator)
"""

import os
import sys
import json
import csv
import pandas as pd
from typing import List, Dict, Any
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    DATA_DIR,
    EXPORTS_DIR
)
from engine.email_engine import EmailEngine
from engine.email_blaster import EmailBlaster


class Exporter:
    def __init__(self):
        self.email_engine = EmailEngine()
        self.blaster = EmailBlaster(sender_name="Ahmad Sulthon Fadh Hottob", sender_title="Director")
        self.enriched_file = DATA_DIR / "enriched_buyers.json"
        self.harvested_file = DATA_DIR / "harvested_buyers.json"
        self.csv_output = EXPORTS_DIR / "gocean_us_seafood_buyers.csv"
        self.json_output = EXPORTS_DIR / "gocean_us_seafood_buyers.json"

    def export(self) -> str:
        input_file = self.enriched_file if self.enriched_file.exists() else self.harvested_file
        if not input_file.exists():
            print(f"[!] No data found to export in {DATA_DIR}. Run harvest & enrich first.")
            return ""

        with open(input_file, "r", encoding="utf-8") as f:
            buyers = json.load(f)

        rows = []
        for b in buyers:
            if b.get("company_name", "").strip().lower() in {"next", "mar", "izi", "ssc"}:
                continue
            email_info = self.email_engine.verify_and_score_buyer_emails(b)
            if not email_info["primary_email"] or not email_info["has_mx"]:
                continue

            # Infer Region
            if b.get("region"):
                region = b["region"]
            else:
                cname_low = b.get("company_name", "").lower()
                if any(k in cname_low for k in ["s l", "s p a", "barrufet", "maresmar", "manet", "nettuno", "aliments", "viciunai", "klaas puul"]):
                    region = "Europe / MENA"
                elif any(k in cname_low for k in ["dalian", "qingdao", "shanghai", "rizhao", "yantai", "shandong", "weihai", "guangzhou", "shenzhen", "jiangsu", "rongcheng", "donggang", "dandong", "tianjin", "fuqing", "maruha", "kyokuyo", "nichimo", "tsukiji", "vietnam", "saigon", "trung son", "korea", "far east", "tungkong"]):
                    region = "Asia"
                elif any(k in cname_low for k in ["ecuador", "pasapesca", "quintero"]):
                    region = "LATAM"
                elif "mersey" in cname_low:
                    region = "Canada"
                else:
                    region = "US"

            # Extract State from address
            address = b.get("address", "")
            state = ""
            if address:
                parts = address.split(',')
                if len(parts) >= 2:
                    state_zip = parts[-2].strip()
                    state = state_zip[:2].upper()

            suppliers_str = "; ".join(b.get("indonesian_suppliers", []))
            prod_sample = " | ".join(b.get("product_sample", [])) if b.get("product_sample") else "Frozen Shrimp / Cephalopods"
            status = "Ready to Blast" if email_info["primary_confidence"] >= 80 else "Verify Email (Pattern)"

            row = {
                "ID": "",
                "Company Name": b.get("company_name", ""),
                "Status": status,
                "Region": region,
                "State": state,
                "Website": b.get("website", ""),
                "Corporate Phone": b.get("phone", ""),
                "Primary Contact Email": email_info["primary_email"],
                "Confidence Score": f"{email_info['primary_confidence']}%",
                "Contact Type": email_info["contact_type"],
                "MX Server Active": "Yes",
                "12M Shipments (FCL)": b.get("shipments_12m", 0),
                "Total Historical Shipments": b.get("total_shipments", 0),
                "Existing Indonesian Suppliers": suppliers_str,
                "Target Commodities": b.get("target_commodities") or "Frozen Vannamei / Black Tiger / Banana Shrimp, Value-Added Shrimp, Octopus",
                "Full Address": address,
                "Product Sample in Customs": prod_sample,
                "Blasted At": "",
                "Notes": "",
                "Email Subject": "",
                "Email Body": ""
            }
            draft = self.blaster.build_message(row)
            row["Email Subject"] = draft["subject"]
            row["Email Body"] = draft["body"]
            rows.append(row)

        if not rows:
            print("[!] No buyers with verified emails found.")
            return ""

        df = pd.DataFrame(rows)
        df = df.sort_values(by="12M Shipments (FCL)", ascending=False).reset_index(drop=True)
        df["ID"] = [f"BUYER-{i+1:03d}" for i in range(len(df))]

        # Save to CSV
        df.to_csv(self.csv_output, index=False, encoding="utf-8-sig")
        print(f"[OK] Exported {len(df)} buyers to CSV: {self.csv_output}")

        # Save to JSON
        with open(self.json_output, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)
        print(f"[OK] Exported {len(df)} buyers to JSON: {self.json_output}")

        # Sync to data/buyers_dashboard.json for the Web Console
        dashboard_rows = []
        for idx, r in df.iterrows():
            conf_num = int(str(r["Confidence Score"]).replace("%", "") or 0)
            sups = [s.strip() for s in str(r["Existing Indonesian Suppliers"]).split(";") if s.strip()]
            dashboard_rows.append({
                "id": r["ID"],
                "company_name": r["Company Name"],
                "state": r["State"] or r["Region"],
                "region": r["Region"],
                "address": r["Full Address"] or r["Region"],
                "website": r["Website"],
                "phone": r["Corporate Phone"] or "+62 821 2345 1174 (Gocean)",
                "primary_email": r["Primary Contact Email"],
                "confidence_score": conf_num,
                "contact_type": r["Contact Type"],
                "mx_active": r["MX Server Active"] == "Yes",
                "shipments_12m": int(r["12M Shipments (FCL)"]),
                "total_shipments": int(r["Total Historical Shipments"]),
                "indonesian_suppliers": sups,
                "commodities": r["Target Commodities"],
                "product_sample": r["Product Sample in Customs"],
                "status": r["Status"],
                "blasted_at": "",
                "notes": ""
            })
        dashboard_file = DATA_DIR / "buyers_dashboard.json"
        with open(dashboard_file, "w", encoding="utf-8") as f:
            json.dump(dashboard_rows, f, indent=2, ensure_ascii=False)
        print(f"[OK] Synced {len(dashboard_rows)} buyers to Dashboard JSON: {dashboard_file}")

        return str(self.csv_output)


if __name__ == "__main__":
    exporter = Exporter()
    exporter.export()
