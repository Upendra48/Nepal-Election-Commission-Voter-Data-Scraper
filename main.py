"""
Nepal Election Commission — Voter Data Scraper
Scrapes voter records for a given election center and saves them as CSV.

Supports two modes:
  1. Interactive — browse locations live from the website and scrape directly
  2. Direct     — pass location IDs via command-line arguments

Usage:
    python main.py                          # interactive location picker
    python main.py --state 7 --district 75 --vdc 5739 --ward 3 --centre 3899
"""

import argparse
import json
import os
import re
import sys

import requests

from bs4 import BeautifulSoup
from extract import fetch_voter_data
from transform import parse_table_rows, build_filename
from load import export_to_csv

API_URL = "https://voterlist.election.gov.np/index_process.php"

STATES = [
    {"id": "1", "name": "कोशी प्रदेश"},
    {"id": "2", "name": "मधेश प्रदेश"},
    {"id": "3", "name": "बागमती प्रदेश"},
    {"id": "4", "name": "गण्डकी प्रदेश"},
    {"id": "5", "name": "लुम्बिनी प्रदेश"},
    {"id": "6", "name": "कर्णाली प्रदेश"},
    {"id": "7", "name": "सुदूरपश्चिम प्रदेश"},
]

COLUMNS = [
    "sn",
    "voter_num",
    "voter_name",
    "age",
    "gender",
    "spouse_name",
    "parents_name",
]


# ── API helpers ──────────────────────────────────────────────────────────────

def _api_call(payload: dict) -> dict:
    """POST to the Election Commission AJAX endpoint."""
    resp = requests.post(API_URL, data=payload, timeout=30)
    resp.raise_for_status()
    return json.loads(resp.content.decode("utf-8-sig"))


def _parse_options(html: str) -> list[dict]:
    """Extract id/name pairs from HTML <option> tags."""
    pairs = re.findall(r'<option\s+value="([^"]*)"[^>]*>([^<]+)</option>', html)
    return [{"id": v, "name": lbl.strip()} for v, lbl in pairs if v]


def _fetch_options(payload: dict) -> list[dict]:
    data = _api_call(payload)
    return _parse_options(data.get("result", ""))


# ── interactive location picker (live from website) ─────────────────────────

def _pick(items: list[dict], label_key: str, prompt: str) -> dict:
    """Display a numbered menu and return the chosen item."""
    print(f"\n{prompt}")
    for idx, item in enumerate(items, 1):
        print(f"  {idx}. {item[label_key]}")

    while True:
        try:
            choice = int(input("\nEnter number: "))
            if 1 <= choice <= len(items):
                return items[choice - 1]
        except (ValueError, EOFError):
            pass
        print(f"  Please enter a number between 1 and {len(items)}.")


def _sanitize_filename(name: str) -> str:
    """Clean a Nepali string into a safe, readable filename."""
    # remove common suffixes like गाउँपालिका, नगरपालिका, etc.
    name = re.sub(r"\s*(गाउँपा.*|नगरपा.*|महानगर.*)\s*$", "", name)
    name = name.strip()
    name = re.sub(r"[/\\:*?\"<>|]+", "", name)   # remove illegal chars
    name = re.sub(r"\s+", "_", name)              # spaces → underscores
    return name


def pick_and_scrape_interactive(output_name: str):
    """
    Walk the user through the live website API to pick a location,
    then scrape voter data for the chosen registration centre.
    """
    # State
    state = _pick(STATES, "name", "Select a State (प्रदेश):")

    # District
    print("\n  Loading districts...")
    districts = _fetch_options({"state": state["id"], "list_type": "district"})
    district = _pick(districts, "name", "Select a District (जिल्ला):")

    # Municipality
    print("\n  Loading municipalities...")
    municipalities = _fetch_options({"district": district["id"], "list_type": "vdc"})
    municipality = _pick(municipalities, "name", "Select a Municipality (गा.पा./न.पा.):")

    # Ward
    print("\n  Loading wards...")
    wards = _fetch_options({"vdc": municipality["id"], "list_type": "ward"})
    ward = _pick(wards, "name", "Select a Ward (वडा नं):")

    # Registration centre
    print("\n  Loading registration centres...")
    centres = _fetch_options({
        "vdc": municipality["id"],
        "ward": ward["id"],
        "list_type": "reg_centre",
    })

    if len(centres) == 1:
        centre = centres[0]
        print(f"\n  Only one centre: {centre['name']}")
    else:
        centre = _pick(centres, "name", "Select a Registration Centre (मतदान केन्द्र):")

    # Build a clean filename
    if output_name == "auto":
        output_name = (
            f"{_sanitize_filename(district['name'])}"
            f"_{_sanitize_filename(municipality['name'])}"
            f"_ward{ward['id']}"
        )

    print(f"\n{'=' * 50}")
    print(f"  State:        {state['name']}")
    print(f"  District:     {district['name']}")
    print(f"  Municipality: {municipality['name']}")
    print(f"  Ward:         {ward['id']}")
    print(f"  Centre:       {centre['name']}")
    print(f"{'=' * 50}")

    # Scrape
    scrape_voter_data(
        state=state["id"],
        district=district["id"],
        vdc_mun=municipality["id"],
        ward=ward["id"],
        reg_centre=centre["id"],
        output_name=output_name,
    )


def scrape_voter_data(state, district, vdc_mun, ward, reg_centre, output_name):
    """Core scraping logic for one registration centre."""
    print(f"\nFetching voter data...")
    raw_html = fetch_voter_data(
        state=state,
        district=district,
        vdc_mun=vdc_mun,
        ward=ward,
        reg_centre=reg_centre,
    )

    soup = BeautifulSoup(raw_html, "html.parser")
    tables = soup.find_all("table")

    if len(tables) < 2:
        print("No voter data found for the given parameters.")
        return

    voter_rows = parse_table_rows(tables[1])
    print(f"Found {len(voter_rows)} voter records.")

    # auto-detect filename from table header if possible
    if output_name == "auto":
        output_name = build_filename(tables[0])

    export_to_csv(output_name, COLUMNS, voter_rows)


def main():
    parser = argparse.ArgumentParser(
        description="Scrape voter records from the Election Commission of Nepal."
    )
    parser.add_argument("--state", help="State ID (e.g. 7)")
    parser.add_argument("--district", help="District ID (e.g. 75)")
    parser.add_argument("--vdc", help="Municipality/VDC ID (e.g. 5739)")
    parser.add_argument("--ward", help="Ward number (e.g. 3)")
    parser.add_argument("--centre", help="Registration centre ID (e.g. 3899)")
    parser.add_argument(
        "-o", "--output",
        default="auto",
        help="Output CSV filename (without .csv). Default: auto-detect from data.",
    )
    args = parser.parse_args()

    # Direct mode — all IDs provided via CLI
    if all([args.state, args.district, args.vdc, args.ward, args.centre]):
        scrape_voter_data(
            state=args.state,
            district=args.district,
            vdc_mun=args.vdc,
            ward=args.ward,
            reg_centre=args.centre,
            output_name=args.output,
        )
        return

    # If some but not all CLI args are given, warn the user
    if any([args.state, args.district, args.vdc, args.ward, args.centre]):
        parser.error(
            "Provide ALL of --state, --district, --vdc, --ward, --centre "
            "for direct mode, or omit all for interactive mode."
        )

    # Interactive mode — browse live from the website
    print("=" * 50)
    print("  Nepal Voter List Scraper — Location Picker")
    print("=" * 50)
    print("\nBrowse locations live from the Election Commission website.\n")

    pick_and_scrape_interactive(output_name=args.output)


if __name__ == "__main__":
    main()
