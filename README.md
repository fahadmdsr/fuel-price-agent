# Pakistan Fuel Price Automation Agent (OGRA & PSO)

An automated Python tool that collects, validates, reconciles, and exports official daily fuel prices (**High Speed Diesel / HSD** and **Petrol / Motor Spirit (MS)**) in Pakistan from **OGRA (Oil and Gas Regulatory Authority)** and **PSO (Pakistan State Oil)**.

---

## Overview & How It Works

The agent runs a 5-step pipeline for any user-specified date range:

1. **OGRA Discovery & Download**: Queries official OGRA endpoints:
   - `https://www.ogra.org.pk/price-publications` (Daily publications, July 21, 2026 onwards)
   - `https://www.ogra.org.pk/price-publication` (Fortnightly/historical publications prior to July 21, 2026)
   - `https://www.ogra.org.pk/notified-petroleum-prices` (Gazette notifications)
   
   Downloads official OGRA PDFs (`ogra_notification_<DD-Mon-YYYY>.pdf`), extracts Petrol and Diesel rates (with an optional OCR fallback for scanned documents), and renders high-resolution PNG captures (`ogra_notification_<DD-Mon-YYYY>.png`).

2. **PSO Archive Retrieval**: Scrapes historical petroleum tariff determinations from Pakistan State Oil (`https://psopk.com/fuel-prices/pol/archives`), paginating automatically until the requested start date and baseline are covered.

3. **Baseline & Authoritative Fallback**:
   - Uses **OGRA** as the primary source whenever official OGRA notifications exist.
   - Automatically falls back to **PSO** site rates when OGRA lacks notifications for a requested date, baseline, or entire historical range.
   - Automatically deletes any downloaded OGRA PDFs/PNGs that do not contain Petrol or Diesel rates (e.g., LPG/Kerosene-only notices) or do not correspond to verified OGRA intervals.

4. **Daily Mapping & Interval Grouping**: Walks day-by-day from `start_date` to `end_date` with forward-fill, then groups contiguous days with identical rates into intervals.

5. **Document Proof & Excel Export**:
   - Generates PSO tariff table screenshots (`pso_notification_<DD-Mon-YYYY>.png`) and audit PDFs (`pso_notification_<DD-Mon-YYYY>.pdf`) with clickable links to the PSO archive page.
   - Reconciles OGRA rates against PSO rates and exports a formatted 3-sheet Excel workbook (`Fuel_Rates_<start>_to_<end>.xlsx`).

---

## Project Structure

| File | Purpose |
| :--- | :--- |
| `fuel_agent.py` | Main orchestrator script (CLI & interactive mode, 5-step pipeline, cleanup) |
| `scraper_ogra.py` | OGRA website scraper, PDF downloader, text & OCR rate parser |
| `scraper_pso.py` | PSO archives scraper with dynamic pagination |
| `cross_checker.py` | `FuelCrossChecker` engine that reconciles OGRA vs PSO rates and tracks variances |
| `excel_generator.py` | Generates the 3-sheet Excel workbook with live formulas and formatting |
| `pdf_generator.py` | Generates PSO audit PDFs with embedded screenshots and clickable links (`reportlab`) |
| `image_generator.py` | Renders PDFs to PNG (`pypdfium2`) and generates PSO/OGRA visual captures (`Pillow`) |
| `config.py` | URLs, HTTP headers, regex patterns, and date format constants |
| `requirements.txt` | Python package dependencies |
| `run_agent.bat` | Windows batch launcher (auto-detects `.venv` or `..\.venv`) |

---

## Excel Workbook Output

Each run creates a folder named `Fuel_Rates_<DD-Mon-YYYY>_to_<DD-Mon-YYYY>` containing the proof documents and an Excel workbook with 3 sheets:

1. **`Diesel Rates`**:
   - Columns: `Sr. No.`, `From`, `To`, `Rate`, `Days`, `Average` (`=D*E`)
   - Live `=SUM(...)` totals for Days and Subtotals, plus `Month Average=>` (`=F_total/E_total`).
2. **`Petrol Rates`**:
   - Same structured layout and live formulas for Motor Spirit (Petrol).
3. **`OGRA vs PSO Reconciliation`**:
   - Columns: `Date`, `OGRA Diesel`, `PSO Diesel`, `Effective Diesel`, `OGRA Petrol`, `PSO Petrol`, `Effective Petrol`, `Reconciliation Status`, `Primary Source`, `PSO Source Link`, `Notes`.

---

## Requirements

- **Python 3.10+** (3.10, 3.11, or 3.12 recommended)
- Dependencies in `requirements.txt`:
  - `requests` — HTTP requests to OGRA and PSO portals
  - `beautifulsoup4` — HTML parsing for OGRA and PSO pages
  - `pypdf` — Digital text extraction from OGRA PDFs
  - `pypdfium2` — High-resolution PDF-to-PNG rendering
  - `Pillow` — Image generation and manipulation
  - `reportlab` — Audit PDF generation with clickable hyperlinks
  - `openpyxl` — Excel workbook creation with formulas and styling
  - `rapidocr-onnxruntime` *(Optional)* — OCR fallback for scanned OGRA PDFs

---

## Installation & Setup

1. **Clone or download** this repository to your machine.
2. **Create and activate a virtual environment** (recommended):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

---

## Usage

### Command Line
Specify `--start-date` and `--end-date` (supports `DD-Mon-YYYY` like `01-Jul-2026` or `YYYY-MM-DD` like `2026-07-01`), and optionally `--output-dir`:

```powershell
python fuel_agent.py --start-date 01-Jul-2026 --end-date 31-Jul-2026
```

### Interactive Mode
Run without arguments to be prompted for the start and end dates:

```powershell
python fuel_agent.py
```

### Windows Quick Launcher
Double-click `run_agent.bat` to launch the agent in interactive mode (it automatically uses `.venv\Scripts\python.exe` if present).
