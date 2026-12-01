"""
Gocean Global Seafood Buyer Harvester
Module: Company Enricher (Profile Extraction, Domain Resolution & Web Crawler)
"""

import os
import sys
import re
import json
import time
import random
import requests
import dns.resolver
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    USER_AGENTS,
    DATA_DIR,
    PROCUREMENT_KEYWORDS,
    NON_BUYER_KEYWORDS
)


class CompanyEnricher:
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()
        self.harvested_file = DATA_DIR / "harvested_buyers.json"
        self.enriched_file = DATA_DIR / "enriched_buyers.json"
        
        self.dns_resolver = dns.resolver.Resolver()
        self.dns_resolver.lifetime = 2.0
        self.dns_resolver.timeout = 2.0
        self.dns_resolver.nameservers = ['8.8.8.8', '1.1.1.1']

    def _get_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache"
        }

    def resolve_domain_candidates(self, company_name: str) -> Tuple[Optional[str], List[str]]:
        """Finds corporate domain by testing MX records on normalized name permutations."""
        clean = re.sub(r'\b(usa|inc|corp|llc|co|ltd|group|services|serv|foods|import|the)\b', '', company_name, flags=re.IGNORECASE).strip()
        words = [w for w in re.split(r'[^a-zA-Z0-9]+', clean) if w]
        full_words = [w for w in re.split(r'[^a-zA-Z0-9]+', company_name) if w]

        candidates = [
            ''.join(words).lower() + '.com',
            ''.join(words).lower() + 'seafood.com',
            ''.join(words).lower() + 'fish.com',
            ''.join(full_words).lower() + '.com',
            '-'.join(words).lower() + '.com'
        ]
        if len(words) >= 2:
            candidates.append(''.join(words[:2]).lower() + '.com')

        for cand in candidates:
            if not cand or len(cand) < 6:
                continue
            try:
                answers = self.dns_resolver.resolve(cand, 'MX')
                if answers:
                    mx_list = [str(r.exchange).rstrip('.') for r in answers]
                    # Filter out parking MX like '.'
                    if any(mx != '.' for mx in mx_list):
                        return cand, mx_list
            except Exception:
                continue

        return None, []

    def fetch_customs_profile(self, buyer_slug: str) -> Dict[str, Any]:
        url = f"https://www.importyeti.com/company/{buyer_slug}"
        details: Dict[str, Any] = {
            "address": "",
            "website": "",
            "phone": "",
            "raw_products": []
        }
        try:
            resp = self.session.get(url, headers=self._get_headers(), timeout=self.timeout)
            if resp.status_code != 200:
                return details

            matches = re.findall(r'self\.__next_f\.push\(\[1,\"(.*?)\"\]\)', resp.text, re.DOTALL)
            if not matches:
                return details

            payload = '\n'.join(matches).encode('utf-8').decode('unicode_escape', errors='ignore')

            addr_m = re.search(r'\"address\":\"([^\"]+)\"', payload)
            if addr_m:
                details["address"] = addr_m.group(1).replace(' ,', ',').strip()

            web_m = re.search(r'\"website\":\"([^\"]+)\"', payload)
            if web_m:
                domain = web_m.group(1).strip().lower()
                domain = re.sub(r'^https?://', '', domain).strip('/')
                details["website"] = domain

            phone_m = re.search(r'\"phone_number\":\"([^\"]+)\"', payload)
            if phone_m:
                phone_raw = phone_m.group(1).strip()
                if not phone_raw.startswith("XXXX"):
                    details["phone"] = phone_raw

            products = re.findall(r'\"product_descriptions\":\"([^\"]+)\"', payload)
            clean_prods = []
            for p in products:
                clean_p = p.replace('\\n', ' ').strip()
                if len(clean_p) > 10 and clean_p not in clean_prods:
                    clean_prods.append(clean_p[:150])
            details["raw_products"] = clean_prods[:5]

        except Exception:
            pass

        return details

    def crawl_corporate_website(self, domain: str) -> Dict[str, Any]:
        result = {
            "emails": [],
            "contact_urls": []
        }
        if not domain or "." not in domain or any(ign in domain for ign in ["ups.com", "fedex.com", "google.com"]):
            return result

        base_url = f"https://{domain}"
        try:
            resp = self.session.get(base_url, headers=self._get_headers(), timeout=6, verify=False)
            if resp.status_code == 200:
                found_emails = set(re.findall(r'[a-zA-Z0-9._%+-]+@' + re.escape(domain), resp.text, re.IGNORECASE))
                general_emails = set(re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', resp.text))
                for ge in general_emails:
                    if not any(ign in ge.lower() for ign in ["example.com", "sentry", "wix", "wordpress", "schema.org"]):
                        found_emails.add(ge)

                soup = BeautifulSoup(resp.text, 'html.parser')
                contact_links = []
                for a in soup.find_all('a', href=True):
                    href = a['href'].lower()
                    if any(k in href for k in ['contact', 'about', 'team', 'leadership', 'procurement', 'reach']):
                        full_link = a['href']
                        if full_link.startswith('/'):
                            full_link = f"https://{domain}{full_link}"
                        if full_link.startswith('http') and full_link not in contact_links:
                            contact_links.append(full_link)

                # Check top contact page
                for c_url in contact_links[:2]:
                    try:
                        c_resp = self.session.get(c_url, headers=self._get_headers(), timeout=4, verify=False)
                        if c_resp.status_code == 200:
                            sub_emails = set(re.findall(r'[a-zA-Z0-9._%+-]+@' + re.escape(domain), c_resp.text, re.IGNORECASE))
                            found_emails.update(sub_emails)
                    except Exception:
                        pass

                result["emails"] = list(found_emails)[:5]
                result["contact_urls"] = contact_links[:3]

        except Exception:
            pass

        return result

    def enrich_buyer(self, buyer: Dict[str, Any]) -> Dict[str, Any]:
        enriched = dict(buyer)
        slug = buyer.get("buyer_slug", "")
        cname = buyer.get("company_name", "")

        # 1. Customs profile lookup
        customs_info = self.fetch_customs_profile(slug)
        enriched["address"] = customs_info.get("address", "")
        enriched["website"] = customs_info.get("website", "")
        enriched["phone"] = customs_info.get("phone", "")
        enriched["product_sample"] = customs_info.get("raw_products", [])

        # 2. Domain resolver fallback via DNS MX if website not in customs
        if not enriched["website"]:
            resolved_dom, mx_list = self.resolve_domain_candidates(cname)
            if resolved_dom:
                enriched["website"] = resolved_dom

        # 3. Deep crawl corporate website
        if enriched["website"]:
            web_intel = self.crawl_corporate_website(enriched["website"])
            enriched["extracted_emails"] = web_intel.get("emails", [])
            enriched["contact_pages"] = web_intel.get("contact_urls", [])
        else:
            enriched["extracted_emails"] = []
            enriched["contact_pages"] = []

        return enriched

    def enrich_batch(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.harvested_file.exists():
            print(f"[!] Error: {self.harvested_file} not found. Run harvest first.")
            return []

        with open(self.harvested_file, "r", encoding="utf-8") as f:
            buyers = json.load(f)

        def _is_valid_seafood_buyer(name: str) -> bool:
            clean = (name or "").lower().strip()
            if len(clean) <= 3 or clean.startswith("pt "):
                return False
            return not any(kw in clean for kw in NON_BUYER_KEYWORDS)

        filtered_buyers = [b for b in buyers if _is_valid_seafood_buyer(b.get("company_name", ""))]
        target_buyers = filtered_buyers[:limit] if limit else filtered_buyers
        enriched_list = []

        print(f"\n[*] Starting enrichment for {len(target_buyers)} buyers...")
        for i, b in enumerate(target_buyers, 1):
            enriched = self.enrich_buyer(b)
            enriched_list.append(enriched)
            print(f"    [{i:2d}/{len(target_buyers)}] {enriched['company_name'][:25]:<25} -> Web: {enriched['website'] or 'N/A':<20} | Emails: {len(enriched['extracted_emails'])}")
            time.sleep(random.uniform(0.3, 0.8))

        with open(self.enriched_file, "w", encoding="utf-8") as f:
            json.dump(enriched_list, f, indent=2, ensure_ascii=False)

        print(f"\n[OK] Enriched {len(enriched_list)} buyers. Saved to: {self.enriched_file}")
        return enriched_list


if __name__ == "__main__":
    enricher = CompanyEnricher()
    enricher.enrich_batch(limit=15)
