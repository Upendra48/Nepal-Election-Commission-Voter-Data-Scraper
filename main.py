"""
Nepal Election Commission — Voter Data Scraper
Scrapes voter records for a given election center and saves them as CSV.
"""

from bs4 import BeautifulSoup
from extract import fetch_voter_data
from transform import parse_table_rows, build_filename
from load import export_to_csv


# -- configure the target location here --
LOCATION = {
    "state": "7",
    "district": "75",
    "vdc_mun": "5739",
    "ward": "3",
    "reg_centre": "3899",
}

COLUMNS = [
    "sn",
    "voter_num",
    "voter_name",
    "age",
    "gender",
    "spouse_name",
    "parents_name",
]


def main():
    # step 1 — grab the raw HTML from the election commission site
    raw_html = fetch_voter_data(**LOCATION)

    # step 2 — parse the HTML and locate all tables
    soup = BeautifulSoup(raw_html, "html.parser")
    tables = soup.find_all("table")

    if len(tables) < 2:
        print("No voter data found for the given parameters.")
        return

    # step 3 — extract voter rows from the data table (index 1)
    voter_rows = parse_table_rows(tables[1])
    print(f"Found {len(voter_rows)} voter records.")

    # step 4 — determine output filename
    output_name = "belauri"

    # step 5 — save everything to CSV
    export_to_csv(output_name, COLUMNS, voter_rows)


if __name__ == "__main__":
    main()
