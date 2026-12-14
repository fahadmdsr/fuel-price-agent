"""
PSO (Pakistan State Oil) Scraper & Fallback Handler Module
Primary Source:
  https://psopk.com/fuel-prices/pol/archives (Historical Petroleum Product Prices)
  https://psopk.com/en/fuels/fuel-prices (Current Fuel Prices & HSD Gazette Notifications)
  https://psopk.com/fuel-prices/hsd/archives (HSD Gazette Archives)

Activated as authoritative fallback when OGRA website lacks fuel price notifications
for requested date intervals or preceding baseline dates.
"""
import re
import os
from datetime import datetime, date, timedelta
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from config import DEFAULT_HEADERS

PSO_POL_ARCHIVES_URL = "https://psopk.com/fuel-prices/pol/archives"
PSO_CURRENT_PRICES_URL = "https://psopk.com/en/fuels/fuel-prices"
PSO_HSD_ARCHIVES_URL = "https://psopk.com/fuel-prices/hsd/archives"
PSO_BASE_URL = "https://psopk.com"


class PSOScraper:
    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        self._cached_records = None

    def fetch_all_pol_records(self, max_pages=40, target_earliest_date=None):
        """
        Scrape historical POL records across multiple pages from psopk.com.
        Paginates until target_earliest_date is covered (or max_pages reached).
        Returns a sorted list of records ordered by effective_date descending.
        """
        if self._cached_records is not None:
            if target_earliest_date is None or any(r["effective_date"] < target_earliest_date for r in self._cached_records):
                return self._cached_records

        records = self._cached_records or []
        seen_dates = set(r["effective_date"] for r in records)
        start_page = 1 if not records else (max((r.get("page", 1) for r in records), default=1) + 1)

        for page in range(start_page, max_pages + 1):
            url = f"{PSO_POL_ARCHIVES_URL}?page={page}" if page > 1 else PSO_POL_ARCHIVES_URL
            try:
                resp = self.session.get(url, timeout=25)
                if resp.status_code != 200:
                    break

                soup = BeautifulSoup(resp.text, "html.parser")
                accordions = soup.find_all("li")
                page_found = 0

                for li in accordions:
                    title_elem = li.find(class_="uk-accordion-title")
                    if not title_elem:
                        continue

                    title_text = title_elem.get_text(" ", strip=True)
                    m = re.search(r"Effective\s+From:\s*([A-Za-z]+\s+\d{1,2},?\s+\d{4})", title_text, re.I)
                    if not m:
                        continue

                    date_str = m.group(1).replace(",", "").strip()
                    eff_date = None
                    for fmt in ["%B %d %Y", "%b %d %Y"]:
                        try:
                            eff_date = datetime.strptime(date_str, fmt).date()
                            break
                        except ValueError:
                            pass

                    if not eff_date or eff_date in seen_dates:
                        continue

                    # Parse product table inside accordion content
                    table = li.find("table")
                    if not table:
                        continue

                    petrol_price = None
                    diesel_price = None
                    products_table = []

                    for row in table.find_all("tr"):
                        cols = [c.get_text(" ", strip=True) for c in row.find_all(["th", "td"])]
                        if len(cols) >= 2:
                            p_name = cols[0]
                            p_rate_raw = cols[1]
                            clean_rate_raw = p_rate_raw.replace(",", "")
                            products_table.append({"product": p_name, "rate": p_rate_raw})

                            # Check for petrol (Premier Euro 5 or MS or Petrol)
                            if petrol_price is None and any(k in p_name.lower() for k in ["premier euro 5", "motor spirit", "petrol"]):
                                num_m = re.search(r"(\d{2,3}(?:\.\d{1,2})?)", clean_rate_raw)
                                if num_m:
                                    petrol_price = float(num_m.group(1))

                            # Check for diesel (Hi-Cetane Diesel Euro 5 or HSD)
                            if diesel_price is None and any(k in p_name.lower() for k in ["hi-cetane diesel", "diesel", "hsd"]):
                                num_m = re.search(r"(\d{2,3}(?:\.\d{1,2})?)", clean_rate_raw)
                                if num_m:
                                    diesel_price = float(num_m.group(1))

                    if diesel_price or petrol_price:
                        seen_dates.add(eff_date)
                        page_found += 1
                        records.append({
                            "effective_date": eff_date,
                            "diesel_rate": diesel_price,
                            "petrol_rate": petrol_price,
                            "products": products_table,
                            "source_url": url,
                            "title": title_text,
                            "page": page
                        })

                if page_found == 0:
                    break

                # If target_earliest_date is covered, stop paging early
                if target_earliest_date and any(r["effective_date"] < target_earliest_date for r in records):
                    break

            except Exception as e:
                print(f"[WARN] Error fetching PSO page {page}: {e}")
                break

        records.sort(key=lambda x: x["effective_date"], reverse=True)
        self._cached_records = records
        return records

    def get_rate_for_date(self, target_date):
        """
        Find active PSO rate on or immediately before target_date.
        """
        records = self.fetch_all_pol_records(target_earliest_date=target_date)
        for r in records:
            if r["effective_date"] <= target_date:
                return r
        return None

    def get_rates_for_range(self, start_date, end_date):
        """
        Return all PSO records falling within [start_date, end_date], plus the baseline.
        """
        records = self.fetch_all_pol_records(target_earliest_date=start_date)
        range_records = [r for r in records if start_date <= r["effective_date"] <= end_date]
        baseline = None
        for r in records:
            if r["effective_date"] < start_date:
                baseline = r
                break
        return range_records, baseline
