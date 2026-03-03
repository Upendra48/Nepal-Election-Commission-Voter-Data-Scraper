"""
Transformation utilities — parsing HTML tables into
clean structured data ready for export.
"""


def parse_table_rows(table):
    """
    Takes a BeautifulSoup table element and pulls out each
    row as a list of cell values (skips the header row and
    drops the last column since it's not needed).
    """
    rows = []
    for tr in table.find_all("tr")[1:]:
        cells = tr.find_all("td")
        # grab every cell except the last one
        row = [td.text.strip() for td in cells[:-1]]
        rows.append(row)
    return rows


def build_filename(table):
    """
    Extracts the election center name from the table header
    and converts it into a valid, hyphenated filename.
    """
    header_cells = table.find("tr").find_all("th")
    center_name = header_cells[-1].text.strip()
    # replace spaces and punctuation to keep filenames clean
    cleaned = center_name.replace(" ", "-").replace(",", "").replace(".", "")
    return cleaned
