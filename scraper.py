import re
import requests
from bs4 import BeautifulSoup
from config import HEADERS, REQUEST_TIMEOUT

# TODO: handle js-heavy sites with playwright instead


def fetch_price(url, selector):
    """Fetch the page and pull out the price text using a CSS selector.
    Returns a float or None if something went wrong."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  [error] fetching {url}: {e}")
        return None

    soup = BeautifulSoup(resp.text, "html.parser")
    el = soup.select_one(selector)
    if el is None:
        print(f"  [warn] selector '{selector}' not found on {url}")
        return None

    raw = el.get_text(strip=True)
    return parse_price(raw)


def parse_price(text):
    """Strip currency symbols and commas, return float."""
    # grab the first number-ish thing: handles $1,299.99 / 1.299,99 / £45 etc.
    cleaned = re.sub(r"[^\d.,]", "", text)
    if not cleaned:
        return None

    # europeans use comma as decimal — heuristic: if last separator is a comma
    # and there's only one comma, treat it as decimal
    if cleaned.count(",") == 1 and cleaned.count(".") == 0:
        cleaned = cleaned.replace(",", ".")
    else:
        # strip thousand-separator commas
        cleaned = cleaned.replace(",", "")

    try:
        return float(cleaned)
    except ValueError:
        return None
