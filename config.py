"""
Gocean Global Seafood Buyer Harvester & Intelligence Engine
Configuration & Targeting Parameters
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
EXPORTS_DIR = BASE_DIR / "exports"

DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)

# Top Indonesian Exporters (Competitors / Peers to track in US Customs Manifests)
INDONESIAN_EXPORTERS = [
    {
        "slug": "pt-bumi-menara-internusa",
        "name": "PT Bumi Menara Internusa (BMI)",
        "primary_commodities": ["Frozen Shrimp (Vannamei/Black Tiger)", "Cephalopods (Squid/Octopus)"]
    },
    {
        "slug": "bumi-menara-internusa",
        "name": "Bumi Menara Internusa",
        "primary_commodities": ["Frozen Shrimp (Vannamei/Black Tiger)"]
    },
    {
        "slug": "pt-bahari-makmur-sejati",
        "name": "PT Bahari Makmur Sejati (BMS)",
        "primary_commodities": ["Frozen Shrimp (Vannamei/Windu)", "Value-Added Seafood"]
    },
    {
        "slug": "bahari-makmur-sejati",
        "name": "Bahari Makmur Sejati",
        "primary_commodities": ["Frozen Shrimp"]
    },
    {
        "slug": "pt-sekar-bumi",
        "name": "PT Sekar Bumi Tbk",
        "primary_commodities": ["Frozen Shrimp", "Frozen Processed Fish"]
    },
    {
        "slug": "pt-central-proteina-prima",
        "name": "PT Central Proteina Prima Tbk (CP Prima)",
        "primary_commodities": ["Frozen Vannamei Shrimp", "Aquafeed/Seafood"]
    },
    {
        "slug": "pt-mega-marine-pride",
        "name": "PT Mega Marine Pride",
        "primary_commodities": ["Frozen Shrimp (Vannamei/Black Tiger)"]
    },
    {
        "slug": "pt-dua-putra-utama-makmur",
        "name": "PT Dua Putra Utama Makmur Tbk",
        "primary_commodities": ["Frozen Cephalopods (Cumi/Gurita)", "Frozen Fish"]
    },
    {
        "slug": "pt-first-marine-seafoods",
        "name": "PT First Marine Seafoods",
        "primary_commodities": ["Frozen Shrimp", "Frozen Octopus"]
    },
    {
        "slug": "pt-bumi-pangan-utama",
        "name": "PT Bumi Pangan Utama",
        "primary_commodities": ["Frozen Shrimp", "Frozen Fish"]
    },
    {
        "slug": "pt-grahamakmur-ciptapratama",
        "name": "PT Grahamakmur Ciptapratama",
        "primary_commodities": ["Frozen Shrimp"]
    }
]

# Target Commodities & Harmonized System (HS) Codes
COMMODITIES = {
    "030617": "Frozen Shrimps and Prawns (Vannamei, Black Tiger, IQF/Block)",
    "030743": "Frozen Cuttlefish and Squid",
    "030752": "Frozen Octopus",
    "160521": "Prepared or Preserved Shrimps and Prawns"
}

# Entities to filter out from Buyer lists (Banks, Logistics, Freight Forwarders, Carriers)
NON_BUYER_KEYWORDS = [
    "bank of america", "wells fargo", "jpmorgan", "citibank", "hsbc",
    "maersk", "msc", "hapag-lloyd", "cma cgm", "cosco", "ocean network express",
    "evergreen", "yang ming", "kuehne + nagel", "dhl", "expeditors",
    "ch robinson", "schenker", "freight", "logistics", "forwarding", "shipping lines",
    "missing in source", "to order", "to the order of", "customs broker",
    "steel", "finance", "capital", "leasing", "credit", "forest products",
    "federal signal", "hanwa", "pokemon", "what do you meme", "optimize integration",
    "kisco", "cold storage", "refrigeration",
    "bumi menara", "bahari makmur", "mega marine", "fresh on time", "baramuda", "cabang medan"
]

# Keywords for Identifying Procurement Decision Makers on Corporate Websites
PROCUREMENT_KEYWORDS = [
    "purchasing", "procurement", "sourcing", "buyer", "seafood buyer",
    "import manager", "category manager", "supply chain", "commercial director",
    "operations", "president", "ceo", "founder", "contact", "sales"
]

# Request Headers Rotation
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0"
]
