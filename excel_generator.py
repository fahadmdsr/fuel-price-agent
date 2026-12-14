"""
Excel Generator Module:
Generates the official Fuel Rates Excel workbook using openpyxl,
faithfully matching the layout, formulas, and formatting shown in the user's reference (Image 2).
"""
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def create_fuel_rates_excel(intervals_data, audit_records, output_path):
    """
    Generate Excel workbook with:
    - Sheet 1: 'Diesel Rates' (matches Image 2 layout with live formulas)
    - Sheet 2: 'Petrol Rates' (same calculation for Motor Spirit)
    - Sheet 3: 'Audit & Cross-Check' (Reconciliation log)
    
    intervals_data: list of dicts:
    [
        {
            'sr_no': 1,
            'from_date': datetime.date(2026, 7, 1),
            'to_date': datetime.date(2026, 7, 3),
            'diesel_rate': 315.96,
            'petrol_rate': 275.60,
            'days': 3,
        },
        ...
    ]
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()

    # Style definitions
    font_header = Font(name="Calibri", size=11, bold=True, color="000000")
    font_bold = Font(name="Calibri", size=11, bold=True)
    font_regular = Font(name="Calibri", size=11)
    font_summary = Font(name="Calibri", size=11, bold=True, color="1F497D")

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    thin_border_side = Side(border_style="thin", color="D3D3D3")
    grid_border = Border(
        left=thin_border_side, right=thin_border_side,
        top=thin_border_side, bottom=thin_border_side
    )
    header_border = Border(
        bottom=Side(border_style="medium", color="000000"),
        top=thin_border_side, left=thin_border_side, right=thin_border_side
    )
    total_top_border = Border(top=Side(border_style="thin", color="000000"))
    double_bottom_border = Border(
        top=Side(border_style="thin", color="000000"),
        bottom=Side(border_style="double", color="000000")
    )

    header_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    # 1. Build Diesel Sheet (Default Sheet)
    ws_diesel = wb.active
    ws_diesel.title = "Diesel Rates"
    _populate_fuel_sheet(
        ws=ws_diesel,
        product_label="Diesel",
        rate_key="diesel_rate",
        intervals_data=intervals_data,
        font_header=font_header,
        font_regular=font_regular,
        font_bold=font_bold,
        font_summary=font_summary,
        align_center=align_center,
        align_right=align_right,
        grid_border=grid_border,
        header_border=header_border,
        total_top_border=total_top_border,
        double_bottom_border=double_bottom_border,
        header_fill=header_fill
    )

    # 2. Build Petrol Sheet
    ws_petrol = wb.create_sheet(title="Petrol Rates")
    _populate_fuel_sheet(
        ws=ws_petrol,
        product_label="Petrol",
        rate_key="petrol_rate",
        intervals_data=intervals_data,
        font_header=font_header,
        font_regular=font_regular,
        font_bold=font_bold,
        font_summary=font_summary,
        align_center=align_center,
        align_right=align_right,
        grid_border=grid_border,
        header_border=header_border,
        total_top_border=total_top_border,
        double_bottom_border=double_bottom_border,
        header_fill=header_fill
    )

    # 3. Build OGRA vs PSO Reconciliation Sheet
    ws_audit = wb.create_sheet(title="OGRA vs PSO Reconciliation")
    _populate_audit_sheet(
        ws=ws_audit,
        audit_records=audit_records,
        font_header=font_header,
        font_regular=font_regular,
        font_bold=font_bold,
        align_center=align_center,
        align_left=align_left,
        align_right=align_right,
        grid_border=grid_border,
        header_fill=header_fill
    )

    try:
        wb.save(output_path)
        return str(output_path)
    except PermissionError:
        alt_path = output_path.parent / f"{output_path.stem}_new.xlsx"
        print(f"\n[WARN] '{output_path.name}' is currently locked/open in another program.")
        print(f" -> Saved updated workbook to: '{alt_path.name}' instead.\n")
        wb.save(alt_path)
        return str(alt_path)


def _populate_fuel_sheet(ws, product_label, rate_key, intervals_data,
                         font_header, font_regular, font_bold, font_summary,
                         align_center, align_right, grid_border, header_border,
                         total_top_border, double_bottom_border, header_fill):
    """Fills a fuel rate sheet matching Image 2 structure exactly."""
    # Headers exactly as in Image 2
    headers = ["Sr No", "From Date", "To Date", f"{product_label} Rate", "Days", "Average"]
    ws.append(headers)

    for col_idx in range(1, 7):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = font_header
        cell.fill = header_fill
        cell.alignment = align_center
        cell.border = header_border

    if not intervals_data:
        ws.cell(row=2, column=1, value="No intervals recorded for this period.")
        return

    current_row = 2
    for item in intervals_data:
        rate_val = item.get(rate_key) or 0.0

        # Format dates as d-mmm-yy (e.g. 1-Jul-26) matching Image 2
        from_str = item["from_date"].strftime("%d-%b-%y") if hasattr(item["from_date"], "strftime") else str(item["from_date"])
        to_str = item["to_date"].strftime("%d-%b-%y") if hasattr(item["to_date"], "strftime") else str(item["to_date"])

        # Row columns:
        # A: Sr No
        # B: From Date
        # C: To Date
        # D: Fuel Rate
        # E: Days
        # F: Average (Formula: Rate * Days) -> =D{row}*E{row}
        formula_avg = f"=D{current_row}*E{current_row}"

        row_vals = [
            item.get("sr_no", current_row - 1),
            from_str,
            to_str,
            rate_val,
            item["days"],
            formula_avg
        ]
        ws.append(row_vals)

        # Apply cell formats
        c_sr = ws.cell(row=current_row, column=1)
        c_from = ws.cell(row=current_row, column=2)
        c_to = ws.cell(row=current_row, column=3)
        c_rate = ws.cell(row=current_row, column=4)
        c_days = ws.cell(row=current_row, column=5)
        c_avg = ws.cell(row=current_row, column=6)

        c_sr.alignment = align_center
        c_from.alignment = align_center
        c_to.alignment = align_center
        c_rate.alignment = align_right
        c_days.alignment = align_right
        c_avg.alignment = align_right

        c_rate.number_format = "0.00"
        c_days.number_format = "0"
        c_avg.number_format = "0.00"

        for cell in [c_sr, c_from, c_to, c_rate, c_days, c_avg]:
            cell.font = font_regular
            cell.border = grid_border

        current_row += 1

    # Add Blank Row before totals (matching Image 2)
    ws.append(["", "", "", "", "", ""])
    current_row += 1

    # Totals Row (Row for sum of Days and sum of Subtotals)
    data_start = 2
    data_end = current_row - 2

    sum_days_formula = f"=SUM(E{data_start}:E{data_end})"
    sum_avg_formula = f"=SUM(F{data_start}:F{data_end})"

    ws.cell(row=current_row, column=5, value=sum_days_formula)
    ws.cell(row=current_row, column=6, value=sum_avg_formula)

    c_sum_days = ws.cell(row=current_row, column=5)
    c_sum_avg = ws.cell(row=current_row, column=6)

    c_sum_days.font = font_bold
    c_sum_avg.font = font_bold
    c_sum_days.alignment = align_right
    c_sum_avg.alignment = align_right
    c_sum_days.number_format = "0"
    c_sum_avg.number_format = "0.00"

    total_row = current_row
    current_row += 2  # Leave space matching Image 2

    # Month Average => Row
    # Column D: "Month Average=>"
    # Column F: =F{total_row}/E{total_row}
    ws.cell(row=current_row, column=4, value="Month Average=>")
    formula_month_avg = f"=F{total_row}/E{total_row}"
    ws.cell(row=current_row, column=6, value=formula_month_avg)

    c_lbl = ws.cell(row=current_row, column=4)
    c_val = ws.cell(row=current_row, column=6)

    c_lbl.font = font_summary
    c_lbl.alignment = align_right
    c_val.font = font_summary
    c_val.alignment = align_right
    c_val.number_format = "0.0000"  # 4 decimal places matching 347.0277 in Image 2!
    c_val.border = double_bottom_border

    # Adjust Column Widths
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)


def _populate_audit_sheet(ws, audit_records, font_header, font_regular, font_bold,
                          align_center, align_left, align_right, grid_border, header_fill):
    """Populates the reconciliation and cross-checking audit log between OGRA and PSO."""
    headers = [
        "Date", "OGRA Diesel", "PSO Diesel", "Effective Diesel",
        "OGRA Petrol", "PSO Petrol", "Effective Petrol",
        "Reconciliation Status", "Primary Source", "PSO Source Link", "Notes"
    ]
    ws.append(headers)

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = font_header
        cell.fill = header_fill
        cell.alignment = align_center
        cell.border = grid_border

    current_row = 2
    for r in audit_records:
        date_str = r["date"].strftime("%d-%b-%Y") if hasattr(r["date"], "strftime") else str(r["date"])
        row_vals = [
            date_str,
            r.get("ogra_diesel") or "N/A",
            r.get("pso_diesel") or "N/A",
            r.get("reconciled_diesel") or 0.0,
            r.get("ogra_petrol") or "N/A",
            r.get("pso_petrol") or "N/A",
            r.get("reconciled_petrol") or 0.0,
            r.get("overall_status", "VERIFIED"),
            r.get("primary_source", "OGRA"),
            r.get("pso_source_url", ""),
            r.get("notes", "")
        ]
        ws.append(row_vals)

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=current_row, column=col_idx)
            cell.font = font_regular
            cell.border = grid_border
            if col_idx in [1, 8, 9]:
                cell.alignment = align_center
            elif col_idx in [2, 3, 4, 5, 6, 7]:
                cell.alignment = align_right
                if isinstance(cell.value, (int, float)):
                    cell.number_format = "0.00"
            else:
                cell.alignment = align_left

        current_row += 1

    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 13)
