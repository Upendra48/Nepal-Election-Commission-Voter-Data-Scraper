"""
Parses the Election Commission Nepal PDF (polling station list) and
builds a structured locations.json with the full hierarchy:

    State → District → Municipality → Ward → Registration Centre(s)

Usage:
    python parse_locations_pdf.py                                  # uses default PDF name
    python parse_locations_pdf.py --pdf "PL_10756 (1).pdf"         # specify PDF
    python parse_locations_pdf.py -o locations.json                 # specify output

The PDF has columns:  प्रदेश | जिल्ला | गाउँपालिका/नगरपालिका | वडा | मतदान स्थल
"""

import argparse
import json
import os
import sys

import fitz  # PyMuPDF


def extract_rows_from_pdf(pdf_path: str) -> list[list[str]]:
    """
    Read every page and extract text rows.
    Each meaningful row has 5 fields:
        [state, district, municipality, ward, centre_name]
    """
    doc = fitz.open(pdf_path)
    all_rows: list[list[str]] = []

    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        # Skip header lines and footer lines
        # Headers: प्रदेश, जिल्ला, गाउँपालिका/नगरपालिका, वडा, मतदान स्थल
        # Footer: आयोगमा कायम रहेका..., निर्वाचन आयोग नेपाल, Page X of Y
        skip_keywords = [
            "प्रदेश",  # column header (standalone)
            "जिल्ला",
            "गाउँपाललका",
            "गाउँपालिका",
            "वडा",
            "मतदान स्थल",
            "आयोगमा कायम",
            "निर्वाचन आयोग",
            "Page ",
        ]

        filtered: list[str] = []
        for line in lines:
            # skip if the line is purely a header / footer keyword
            is_skip = False
            for kw in skip_keywords:
                if line == kw or line.startswith("Page ") or line.startswith("निर्वाचन आयोग") or line.startswith("आयोगमा"):
                    is_skip = True
                    break
            if not is_skip:
                filtered.append(line)

        # The PDF text extraction gives each cell on its own line.
        # We need to group them into rows of 5 columns.
        # However, the state/district/municipality may be omitted when
        # they repeat. We need to carry forward the last known values.
        all_rows.extend(filtered)

    doc.close()
    return all_rows


def build_hierarchy(raw_lines: list[str]) -> dict:
    """
    Given the flat list of text lines from the PDF, reconstruct the
    5-column table and build a nested hierarchy dictionary.
    """
    # We need to figure out the grouping. Each "row" in the PDF table is:
    #   state, district, municipality, ward_number, centre_name
    # The PDF repeats state/district/municipality for every row.
    #
    # Strategy: walk through lines and identify ward numbers (digits).
    # A valid row looks like:
    #   <state_name>  <district_name>  <municipality_name>  <ward_num>  <centre_name>
    # All on consecutive lines.

    # First, let's detect the pattern more carefully.
    # Looking at the data, each row in the PDF produces exactly 5 lines:
    #   line 0: state name (e.g., "प्रदेश १")
    #   line 1: district name
    #   line 2: municipality name
    #   line 3: ward number (a digit)
    #   line 4: centre name

    records: list[dict] = []
    i = 0

    while i < len(raw_lines) - 4:
        # Try to find a ward number (digits only)
        # Look ahead: if raw_lines[i+3] is a digit, we have a 5-field row
        if raw_lines[i + 3].isdigit():
            records.append({
                "state": raw_lines[i],
                "district": raw_lines[i + 1],
                "municipality": raw_lines[i + 2],
                "ward": raw_lines[i + 3],
                "centre": raw_lines[i + 4],
            })
            i += 5
        else:
            # skip this line and try again
            i += 1

    # Build nested structure
    hierarchy: dict = {"states": []}
    state_map: dict = {}
    district_map: dict = {}
    mun_map: dict = {}
    ward_map: dict = {}

    for rec in records:
        s_name = rec["state"]
        d_name = rec["district"]
        m_name = rec["municipality"]
        w_num = rec["ward"]
        c_name = rec["centre"]

        # State
        if s_name not in state_map:
            state_node = {"name": s_name, "districts": []}
            hierarchy["states"].append(state_node)
            state_map[s_name] = state_node
        state_node = state_map[s_name]

        # District
        d_key = (s_name, d_name)
        if d_key not in district_map:
            dist_node = {"name": d_name, "municipalities": []}
            state_node["districts"].append(dist_node)
            district_map[d_key] = dist_node
        dist_node = district_map[d_key]

        # Municipality
        m_key = (s_name, d_name, m_name)
        if m_key not in mun_map:
            mun_node = {"name": m_name, "wards": []}
            dist_node["municipalities"].append(mun_node)
            mun_map[m_key] = mun_node
        mun_node = mun_map[m_key]

        # Ward
        w_key = (s_name, d_name, m_name, w_num)
        if w_key not in ward_map:
            ward_node = {"ward": w_num, "reg_centres": []}
            mun_node["wards"].append(ward_node)
            ward_map[w_key] = ward_node
        ward_node = ward_map[w_key]

        # Registration centre
        ward_node["reg_centres"].append(c_name)

    return hierarchy


def count_totals(hierarchy: dict) -> tuple[int, int, int, int, int]:
    states = len(hierarchy["states"])
    districts = sum(len(s["districts"]) for s in hierarchy["states"])
    municipalities = sum(
        len(d["municipalities"])
        for s in hierarchy["states"]
        for d in s["districts"]
    )
    wards = sum(
        len(m["wards"])
        for s in hierarchy["states"]
        for d in s["districts"]
        for m in d["municipalities"]
    )
    centres = sum(
        len(w["reg_centres"])
        for s in hierarchy["states"]
        for d in s["districts"]
        for m in d["municipalities"]
        for w in m["wards"]
    )
    return states, districts, municipalities, wards, centres


def main():
    parser = argparse.ArgumentParser(
        description="Parse the Election Commission PDF and generate locations.json"
    )
    parser.add_argument(
        "--pdf",
        default="PL_10756 (1).pdf",
        help="Path to the polling stations PDF.",
    )
    parser.add_argument(
        "-o", "--output",
        default="locations.json",
        help="Output JSON file path (default: locations.json).",
    )
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"Error: PDF not found at '{args.pdf}'")
        sys.exit(1)

    print(f"Reading PDF: {args.pdf}")
    raw_lines = extract_rows_from_pdf(args.pdf)
    print(f"  Extracted {len(raw_lines)} text lines from PDF.")

    print("Building location hierarchy...")
    hierarchy = build_hierarchy(raw_lines)

    s, d, m, w, c = count_totals(hierarchy)
    print(f"  {s} states, {d} districts, {m} municipalities, {w} wards, {c} reg centres")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(hierarchy, f, ensure_ascii=False, indent=2)

    print(f"\nSaved to {args.output}")


if __name__ == "__main__":
    main()
