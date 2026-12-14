"""
Configuration settings, source definitions, and constants for the Fuel Price Agent.
"""
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent

# News Source Waterfall Priority:
# 1. The Express Tribune (tribune.com.pk)
# 2. Dawn (dawn.com)
# 3. The Nation (nation.com.pk)
# 4. Business Recorder (brecorder.com)
NEWS_SOURCES = [
    {
        "id": "tribune",
        "name": "The Express Tribune",
        "domain": "tribune.com.pk",
        "search_url": "https://tribune.com.pk/search?q={query}",
        "article_pattern": r"https://tribune\.com\.pk/story/\d+"
    },
    {
        "id": "dawn",
        "name": "Dawn",
        "domain": "dawn.com",
        "search_url": "https://www.dawn.com/search?q={query}",
        "article_pattern": r"https://www\.dawn\.com/news/\d+"
    },
    {
        "id": "nation",
        "name": "The Nation",
        "domain": "nation.com.pk",
        "search_url": "https://www.nation.com.pk/?s={query}",
        "article_pattern": r"https://www\.nation\.com\.pk/\d{2}-[A-Za-z]{3}-\d{4}/"
    },
    {
        "id": "brecorder",
        "name": "Business Recorder",
        "domain": "brecorder.com",
        "search_url": "https://www.brecorder.com/search?q={query}",
        "article_pattern": r"https://www\.brecorder\.com/news/\d+"
    }
]

# Official OGRA URLs:
# - OGRA_DAILY_PUBLICATIONS_URL (price-publications): Daily publications (from July 21, 2026 onwards)
# - OGRA_HISTORICAL_PUBLICATIONS_URL (price-publication): Historical publications (prior to July 21, 2026)
# - OGRA_NOTIFIED_PRICES_URL (notified-petroleum-prices): Gazette petroleum prices notifications
OGRA_DAILY_PUBLICATIONS_URL = "https://www.ogra.org.pk/price-publications"
OGRA_HISTORICAL_PUBLICATIONS_URL = "https://www.ogra.org.pk/price-publication"
OGRA_NOTIFIED_PRICES_URL = "https://www.ogra.org.pk/notified-petroleum-prices"
OGRA_BASE_URL = "https://www.ogra.org.pk"

# Standard HTTP headers
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# Regex patterns for price extraction
FUEL_PATTERNS = {
    "diesel": [
        r"(?:High[\s-]?Speed\s+Diesel|HSD|diesel)[^\d\n\r]{1,40}?(?:Rs\.?|PKR)?\s*([0-9]{2,3}(?:\.[0-9]{1,2})?)",
        r"(?:diesel|HSD)[\s\w]*?(?:at|to|by|stands at)?\s*(?:Rs\.?|PKR)?\s*([0-9]{2,3}(?:\.[0-9]{1,2})?)\s*(?:per\s*litre|per\s*liter)?",
    ],
    "petrol": [
        r"(?:Motor\s+Spirit|petrol|super|MS)[^\d\n\r]{1,40}?(?:Rs\.?|PKR)?\s*([0-9]{2,3}(?:\.[0-9]{1,2})?)",
        r"(?:petrol|MS)[\s\w]*?(?:at|to|by|stands at)?\s*(?:Rs\.?|PKR)?\s*([0-9]{2,3}(?:\.[0-9]{1,2})?)\s*(?:per\s*litre|per\s*liter)?",
    ]
}

# Date format constants
DATE_FORMAT_DISPLAY = "%d-%b-%Y"      # e.g. 09-Sep-2026
DATE_FORMAT_SHORT = "%d-%b-%y"        # e.g. 9-Sep-26 (matching Image 2)
DATE_FORMAT_ISO = "%Y-%m-%d"          # e.g. 2026-09-09
