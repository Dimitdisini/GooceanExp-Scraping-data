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


class Exporter:
    def __init__(self):
        self.email_engine = EmailEngine()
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
            email_info = self.email_engine.verify_and_score_buyer_emails(b)

            # Extract State from address
            address = b.get("address", "")
            state = ""
            if address:
                # E.g. "300 Frank W Burr Blvd , Teaneck, Nj 07666, Us"
                parts = address.split(',')
                if len(parts) >= 2:
                    state_zip = parts[-2].strip()
                    state = state_zip[:2].upper()

            # Format suppliers string
            suppliers_str = "; ".join(b.get("indonesian_suppliers", []))

            # Sample products
            prod_sample = " | ".join(b.get("product_sample", [])) if b.get("product_sample") else "Frozen Shrimp / Cephalopods"

            row = {
                "Company Name": b.get("company_name", ""),
                "State": state,
                "Website": b.get("website", ""),
                "Corporate Phone": b.get("phone", ""),
                "Primary Contact Email": email_info["primary_email"],
                "Confidence Score": f"{email_info['primary_confidence']}%" if email_info['primary_email'] else "0%",
                "Contact Type": email_info["contact_type"],
                "MX Server Active": "Yes" if email_info["has_mx"] else "No",
                "12M Shipments (FCL)": b.get("shipments_12m", 0),
                "Total Historical Shipments": b.get("total_shipments", 0),
                "Existing Indonesian Suppliers": suppliers_str,
                "Target Commodities": "Frozen Vannamei / Black Tiger Shrimp, Octopus, Squid",
                "Full Address": address,
                "Product Sample in Customs": prod_sample,
                "Outreach Status": "Ready to Contact"
            }
            rows.append(row)

        # Convert to DataFrame
        df = pd.DataFrame(rows)
        # Sort by 12M Shipments descending
        df = df.sort_values(by="12M Shipments (FCL)", ascending=False)

        # Save to CSV
        df.to_csv(self.csv_output, index=False, encoding="utf-8-sig")
        print(f"[OK] Exported {len(df)} buyers to CSV: {self.csv_output}")

        # Save to JSON
        with open(self.json_output, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)
        print(f"[OK] Exported {len(df)} buyers to JSON: {self.json_output}")

        return str(self.csv_output)


if __name__ == "__main__":
    exporter = Exporter()
    exporter.export()
