"""
B2B Export & Buyer Intelligence Engine (Spreadsheet Template)
Configuration & Targeting Parameters (Offline CLI Fallback)
"""

import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
EXPORTS_DIR = BASE_DIR / "exports"

DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)

# Optional external override: company_config.json
_CONFIG_OVERRIDE_PATH = BASE_DIR / "company_config.json"
_OVERRIDE = {}
if _CONFIG_OVERRIDE_PATH.exists():
    try:
        with open(_CONFIG_OVERRIDE_PATH, "r", encoding="utf-8") as _f:
            _OVERRIDE = json.load(_f)
    except Exception:
        _OVERRIDE = {}

COMPANY_NAME = _OVERRIDE.get("company_name", os.getenv("COMPANY_NAME", "Template Export Co."))
COMPANY_SLUG = _OVERRIDE.get("company_slug", os.getenv("COMPANY_SLUG", "template_company"))
SENDER_NAME = _OVERRIDE.get("sender_name", os.getenv("SENDER_NAME", "Export Director"))
SENDER_TITLE = _OVERRIDE.get("sender_title", os.getenv("SENDER_TITLE", "Director"))
SENDER_EMAIL = _OVERRIDE.get("sender_email", os.getenv("SENDER_EMAIL", "export@example.com"))
DEFAULT_COMMODITIES_STR = _OVERRIDE.get("default_commodities", "[ISI_KOMODITAS_UTAMA]")

# Target Exporters / Competitors to track in ImportYeti (US Customs Manifests)
# Isi dengan slug perusahaan di https://www.importyeti.com/company/<slug>
INDONESIAN_EXPORTERS = _OVERRIDE.get("exporters", [
    {
        "slug": "contoh-slug-eksportir",
        "name": "PT Contoh Eksportir Kompetitor",
        "primary_commodities": [DEFAULT_COMMODITIES_STR]
    }
])

# Target Commodities & Harmonized System (HS) Codes
COMMODITIES = _OVERRIDE.get("commodities", {
    "000000": DEFAULT_COMMODITIES_STR
})

# Entities to filter out from Buyer lists (Banks, Logistics, Freight Forwarders, Carriers)
NON_BUYER_KEYWORDS = _OVERRIDE.get("non_buyer_keywords", [
    "bank of america", "wells fargo", "jpmorgan", "citibank", "hsbc",
    "maersk", "msc", "hapag-lloyd", "cma cgm", "cosco", "ocean network express",
    "evergreen", "yang ming", "kuehne + nagel", "dhl", "expeditors",
    "ch robinson", "schenker", "freight", "logistics", "forwarding", "shipping lines",
    "missing in source", "to order", "to the order of", "customs broker",
    "finance", "capital", "leasing", "credit"
])

# Keywords for Identifying Procurement Decision Makers on Corporate Websites
PROCUREMENT_KEYWORDS = [
    "purchasing", "procurement", "sourcing", "buyer",
    "import manager", "category manager", "supply chain", "commercial director",
    "operations", "president", "ceo", "founder", "contact", "sales"
]

# Request Headers Rotation
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:124.0) Gecko/20100101 Firefox/124.0"
]
