## Nepal Election Commission — Voter Data Scraper 🇳🇵

Scrapes publicly available voter records from the **Election Commission of Nepal** website and exports them as clean CSV files. Built as a personal project to learn web scraping with Python.

---

### Overview

This project uses an ETL approach to pull voter data for a specific election center:

1. **Extract** — POST request to the Election Commission portal to grab raw HTML
2. **Transform** — Parse the HTML tables using BeautifulSoup and pull out voter rows
3. **Load** — Structure the data with Pandas and dump it into a CSV

---

### Project Structure

```
scrap-election-commission-nepal/
├── main.py              # Orchestrates the full scraping pipeline
├── extract.py           # Handles HTTP requests to the voter list API
├── transform.py         # Parses HTML tables into structured rows
├── load.py              # Exports data to CSV via Pandas
├── requirements.txt     # Pinned dependencies
└── voters-warehouse/    # Output folder for generated CSVs
```

---

### Getting Started

**Prerequisites:** Python 3.8+

```sh
# create a virtual environment
python -m venv .venv

# activate it
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# install dependencies
pip install -r requirements.txt
```

---

### How to Use

Open `main.py` and set the location you want to scrape:

```python
LOCATION = {
    "state": "7",
    "district": "75",
    "vdc_mun": "5739",
    "ward": "3",
    "reg_centre": "3899",
}
```

Then run:

```sh
python main.py
```

The CSV will be saved inside `voters-warehouse/`.

---

### CSV Columns

| Column         | Description               |
| -------------- | ------------------------- |
| `sn`           | Serial number             |
| `voter_num`    | Voter registration number |
| `voter_name`   | Name (Nepali)             |
| `age`          | Age in years              |
| `gender`       | Gender                    |
| `spouse_name`  | Spouse name               |
| `parents_name` | Parents name              |

---

### Tech Stack

- **Requests** — HTTP client for fetching pages
- **BeautifulSoup4** — HTML parsing and table extraction
- **Pandas** — DataFrame handling and CSV export

---

### Known Limitations

- Location parameters have to be set manually — there are 10,000+ election centers and no single endpoint that lists all of them.
- The site's HTML structure can change without notice, so the table index in `main.py` may need adjusting.

---

### License

Educational use only. Respect the Election Commission's terms of service.

### Reference
All thanks to [Prashant Ghimire](https://github.com/prash5t/scrap-election-commission-nepal)