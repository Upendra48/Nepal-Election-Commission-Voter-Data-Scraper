# Nepal Election Commission — Voter Data Scraper 🇳🇵

> Scrape publicly available voter records from the **Election Commission of Nepal** website and export them as clean CSV files.

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-Educational-green)](#license)

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Location Data](#location-data)
- [CSV Output](#csv-output)
- [Tech Stack](#tech-stack)
- [Known Limitations](#known-limitations)
- [Credits](#credits)

---

## Overview

This project uses an **ETL (Extract → Transform → Load)** pipeline to pull voter data for any election centre in Nepal:

| Step          | What happens                                                 |
| ------------- | ------------------------------------------------------------ |
| **Extract**   | POST request to the Election Commission portal → raw HTML    |
| **Transform** | Parse HTML tables with BeautifulSoup → structured voter rows |
| **Load**      | Build a Pandas DataFrame → export to CSV                     |

---

## Features

- **Interactive mode** — walk through State → District → Municipality → Ward → Centre using live data from the website, then scrape automatically
- **Direct CLI mode** — pass all location IDs as arguments for scripting / automation
- **Complete location database** — `locations.json` with all **7 states · 77 districts · 753 municipalities · 6,743 wards · 10,756 registration centres** parsed from the official Election Commission PDF
- **Auto-generated filenames** — output CSVs are named after the district, municipality, and ward (e.g. `कञ्चनपुर_बेलौरी_ward3.csv`)
- **Resumable location scraper** — `scrape_locations.py` saves progress after each municipality, so interrupted runs can pick up where they left off

---

## Project Structure

```
nepal-voter-list-scraper/
├── main.py                  # Entry point — interactive picker + CLI scraper
├── extract.py               # HTTP requests to the voter list API
├── transform.py             # HTML table parsing → structured rows
├── load.py                  # DataFrame creation + CSV export
├── locations.json           # Full location hierarchy (from official PDF)
├── parse_locations_pdf.py   # Generates locations.json from the EC PDF
├── scrape_locations.py      # Scrapes locations from the website API (with resume)
├── requirements.txt         # Python dependencies
└── voters-list/             # Output folder for generated CSVs
```

---

## Getting Started

### Prerequisites

- Python 3.8+

### Installation

```bash
# clone the repo
git clone https://github.com/<your-username>/nepal-voter-list-scraper.git
cd nepal-voter-list-scraper

# create & activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# install dependencies
pip install -r requirements.txt
```

---

## Usage

### Interactive Mode

Just run:

```bash
python main.py
```

You'll be guided through a step-by-step picker:

```
==================================================
  Nepal Voter List Scraper — Location Picker
==================================================

Select a State (प्रदेश):
  1. कोशी प्रदेश
  2. मधेश प्रदेश
  ...
  7. सुदूरपश्चिम प्रदेश

Enter number: 7

  Loading districts...

Select a District (जिल्ला):
  1. अछाम
  ...
  9. बैतडी

Enter number: 2
```

After selecting the registration centre, voter data is scraped and saved automatically.

### Direct Mode

Pass all five location IDs as arguments:

```bash
python main.py --state 7 --district 75 --vdc 5739 --ward 3 --centre 3899
```

Optionally set a custom output filename:

```bash
python main.py --state 7 --district 75 --vdc 5739 --ward 3 --centre 3899 -o belauri
```

CSV files are saved to the `voters-list/` directory.

---

## Location Data

### `locations.json`

A complete hierarchy of every polling station in Nepal, parsed from the official Election Commission PDF. Anyone can open and edit this file to add or correct entries.

**Sample structure:**

```json
{
  "states": [
    {
      "name": "प्रदेश १",
      "districts": [
        {
          "name": "ताप्लेजुङ",
          "municipalities": [
            {
              "name": "फुङलिङ नगरपालिका",
              "wards": [
                {
                  "ward": "1",
                  "reg_centres": ["महेन्द्र आधारभुत विद्यालय"]
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

### Regenerate from PDF

If you have an updated PDF from the Election Commission:

```bash
python parse_locations_pdf.py --pdf "PL_10756 (1).pdf" -o locations.json
```

### Scrape from Website

Alternatively, fetch location data directly from the EC website:

```bash
python scrape_locations.py                        # all of Nepal (takes a while)
python scrape_locations.py --state 7              # one state
python scrape_locations.py --state 7 --district 75  # one district
```

Progress is saved after each municipality — safe to interrupt and resume.

---

## CSV Output

Each CSV contains the following columns:

| Column         | Description               |
| -------------- | ------------------------- |
| `sn`           | Serial number             |
| `voter_num`    | Voter registration number |
| `voter_name`   | Name (in Nepali)          |
| `age`          | Age in years              |
| `gender`       | Gender                    |
| `spouse_name`  | Spouse's name             |
| `parents_name` | Parents' name             |

---

## Tech Stack

| Library            | Purpose                         |
| ------------------ | ------------------------------- |
| **Requests**       | HTTP client for fetching pages  |
| **BeautifulSoup4** | HTML parsing & table extraction |
| **Pandas**         | DataFrame handling & CSV export |
| **PyMuPDF (fitz)** | PDF parsing for location data   |

---

## Known Limitations

- The Election Commission website's HTML structure can change without notice — the table index in `main.py` may need adjusting.
- Location names in `locations.json` come from a PDF and may have minor variations compared to the website's live data.
- The government server can be slow or rate-limit frequent requests.

---

## License

Educational use only. Respect the Election Commission's terms of service.

---

## Credits

Inspired by [Prashant Ghimire](https://github.com/prash5t/scrap-election-commission-nepal).
