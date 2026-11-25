"""
Gocean Global Seafood Buyer Harvester
Module: Manifest Harvester (US Customs Sea Manifests)
"""

import re
import json
import time
import random
import requests
from typing import List, Dict, Any
from pathlib import Path

import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    INDONESIAN_EXPORTERS,
    NON_BUYER_KEYWORDS,
    COMMODITIES,
    USER_AGENTS,
    DATA_DIR
)


class ManifestHarvester:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.session = requests.Session()
        self.harvested_file = DATA_DIR / "harvested_buyers.json"

    def _get_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache"
        }

    def is_valid_buyer(self, company_name: str) -> bool:
        if not company_name or len(company_name.strip()) < 3:
            return False
        clean = company_name.lower().strip()
        for kw in NON_BUYER_KEYWORDS:
            if kw in clean:
                return False
        return True

    def harvest_from_exporter(self, exporter_slug: str, exporter_name: str) -> List[Dict[str, Any]]:
        url = f"https://www.importyeti.com/company/{exporter_slug}"
        print(f"[*] Querying customs manifest for: {exporter_name} ({exporter_slug})...")
        try:
            resp = self.session.get(url, headers=self._get_headers(), timeout=self.timeout)
            if resp.status_code != 200:
                print(f"[!] Warning: HTTP {resp.status_code} for {exporter_slug}")
                return []

            matches = re.findall(r'self\.__next_f\.push\(\[1,\"(.*?)\"\]\)', resp.text)
            if not matches:
                print(f"[!] No RSC payload found for {exporter_slug}")
                return []

            full_payload = '\n'.join(matches).encode('utf-8').decode('unicode_escape', errors='ignore')

            # Extract top_companies array objects
            buyers = []
            
            # Pattern 1: Structured top_companies objects
            pattern_top = r'\"company_name\":\"([^\"]+)\",\"shipments_12m\":(\d+),\"total_shipments\":(\d+)'
            found_top = re.findall(pattern_top, full_payload)

            # Pattern 2: Extract HS codes associated with this exporter
            hs_found = set(re.findall(r'030[67]\d{2}', full_payload))

            for company_name, s12m, tot in found_top:
                if not self.is_valid_buyer(company_name):
                    continue

                # Generate clean slug for the buyer
                buyer_slug = re.sub(r'[^a-zA-Z0-9]+', '-', company_name.lower()).strip('-')

                buyer_record = {
                    "company_name": company_name.strip(),
                    "buyer_slug": buyer_slug,
                    "shipments_12m": int(s12m),
                    "total_shipments": int(tot),
                    "indonesian_suppliers": [exporter_name],
                    "hs_codes": list(hs_found),
                    "manifest_source": f"importyeti.com/company/{exporter_slug}",
                    "country": "United States"
                }
                buyers.append(buyer_record)

            print(f"[+] Found {len(buyers)} valid buyer records for {exporter_name}")
            return buyers

        except Exception as e:
            print(f"[!] Error fetching {exporter_slug}: {e}")
            return []

    def harvest_all_exporters(self) -> List[Dict[str, Any]]:
        all_buyers_map: Dict[str, Dict[str, Any]] = {}

        for exporter in INDONESIAN_EXPORTERS:
            slug = exporter["slug"]
            name = exporter["name"]
            records = self.harvest_from_exporter(slug, name)
            for r in records:
                cname = r["company_name"].upper()
                if cname in all_buyers_map:
                    # Merge data and update supplier list
                    existing = all_buyers_map[cname]
                    existing["total_shipments"] = max(existing["total_shipments"], r["total_shipments"])
                    existing["shipments_12m"] = max(existing["shipments_12m"], r["shipments_12m"])
                    for sup in r["indonesian_suppliers"]:
                        if sup not in existing["indonesian_suppliers"]:
                            existing["indonesian_suppliers"].append(sup)
                    for hs in r["hs_codes"]:
                        if hs not in existing["hs_codes"]:
                            existing["hs_codes"].append(hs)
                else:
                    all_buyers_map[cname] = r

            # Graceful sleep between requests
            time.sleep(random.uniform(1.0, 2.5))

        buyer_list = list(all_buyers_map.values())
        # Sort by 12M shipments descending, then total shipments
        buyer_list.sort(key=lambda x: (x["shipments_12m"], x["total_shipments"]), reverse=True)

        print(f"\n[OK] Total unique US seafood buyers harvested: {len(buyer_list)}")
        with open(self.harvested_file, "w", encoding="utf-8") as f:
            json.dump(buyer_list, f, indent=2, ensure_ascii=False)
        print(f"[OK] Saved to: {self.harvested_file}")

        return buyer_list


if __name__ == "__main__":
    harvester = ManifestHarvester()
    harvester.harvest_all_exporters()
