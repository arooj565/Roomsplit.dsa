"""Date helpers: people type day-month-year, the program stores real date objects."""
import re
from datetime import date


def parse_date(text):
    """Turn text like '8-12-2026', '08/12/2026' or '8.12.26' into a date (day-month-year).

    Day and month may be 1 or 2 digits; '-', '/' and '.' all work as separators.
    A 2-digit year means 20xx. Raises ValueError with a friendly message if invalid.
    """
    parts = re.split(r"[-/.\s]+", text.strip())
    if len(parts) != 3 or not all(p.isdecimal() for p in parts):
        raise ValueError("Enter a date like 08-12-2026 (day-month-year)")
    day, month, year = (int(p) for p in parts)
    if year < 100:
        year += 2000
    try:
        return date(year, month, day)
    except ValueError:
        raise ValueError("That date does not exist. Use day-month-year, like 08-12-2026") from None


def fmt_date(d):
    """Show a date as day-month-year, e.g. 08-12-2026."""
    return d.strftime("%d-%m-%Y")
