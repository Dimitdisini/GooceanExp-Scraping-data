"""
Gocean Global Seafood Buyer Outreach
Module: Email Blaster (Gmail SMTP SSL with Personalization, Rate-Limiting & History Log)
"""

import os
import sys
import json
import time
import getpass
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Dict, Any, List, Optional

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import EXPORTS_DIR, LOGS_DIR


class EmailBlaster:
    def __init__(
        self,
        sender_email: str = "goceanexport@gmail.com",
        sender_name: str = "Gocean Export Team",
        sender_title: str = "Export Sales",
        whatsapp: str = "+62 821 2345 1174",
    ):
        self.sender_email = sender_email
        self.sender_name = sender_name
        self.sender_title = sender_title
        self.whatsapp = whatsapp
        self.csv_path = EXPORTS_DIR / "gocean_us_seafood_buyers.csv"
        self.history_path = LOGS_DIR / "blast_history.json"

    def _load_history(self) -> Dict[str, Any]:
        if not self.history_path.exists():
            return {}
        with open(self.history_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_history(self, history: Dict[str, Any]) -> None:
        LOGS_DIR.mkdir(exist_ok=True)
        with open(self.history_path, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

    def build_message(self, row: Dict[str, Any]) -> Dict[str, str]:
        company = str(row.get("Company Name", "")).strip()
        region = str(row.get("Region", "")).strip()
        commodities = str(row.get("Target Commodities", "")).strip()
        suppliers = str(row.get("Existing Indonesian Suppliers", "")).strip()
        fcl_raw = row.get("12M Shipments (FCL)", 0)
        try:
            fcl = int(fcl_raw or 0)
        except (TypeError, ValueError):
            fcl = 0

        comm_low = commodities.lower()
        reg_low = region.lower()
        is_tuna_tilapia = "tuna" in comm_low or "tilapia" in comm_low
        is_asia = "asia" in reg_low
        is_eu = "europe" in reg_low

        if is_tuna_tilapia:
            subject = f"Direct Indonesian Supply: Tuna (Canned/Pouch/Loin) & Tilapia for {company}"
            product_focus = (
                "- Canned Tuna & Aluminum Retort Pouch (Skipjack & Yellowfin, up to 100 MT/day)\n"
                "- Yellowfin Tuna Loin / Steak / Saku / Cube (AAA/AA Sashimi Grade, CO / Non-CO, up to 3,000 MT/year)\n"
                "- Marine Tilapia Fillet IQF (Skin-On / Skin-Off / Sashimi-treated, 60-130g)\n"
                "- Raw & Cooked Vannamei Shrimp IQF (HLSO, PDTO, PND, Sushi/Nobashi Ebi) & Value-Added Shrimp"
            )
        elif is_asia:
            subject = f"Direct Indonesian Sashimi Tuna, Sushi/Nobashi Ebi & Wild Banana Shrimp for {company}"
            product_focus = (
                "- Premium Cut Vannamei: Sushi Ebi (2L/3L/4L) & Nobashi Ebi (21-25, 26-30)\n"
                "- Frozen Wild-Caught Banana Shrimp (Fenneropenaeus merguiensis, Grade A/B) & Black Tiger\n"
                "- Yellowfin Tuna Loin / Saku / Steak (AAA/AA Sashimi Grade) & Sashimi-treated Tilapia Fillet\n"
                "- Value-Added: Ebi Fry, Shrimp Gyoza, Shrimp Wonton, Tempura Prawn"
            )
        else:
            subject = f"Direct Indonesian Frozen Shrimp, Value-Added & Octopus Supply for {company}"
            product_focus = (
                "- Frozen Vannamei Shrimp IQF (HOSO, HLSO, PDTO, PND, Cooked CPDTO/CPND, up to 25 MT/day)\n"
                "- Frozen Black Tiger (Penaeus monodon) & Wild-Caught Banana Shrimp\n"
                "- Value-Added Shrimp (Tempura Prawn, Ebi Fry, Breaded Butterfly/Coconut, Gyoza, Skewers)\n"
                "- Frozen Octopus (Whole, Flower, Ball Type, Grade A) & Yellowfin Tuna Loin / Canned Tuna"
            )

        has_ind_suppliers = bool(suppliers) and "Target Buyer" not in suppliers
        if has_ind_suppliers and fcl > 0:
            context_line = f"We noticed {company} actively imports Indonesian seafood ({fcl} FCL recorded in the past 12 months)"
        elif has_ind_suppliers:
            context_line = f"We noticed {company} actively sources seafood from Indonesian/global packers"
        else:
            context_line = f"We are reaching out to {company} regarding direct export supply from Indonesia"

        if is_eu:
            certs = "EU Number, BRC, HACCP, GMP, MSC CoC, SEDEX, Fair Trade, HALAL, and FDA."
        elif is_asia:
            certs = "GACC, Taiwan Registration, HALAL, HACCP, BRC, GMP, MSC CoC, and FDA."
        else:
            certs = "FDA, BRC, HACCP, GMP, MSC CoC, HALAL, OU, SEDEX, Fair Trade, EU Number, GACC, and Taiwan Registration."

        body = (
            f"Dear {company} Procurement Team,\n\n"
            f"{context_line}. We are Gocean Export (PT. Empat Berkah Milionere), an Indonesian seafood processor "
            f"and exporter operating facilities in Bitung (North Sulawesi) and Jakarta.\n\n"
            f"Our core export lines (20ft/40ft FCL & Reefer, FOB / CFR / CIF):\n"
            f"{product_focus}\n\n"
            f"Certifications & Compliance:\n"
            f"{certs}\n\n"
            f"Please find attached our Company Profile and Product Catalog. If you are open to reviewing specifications "
            f"or FOB/CIF pricing for upcoming containers, please reply to this email or reach us on WhatsApp.\n\n"
            f"Best regards,\n"
            f"{self.sender_name}\n"
            f"{self.sender_title} | Gocean Export (PT. Empat Berkah Milionere)\n"
            f"Email: {self.sender_email}\n"
            f"WhatsApp: {self.whatsapp}\n"
            f"Web: https://goceanexport.com\n"
        )

        return {"subject": subject, "body": body}

    def run(
        self,
        dry_run: bool = True,
        include_pattern: bool = False,
        limit: Optional[int] = 10,
        delay: float = 8.0,
        attachments: Optional[List[str]] = None,
    ) -> None:
        if not self.csv_path.exists():
            print(f"[!] CSV not found: {self.csv_path}")
            return

        df = pd.read_csv(self.csv_path)
        history = self._load_history()

        allowed_statuses = {"Ready to Blast"}
        if include_pattern:
            allowed_statuses.add("Verify Email (Pattern)")

        candidates = []
        for _, row in df.iterrows():
            status = str(row.get("Status", "")).strip()
            email = str(row.get("Primary Contact Email", "")).strip()
            if status not in allowed_statuses or not email or email == "nan":
                continue
            if email in history and history[email].get("status") == "sent":
                continue
            candidates.append(row.to_dict())

        if limit:
            candidates = candidates[:limit]

        print(f"[*] Targets queued: {len(candidates)} (dry_run={dry_run}, include_pattern={include_pattern})")
        if not candidates:
            print("[*] No pending buyers to blast.")
            return

        if dry_run:
            for i, row in enumerate(candidates, 1):
                msg_data = self.build_message(row)
                print("-" * 70)
                print(f"[{i}/{len(candidates)}] TO: {row['Primary Contact Email']} ({row['Company Name']} | {row['Status']})")
                print(f"SUBJECT: {msg_data['subject']}\n")
                print(msg_data["body"])
            print("-" * 70)
            print("[DRY-RUN] No emails were sent. Run with --send to dispatch via Gmail SMTP.")
            return

        app_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
        if not app_password:
            app_password = getpass.getpass(f"Enter Gmail App Password for {self.sender_email}: ").strip()
        if not app_password:
            print("[!] Missing GMAIL_APP_PASSWORD. Aborting.")
            return

        sent_count = 0
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(self.sender_email, app_password)
            for i, row in enumerate(candidates, 1):
                to_email = str(row["Primary Contact Email"]).strip()
                msg_data = self.build_message(row)

                msg = EmailMessage()
                msg["From"] = f"{self.sender_name} <{self.sender_email}>"
                msg["To"] = to_email
                msg["Reply-To"] = self.sender_email
                msg["Subject"] = msg_data["subject"]
                msg.set_content(msg_data["body"])

                if attachments:
                    for file_path in attachments:
                        p = Path(file_path)
                        if p.exists():
                            msg.add_attachment(
                                p.read_bytes(),
                                maintype="application",
                                subtype="pdf",
                                filename=p.name,
                            )

                try:
                    server.send_message(msg)
                    sent_count += 1
                    history[to_email] = {
                        "company": row.get("Company Name"),
                        "status": "sent",
                        "sent_at": datetime.now(timezone.utc).isoformat(),
                    }
                    self._save_history(history)
                    print(f"[SENT {i}/{len(candidates)}] {to_email} ({row.get('Company Name')})")
                except Exception as exc:
                    history[to_email] = {
                        "company": row.get("Company Name"),
                        "status": "error",
                        "error": str(exc),
                        "attempted_at": datetime.now(timezone.utc).isoformat(),
                    }
                    self._save_history(history)
                    print(f"[FAIL {i}/{len(candidates)}] {to_email}: {exc}")

                if i < len(candidates):
                    time.sleep(delay)

        print(f"[OK] Blast finished. Sent: {sent_count}/{len(candidates)}. Log: {self.history_path}")
