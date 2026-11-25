"""
Gocean Global Seafood Buyer Harvester
Module: Email Engine (MX Validation & Deliverability Scoring)
"""

import sys
import dns.resolver
from typing import Dict, Any, List, Tuple
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


class EmailEngine:
    def __init__(self, dns_timeout: float = 3.0):
        self.resolver = dns.resolver.Resolver()
        self.resolver.lifetime = dns_timeout
        self.resolver.timeout = dns_timeout
        self.resolver.nameservers = ['8.8.8.8', '1.1.1.1']
        self._mx_cache: Dict[str, List[str]] = {}

    def get_mx_records(self, domain: str) -> List[str]:
        if not domain or "." not in domain:
            return []
        domain = domain.lower().strip()
        if domain in self._mx_cache:
            return self._mx_cache[domain]

        try:
            answers = self.resolver.resolve(domain, 'MX')
            mx_list = [str(r.exchange).rstrip('.') for r in answers]
            self._mx_cache[domain] = mx_list
            return mx_list
        except Exception:
            self._mx_cache[domain] = []
            return []

    def verify_and_score_buyer_emails(self, buyer: Dict[str, Any]) -> Dict[str, Any]:
        domain = buyer.get("website", "")
        extracted = buyer.get("extracted_emails", [])
        mx_records = self.get_mx_records(domain) if domain else []
        has_mx = len(mx_records) > 0

        target_candidates: List[Dict[str, Any]] = []

        # 1. Evaluate extracted emails from corporate website
        for email in extracted:
            email_lower = email.lower().strip()
            # Prioritize procurement/sales/specialized
            if any(role in email_lower for role in ["seafood", "purchas", "procure", "import", "sales", "trade"]):
                target_candidates.append({
                    "email": email_lower,
                    "type": "Scraped Procurement / Commercial",
                    "confidence": 95 if has_mx else 70
                })
            elif any(role in email_lower for role in ["info", "contact", "hello", "feedback", "inquiry"]):
                target_candidates.append({
                    "email": email_lower,
                    "type": "General Corporate Inquiries",
                    "confidence": 85 if has_mx else 60
                })
            else:
                target_candidates.append({
                    "email": email_lower,
                    "type": "Direct Contact",
                    "confidence": 80 if has_mx else 50
                })

        # 2. If no direct emails extracted but domain has valid MX, generate standard seafood trade patterns
        if not target_candidates and has_mx and domain:
            for p in ["seafood", "purchasing", "procurement", "sales", "info"]:
                target_candidates.append({
                    "email": f"{p}@{domain}",
                    "type": f"Synthesized Trade Pattern ({p})",
                    "confidence": 65
                })

        # Select primary best contact
        primary_contact = target_candidates[0]["email"] if target_candidates else ""
        primary_confidence = target_candidates[0]["confidence"] if target_candidates else 0
        contact_type = target_candidates[0]["type"] if target_candidates else "Unverified"

        return {
            "has_mx": has_mx,
            "mx_records": mx_records[:2],
            "primary_email": primary_contact,
            "primary_confidence": primary_confidence,
            "contact_type": contact_type,
            "all_email_candidates": target_candidates
        }


if __name__ == "__main__":
    engine = EmailEngine()
    test_domains = ["easternfish.com", "aquastar.com", "censea.com"]
    for d in test_domains:
        mx = engine.get_mx_records(d)
        print(d, "MX active:", len(mx) > 0, mx[:1])
