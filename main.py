#!/usr/bin/env python3
"""
Gocean Global Seafood Buyer Harvester & Outreach Intelligence Engine
CLI Entrypoint
"""

import sys
import argparse
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from engine.manifest_harvester import ManifestHarvester
from engine.company_enricher import CompanyEnricher
from engine.exporter import Exporter
from config import DATA_DIR, EXPORTS_DIR


def print_banner():
    print("=" * 70)
    print("  G O C E A N   E X P O R T   I N T E L L I G E N C E   E N G I N E  ")
    print("  US Customs Manifest Seafood Buyer Harvester & Enrichment Pipeline  ")
    print("=" * 70)


def cmd_harvest(args):
    print("\n[PHASE 1] Harvesting US Seafood Importers from Customs Sea Manifests...")
    harvester = ManifestHarvester()
    buyers = harvester.harvest_all_exporters()
    print(f"\n[PHASE 1 COMPLETED] Harvested {len(buyers)} unique US seafood buyers.")


def cmd_enrich(args):
    print(f"\n[PHASE 2] Enriching Buyer Profiles & Crawling Corporate Emails (Limit: {args.limit or 'All'})...")
    enricher = CompanyEnricher()
    enriched = enricher.enrich_batch(limit=args.limit)
    print(f"\n[PHASE 2 COMPLETED] Enriched {len(enriched)} buyer profiles.")


def cmd_export(args):
    print("\n[PHASE 3] Generating Export Files (CSV, JSON)...")
    exporter = Exporter()
    csv_path = exporter.export()
    print(f"\n[PHASE 3 COMPLETED] Ready for Google Sheets / CRM import: {csv_path}")


def cmd_blast(args):
    from engine.email_blaster import EmailBlaster
    blaster = EmailBlaster(
        sender_email=args.sender,
        sender_name=args.name,
        sender_title=args.title,
    )
    blaster.run(
        dry_run=not args.send,
        include_pattern=args.include_pattern,
        limit=args.limit,
        delay=args.delay,
        attachments=args.attach,
    )


def cmd_run_all(args):
    print_banner()
    cmd_harvest(args)
    cmd_enrich(args)
    cmd_export(args)
    cmd_summary(args)


def cmd_dashboard(args):
    import webbrowser
    import threading
    import time
    from engine.generate_dashboard_html import generate as generate_html
    from dashboard_server import run_server

    print("\n[PHASE 4] Synchronizing Dashboard Assets & Launching Server...")
    generate_html()

    port = args.port or 8765
    url = f"http://localhost:{port}"

    def open_browser():
        time.sleep(0.8)
        print(f"[*] Opening browser at {url}...")
        webbrowser.open(url)

    threading.Thread(target=open_browser, daemon=True).start()
    run_server(port=port)


def cmd_summary(args):
    harvested_path = DATA_DIR / "harvested_buyers.json"
    enriched_path = DATA_DIR / "enriched_buyers.json"
    csv_path = EXPORTS_DIR / "gocean_us_seafood_buyers.csv"

    if not harvested_path.exists():
        print("[!] No database found. Run 'python main.py run-all' first.")
        return

    with open(harvested_path, "r", encoding="utf-8") as f:
        harvested = json.load(f)

    enriched_count = 0
    if enriched_path.exists():
        with open(enriched_path, "r", encoding="utf-8") as f:
            enriched_count = len(json.load(f))

    print("\n" + "=" * 70)
    print("                    DATABASE INTELLIGENCE SUMMARY                    ")
    print("=" * 70)
    print(f"Total Unique US Seafood Importers Harvested : {len(harvested)}")
    print(f"Total Profiles Deep-Enriched                 : {enriched_count}")
    print(f"CSV Export File Location                     : {csv_path if csv_path.exists() else 'Pending export'}")
    print("-" * 70)
    print("TOP 10 ACTIVE US BUYERS OF INDONESIAN SEAFOOD (BY 12M VOLUME):")
    print("-" * 70)
    for i, b in enumerate(harvested[:10], 1):
        cname = b.get("company_name", "N/A")
        s12m = b.get("shipments_12m", 0)
        tot = b.get("total_shipments", 0)
        sups = ", ".join(b.get("indonesian_suppliers", []))
        print(f" {i:2d}. {cname:<30} | 12M: {s12m:4d} FCL | Total: {tot:5d} | Sups: {sups[:35]}")
    print("=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Gocean Export Intelligence Engine")
    subparsers = parser.add_subparsers(dest="command", help="Available sub-commands")

    # Harvest
    subparsers.add_parser("harvest", help="Scrape US customs manifests for Indonesian exporter buyers")

    # Enrich
    enrich_parser = subparsers.add_parser("enrich", help="Enrich buyer company details and crawl website contacts")
    enrich_parser.add_argument("--limit", type=int, default=None, help="Limit number of buyers to enrich (e.g. 20)")

    # Export
    subparsers.add_parser("export", help="Export to clean CSV and JSON")

    # Blast
    blast_parser = subparsers.add_parser("blast", help="Preview or send cold outreach emails via Gmail SMTP")
    blast_parser.add_argument("--send", action="store_true", help="Actually send emails (default is dry-run preview)")
    blast_parser.add_argument("--include-pattern", action="store_true", help="Include 65%% pattern-guessed emails")
    blast_parser.add_argument("--limit", type=int, default=10, help="Max emails per run (default: 10)")
    blast_parser.add_argument("--delay", type=float, default=8.0, help="Seconds between emails (default: 8.0)")
    blast_parser.add_argument("--sender", type=str, default="goceanexport@gmail.com", help="Sender Gmail address")
    blast_parser.add_argument("--name", type=str, default="Gocean Export Team", help="Sender display name")
    blast_parser.add_argument("--title", type=str, default="Export Sales", help="Sender title")
    blast_parser.add_argument("--attach", nargs="*", default=None, help="Optional PDF attachments")

    # Summary
    subparsers.add_parser("summary", help="Show summary statistics of harvested buyers")

    # Dashboard
    dashboard_parser = subparsers.add_parser("dashboard", help="Launch local interactive web console & blasting tracker")
    dashboard_parser.add_argument("--port", type=int, default=8765, help="Port to run server on (default: 8765)")

    # Run-all
    run_all_parser = subparsers.add_parser("run-all", help="Execute complete pipeline end-to-end")
    run_all_parser.add_argument("--limit", type=int, default=25, help="Limit number of buyers to enrich (default: 25)")

    args = parser.parse_args()

    if not args.command:
        print_banner()
        parser.print_help()
        return

    if args.command == "harvest":
        cmd_harvest(args)
    elif args.command == "enrich":
        cmd_enrich(args)
    elif args.command == "export":
        cmd_export(args)
    elif args.command == "blast":
        cmd_blast(args)
    elif args.command == "summary":
        cmd_summary(args)
    elif args.command == "dashboard":
        cmd_dashboard(args)
    elif args.command == "run-all":
        cmd_run_all(args)


if __name__ == "__main__":
    main()
