"""
OGRA Scraper & Notification Downloader Module:
Primary Source (July 21, 2026 onwards):
  https://www.ogra.org.pk/price-publications (Daily Fuel Price Publications)
Historical Source (prior to July 21, 2026):
  https://www.ogra.org.pk/price-publication (Weekly/Fortnightly Official Price Publications)

Downloads genuine official PDFs for every date and extracts:
- Motor Spirit (MS / Petrol)
- High Speed Diesel (HSD)
"""
import os
import re
import io
import urllib3
from datetime import datetime, timedelta, date
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import pypdf
from config import (
    OGRA_DAILY_PUBLICATIONS_URL,
    OGRA_HISTORICAL_PUBLICATIONS_URL,
    OGRA_NOTIFIED_PRICES_URL,
    OGRA_BASE_URL,
    DEFAULT_HEADERS
)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class OGRAScraper:
    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        self.session.verify = False
        self._cached_publications = None

    def get_available_notifications(self):
        """
        Fetch all available price publications across official OGRA sources:
        1. https://www.ogra.org.pk/price-publications (Daily from July 21, 2026 onwards)
        2. https://www.ogra.org.pk/price-publication (Prior to July 21, 2026)
        3. https://www.ogra.org.pk/notified-petroleum-prices (Official gazette price notifications, e.g. July 18)

        Returns a sorted list of publication dictionaries ordered by effective_date descending.
        """
        if self._cached_publications is not None:
            return self._cached_publications

        publications = []
        seen_urls = set()
        seen_dates = set()

        date_regex = re.compile(
            r"Effective\s*(?:Dated)?\s*([A-Za-z]+\s+\d{1,2},?\s+\d{4})", re.IGNORECASE
        )

        # 1. Fetch daily publications from https://www.ogra.org.pk/price-publications
        try:
            resp = self.session.get(OGRA_DAILY_PUBLICATIONS_URL, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                links = soup.find_all("a", href=re.compile(r"/download/\d+"))
                for a in links:
                    href = a["href"]
                    # Prefer english if lang parameter is present
                    if "lang=ur" in href:
                        continue
                    full_url = f"{OGRA_BASE_URL}{href}" if href.startswith("/") else href
                    if full_url in seen_urls:
                        continue
                    seen_urls.add(full_url)

                    row = a.find_parent(["tr", "li", "div", "p"])
                    row_text = " ".join(row.get_text().split()) if row else a.get_text().strip()

                    match_id = re.search(r"/download/(\d+)", href)
                    doc_id = match_id.group(1) if match_id else href

                    eff_date = self._parse_date_from_text(row_text, date_regex)
                    if eff_date:
                        seen_dates.add(eff_date)

                    publications.append({
                        "id": doc_id,
                        "download_url": full_url,
                        "title": row_text[:120],
                        "effective_date": eff_date,
                        "source": "price-publications"
                    })
        except Exception as e:
            print(f"[WARN] Error scraping daily price-publications: {e}")

        # 2. Fetch historical publications from https://www.ogra.org.pk/price-publication (prior to July 21)
        try:
            resp = self.session.get(OGRA_HISTORICAL_PUBLICATIONS_URL, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                links = soup.find_all("a", href=re.compile(r"/download/\d+"))
                for a in links:
                    href = a["href"]
                    if "lang=ur" in href:
                        continue
                    full_url = f"{OGRA_BASE_URL}{href}" if href.startswith("/") else href
                    if full_url in seen_urls:
                        continue
                    seen_urls.add(full_url)

                    row = a.find_parent(["tr", "li", "div", "p"])
                    row_text = " ".join(row.get_text().split()) if row else a.get_text().strip()

                    match_id = re.search(r"/download/(\d+)", href)
                    doc_id = match_id.group(1) if match_id else href

                    eff_date = self._parse_date_from_text(row_text, date_regex)
                    if eff_date:
                        seen_dates.add(eff_date)

                    publications.append({
                        "id": doc_id,
                        "download_url": full_url,
                        "title": row_text[:120],
                        "effective_date": eff_date,
                        "source": "price-publication"
                    })
        except Exception as e:
            print(f"[WARN] Error scraping historical price-publication: {e}")

        # 3. Fetch gazette notifications from https://www.ogra.org.pk/notified-petroleum-prices
        # Ensures intermediate revision dates (like July 18, 2026) are never missed
        try:
            resp = self.session.get(OGRA_NOTIFIED_PRICES_URL, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                links = soup.find_all("a", href=re.compile(r"/download/\d+"))
                for a in links:
                    href = a["href"]
                    if "lang=ur" in href:
                        continue
                    full_url = f"{OGRA_BASE_URL}{href}" if href.startswith("/") else href
                    if full_url in seen_urls:
                        continue

                    row = a.find_parent(["tr", "li", "div", "p"])
                    row_text = " ".join(row.get_text().split()) if row else a.get_text().strip()

                    eff_date = self._parse_date_from_text(row_text, date_regex)
                    # Add if this effective date hasn't been captured yet (e.g. July 18, 2026)
                    if eff_date and eff_date not in seen_dates:
                        seen_urls.add(full_url)
                        seen_dates.add(eff_date)
                        match_id = re.search(r"/download/(\d+)", href)
                        doc_id = match_id.group(1) if match_id else href

                        publications.append({
                            "id": doc_id,
                            "download_url": full_url,
                            "title": row_text[:120],
                            "effective_date": eff_date,
                            "source": "notified-petroleum-prices"
                        })
        except Exception as e:
            print(f"[WARN] Error scraping notified-petroleum-prices: {e}")

        # Sort all publications by effective_date descending
        publications.sort(
            key=lambda x: x["effective_date"] if x["effective_date"] else date.min,
            reverse=True
        )
        self._cached_publications = publications
        return publications

    def _parse_date_from_text(self, text, regex):
        """Parse effective date from publication title text."""
        date_match = regex.search(text)
        if date_match:
            date_str = date_match.group(1).replace(",", "").strip()
            for fmt in ["%B %d %Y", "%b %d %Y"]:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    pass
        return None

    def get_earliest_daily_publication_date(self):
        """Return the cutoff date when daily price publications began (~July 21, 2026)."""
        daily_pubs = [
            p for p in self.get_available_notifications()
            if p.get("source") == "price-publications" and p.get("effective_date")
        ]
        if not daily_pubs:
            return date(2026, 7, 21)
        return min(p["effective_date"] for p in daily_pubs)

    def download_notification_pdf(self, download_url, destination_path):
        """Download official notification PDF and save to destination path."""
        try:
            destination_path = Path(destination_path)
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            resp = self.session.get(download_url, timeout=20)
            if resp.status_code == 200 and len(resp.content) > 500:
                with open(destination_path, "wb") as f:
                    f.write(resp.content)
                return True
        except Exception as e:
            print(f"[ERROR] Error downloading OGRA PDF from {download_url}: {e}")
        return False

    def parse_pdf_fuel_rates(self, pdf_path_or_bytes, target_date=None):
        """
        Extract exact Petrol (MS) and Diesel (HSD) prices from an OGRA PDF.
        
        Supports:
        1. Format A (from https://www.ogra.org.pk/price-publication - prior to July 21):
           Table columns:
             Petroleum Products | Existing Price Effective ... | New Price Effective ... | Increase/Decrease
             High Speed Diesel (HSD) 309.50 323.30 +13.80
             Motor Spirit (MS) 297.53 310.71 +13.18
           Here the second price number ('New Price') is the revised effective price.

        2. Format B (from https://www.ogra.org.pk/price-publications - daily from July 21 onwards):
           Page 1: Total Petrol Price ... RS/LTR ... XXX.XX
           Page 2: Total Diesel Price ... RS/LTR ... XXX.XX
        """
        diesel_price = None
        petrol_price = None

        try:
            if isinstance(pdf_path_or_bytes, (str, Path)):
                reader = pypdf.PdfReader(str(pdf_path_or_bytes))
            else:
                reader = pypdf.PdfReader(io.BytesIO(pdf_path_or_bytes))

            num_pages = len(reader.pages)
            full_text = "\n".join([page.extract_text() or "" for page in reader.pages]).strip()

            # --- Format 1: Multi-Page Daily Fuel Price Publications (July 21 onwards) ---
            if num_pages >= 1:
                # Page 1 contains Petrol (Motor Spirit / MS)
                p1_text = reader.pages[0].extract_text() or ""
                match_p = re.search(
                    r"Total\s+Petrol\s+Price[\s\S]*?(?:RS/LTR[^\n\r]*?)?(\d{2,3}\.\d{2})",
                    p1_text, re.IGNORECASE
                )
                if not match_p:
                    match_p = re.search(r"RS/LTR\s+T=\{[^}]*\}\s*(\d{2,3}\.\d{2})", p1_text, re.IGNORECASE)
                if match_p:
                    petrol_price = float(match_p.group(1))

            if num_pages >= 2:
                # Page 2 contains High Speed Diesel (HSD)
                p2_text = reader.pages[1].extract_text() or ""
                match_d = re.search(
                    r"Total\s+Diesel\s+Price[\s\S]*?(?:RS/LTR[^\n\r]*?)?(\d{2,3}\.\d{2})",
                    p2_text, re.IGNORECASE
                )
                if not match_d:
                    match_d = re.search(r"RS/LTR\s+T=\{[^}]*\}\s*(\d{2,3}\.\d{2})", p2_text, re.IGNORECASE)
                if match_d:
                    diesel_price = float(match_d.group(1))

            # --- Format 2: Single-Page Table (Weekly / Fortnightly, prior to July 21) ---
            if diesel_price is None or petrol_price is None:
                for line in full_text.splitlines():
                    line_clean = line.strip()
                    ll = line_clean.lower()

                    # High Speed Diesel row
                    if any(k in ll for k in ["high speed diesel", "hsd"]) and diesel_price is None:
                        numbers = re.findall(r"\b\d{2,3}\.\d{2}\b", line_clean)
                        valid = [float(n) for n in numbers if 150.0 <= float(n) <= 650.0]
                        if len(valid) >= 2:
                            # Index 1 is the 'New Price Effective ...'
                            diesel_price = valid[1]
                        elif len(valid) == 1:
                            diesel_price = valid[0]

                    # Motor Spirit / Petrol row
                    if any(k in ll for k in ["motor spirit", "ms"]) and petrol_price is None:
                        numbers = re.findall(r"\b\d{2,3}\.\d{2}\b", line_clean)
                        valid = [float(n) for n in numbers if 150.0 <= float(n) <= 650.0]
                        if len(valid) >= 2:
                            # Index 1 is the 'New Price Effective ...'
                            petrol_price = valid[1]
                        elif len(valid) == 1:
                            petrol_price = valid[0]

            # --- Format 3: General Fallback across extracted text ---
            if diesel_price is None or petrol_price is None:
                for line in full_text.splitlines():
                    ll = line.lower()
                    if diesel_price is None and any(k in ll for k in ["diesel", "hsd"]):
                        nums = [float(n) for n in re.findall(r"\b\d{2,3}\.\d{2}\b", line) if 150.0 <= float(n) <= 650.0]
                        if nums:
                            diesel_price = nums[-1] if len(nums) == 1 else nums[1]
                    if petrol_price is None and any(k in ll for k in ["motor spirit", "petrol", "ms"]):
                        nums = [float(n) for n in re.findall(r"\b\d{2,3}\.\d{2}\b", line) if 150.0 <= float(n) <= 650.0]
                        if nums:
                            petrol_price = nums[-1] if len(nums) == 1 else nums[1]

            # --- Format 4: Fallback OCR for Scanned PDFs ---
            if (diesel_price is None or petrol_price is None) and len(full_text.strip()) < 50:
                try:
                    import pypdfium2 as pdfium
                    import numpy as np
                    from rapidocr_onnxruntime import RapidOCR

                    pdf = None
                    if isinstance(pdf_path_or_bytes, (str, Path)):
                        pdf = pdfium.PdfDocument(str(pdf_path_or_bytes))
                    else:
                        pdf = pdfium.PdfDocument(pdf_path_or_bytes)

                    ocr = RapidOCR()
                    for page_idx in range(min(len(pdf), 2)):
                        pil_img = pdf[page_idx].render(scale=2).to_pil()
                        ocr_res, _ = ocr(np.array(pil_img))
                        if ocr_res:
                            ocr_text = "\n".join([item[1] for item in ocr_res])
                            for line in ocr_text.splitlines():
                                ll = line.lower()
                                if diesel_price is None and any(k in ll for k in ["diesel", "hsd"]):
                                    nums = [float(n) for n in re.findall(r"\b\d{2,3}\.\d{2}\b", line) if 150.0 <= float(n) <= 650.0]
                                    if nums:
                                        diesel_price = nums[-1] if len(nums) == 1 else nums[1]
                                if petrol_price is None and any(k in ll for k in ["motor spirit", "petrol", "ms"]):
                                    nums = [float(n) for n in re.findall(r"\b\d{2,3}\.\d{2}\b", line) if 150.0 <= float(n) <= 650.0]
                                    if nums:
                                        petrol_price = nums[-1] if len(nums) == 1 else nums[1]
                    if pdf is not None:
                        pdf.close()
                except Exception:
                    pass

            return {
                "diesel_rate": diesel_price,
                "petrol_rate": petrol_price,
                "pages_count": num_pages,
                "has_text": (diesel_price is not None or petrol_price is not None)
            }
        except Exception as e:
            print(f"[WARN] Error parsing PDF: {e}")
            return {"diesel_rate": None, "petrol_rate": None, "pages_count": 0, "has_text": False}
