"""
telnyx_cdr.py — Fetch call detail records from the Telnyx CDR API.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

TELNYX_API_KEY = os.getenv("TELNYX_API_KEY")
BASE_URL = "https://api.telnyx.com/v2"


def fetch_cdr(from_date: str, to_date: str, page_size: int = 250) -> list[dict]:
    """
    Fetch call detail records from the Telnyx API for a date range.

    Args:
        from_date: Start date in YYYY-MM-DD format
        to_date: End date in YYYY-MM-DD format
        page_size: Number of records per page (max 250)

    Returns:
        list of CDR record dicts
    """
    if not TELNYX_API_KEY:
        raise EnvironmentError("TELNYX_API_KEY is not set in .env")

    headers = {"Authorization": f"Bearer {TELNYX_API_KEY}"}
    params = {
        "filter[start_time][gte]": f"{from_date}T00:00:00Z",
        "filter[start_time][lte]": f"{to_date}T23:59:59Z",
        "page[size]": page_size,
    }

    records = []
    url = f"{BASE_URL}/call_events"

    while url:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        records.extend(data.get("data", []))

        # Handle pagination
        next_page = data.get("meta", {}).get("next_page_token")
        if next_page:
            params = {"page[token]": next_page, "page[size]": page_size}
        else:
            url = None

    return records
