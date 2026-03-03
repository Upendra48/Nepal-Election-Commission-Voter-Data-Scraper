"""
Handles fetching raw HTML voter data from the
Election Commission of Nepal's public voter list portal.
"""

import requests

BASE_URL = "https://voterlist.election.gov.np/view_ward.php"


def fetch_voter_data(state, district, vdc_mun, ward, reg_centre):
    """
    Sends a POST request with the given location params
    and returns the raw HTML content containing voter tables.
    """
    payload = {
        "state": state,
        "district": district,
        "vdc_mun": vdc_mun,
        "ward": ward,
        "reg_centre": reg_centre,
    }
    resp = requests.post(BASE_URL, data=payload)
    resp.raise_for_status()
    return resp.content
