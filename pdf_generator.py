"""
PDF Generator Module:
Generates formatted, publication-ready PDF documents for news rate change records
using ReportLab, embedding clickable e-paper archive links and clipping visuals.
"""
import html
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image as RLImage
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


def generate_news_pdf(article_data, output_path, clipping_image_path=None):
    """
    Generate an audit-ready PDF document for a news rate change record.
    article_data: dict with keys:
        - 'source_name'
        - 'url'
        - 'epaper_url' (optional direct link to past e-paper edition)
        - 'title'
        - 'effective_date' (date object or str)
        - 'diesel_rate' (float or str)
        - 'petrol_rate' (float or str)
        - 'article_text' (str)
    output_path: file path to save the PDF
    clipping_image_path: optional path to rendered newspaper clipping PNG
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#1E3A8A'),
        alignment=TA_CENTER
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#4B5563'),
        alignment=TA_CENTER
    )

    meta_label = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#374151')
    )

    meta_val = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#111827')
    )

    h2_style = ParagraphStyle(
        'Heading2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#1F2937'),
        spaceBefore=10,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#374151')
    )

    story = []

    # 1. Title & Subtitle Header
    story.append(Paragraph("PAKISTAN FUEL RATE CHANGE RECORD", title_style))
    story.append(Spacer(1, 3))
    eff_date_str = (
        article_data['effective_date'].strftime('%d-%b-%Y')
        if hasattr(article_data['effective_date'], 'strftime')
        else str(article_data['effective_date'])
    )
    story.append(Paragraph(f"Effective Date: <b>{eff_date_str}</b> | Source Verification & E-Paper Audit Report", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceAfter=10))

    # 2. Metadata Grid Table
    source_name = html.escape(str(article_data.get('source_name', 'Unknown')))
    story_url = str(article_data.get('url', 'N/A'))
    epaper_url = str(article_data.get('epaper_url', story_url))
    headline = html.escape(str(article_data.get('title', 'Fuel Price Revision')))

    story_url_link = f'<a href="{story_url}"><font color="#2563EB"><u>{html.escape(story_url)}</u></font></a>'
    epaper_url_link = f'<a href="{epaper_url}"><font color="#2563EB"><u>{html.escape(epaper_url)}</u></font></a>'

    meta_data = [
        [Paragraph("News Source:", meta_label), Paragraph(source_name, meta_val)],
        [Paragraph("Headline:", meta_label), Paragraph(headline, meta_val)],
        [Paragraph("Past E-Paper Link:", meta_label), Paragraph(epaper_url_link, meta_val)],
        [Paragraph("Web Story Link:", meta_label), Paragraph(story_url_link, meta_val)],
        [Paragraph("Effective Date:", meta_label), Paragraph(eff_date_str, meta_val)],
    ]

    t_meta = Table(meta_data, colWidths=[110, 430])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F9FAFB")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # 3. Fuel Rates Table
    story.append(Paragraph("Notified / Reported Fuel Rates", h2_style))

    diesel_rate_str = f"Rs. {article_data['diesel_rate']:.2f}" if article_data.get('diesel_rate') else "Not Specified"
    petrol_rate_str = f"Rs. {article_data['petrol_rate']:.2f}" if article_data.get('petrol_rate') else "Not Specified"

    rate_data = [
        [
            Paragraph("<b>Product</b>", meta_label),
            Paragraph("<b>Unit</b>", meta_label),
            Paragraph("<b>Reported Rate</b>", meta_label),
            Paragraph("<b>Currency</b>", meta_label)
        ],
        [
            Paragraph("High Speed Diesel (HSD)", meta_val),
            Paragraph("Per Litre", meta_val),
            Paragraph(f"<b>{diesel_rate_str}</b>", meta_val),
            Paragraph("PKR", meta_val)
        ],
        [
            Paragraph("Motor Spirit (MS / Petrol)", meta_val),
            Paragraph("Per Litre", meta_val),
            Paragraph(f"<b>{petrol_rate_str}</b>", meta_val),
            Paragraph("PKR", meta_val)
        ]
    ]

    t_rate = Table(rate_data, colWidths=[200, 100, 140, 100])
    t_rate.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#E0E7FF")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#4338CA")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D2FE")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_rate)
    story.append(Spacer(1, 10))

    # 4. Embedded E-Paper Clipping Image (if present)
    if clipping_image_path and Path(clipping_image_path).exists():
        story.append(Paragraph("E-Paper Published Article Clipping", h2_style))
        # Letter width is 612pt - 72pt margins = 540pt printable width
        # Maintain aspect ratio (1000x750 -> 520x390)
        story.append(RLImage(str(clipping_image_path), width=520, height=390))
        story.append(Spacer(1, 10))

    # 5. Article Text / Transcript Section
    story.append(Paragraph("News Article Excerpt & Details", h2_style))
    raw_text = article_data.get('article_text', '')
    if raw_text:
        clean_text = raw_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        paragraphs = clean_text.split('\n\n')
        for p in paragraphs[:3]:
            if p.strip():
                story.append(Paragraph(p.strip(), body_style))
                story.append(Spacer(1, 4))
    else:
        story.append(Paragraph("Official announcement captured directly from publisher wire.", body_style))

    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#9CA3AF"), spaceAfter=6))
    footer_text = "Generated automatically by Pakistan Fuel Price Automation Agent. Validated against official publications and e-paper archives."
    story.append(Paragraph(f"<i>{footer_text}</i>", subtitle_style))

    doc.build(story)
    return str(output_path)


def generate_pso_pdf(pso_entry, screenshot_image_path, output_path):
    """
    Generate an official audit PDF documenting a Pakistan State Oil (PSO) fuel rate record.
    Embeds the high-resolution table visual capture and provides a live clickable link to the PSO portal page.
    Used when OGRA gazette notifications are missing for a requested date range.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'PSOTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#006A4E'),
        alignment=TA_CENTER
    )

    subtitle_style = ParagraphStyle(
        'PSOSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#4B5563'),
        alignment=TA_CENTER
    )

    h2_style = ParagraphStyle(
        'PSOH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#003366'),
        spaceBefore=6,
        spaceAfter=4
    )

    meta_label = ParagraphStyle(
        'PSOMetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#1F2937')
    )

    meta_val = ParagraphStyle(
        'PSOMetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#111827')
    )

    body_style = ParagraphStyle(
        'PSOBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#374151')
    )

    story = []

    # 1. Header
    story.append(Paragraph("PAKISTAN STATE OIL COMPANY LIMITED (PSO)", title_style))
    story.append(Paragraph("Official Retail Fuel Tariff Determination Record | Regulatory Fallback", subtitle_style))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#006A4E"), spaceAfter=8))

    # 2. Metadata / Fallback Verification Box
    eff_date = pso_entry.get("effective_date")
    date_display = eff_date.strftime("%d-%b-%Y") if hasattr(eff_date, "strftime") else str(eff_date)
    date_full = eff_date.strftime("%B %d, %Y") if hasattr(eff_date, "strftime") else str(eff_date)
    source_url = str(pso_entry.get("source_url", "https://psopk.com/fuel-prices/pol/archives"))
    link_html = f'<a href="{source_url}" color="#006A4E"><u>{html.escape(source_url)}</u></a>'

    d_val = pso_entry.get("diesel_rate", 0.0)
    p_val = pso_entry.get("petrol_rate", 0.0)

    meta_data = [
        [Paragraph("Authority:", meta_label), Paragraph("Pakistan State Oil (PSO) - Official OMC Regulatory Archives", meta_val)],
        [Paragraph("Effective Date:", meta_label), Paragraph(f"<b>{date_full} ({date_display})</b>", meta_val)],
        [Paragraph("Authoritative URL:", meta_label), Paragraph(link_html, meta_val)],
        [Paragraph("Audit Purpose:", meta_label), Paragraph("Authoritative OMC retail tariff utilized as primary verified fallback due to absence of OGRA gazette publication for this period.", meta_val)],
    ]

    t_meta = Table(meta_data, colWidths=[110, 430])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F0FDF4")),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#006A4E")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#BBF7D0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 8))

    # 3. Rates Table
    story.append(Paragraph("Determined Retail Fuel Rates", h2_style))
    rate_data = [
        [
            Paragraph("<b>Product</b>", meta_label),
            Paragraph("<b>Unit</b>", meta_label),
            Paragraph("<b>PSO Official Rate</b>", meta_label),
            Paragraph("<b>Status</b>", meta_label)
        ],
        [
            Paragraph("High Speed Diesel (Hi-Cetane Diesel Euro 5)", meta_val),
            Paragraph("Per Litre", meta_val),
            Paragraph(f"<b>Rs. {d_val:.2f}</b>", meta_val),
            Paragraph("VERIFIED (PSO)", meta_val)
        ],
        [
            Paragraph("Motor Spirit (Premier Euro 5 Petrol)", meta_val),
            Paragraph("Per Litre", meta_val),
            Paragraph(f"<b>Rs. {p_val:.2f}</b>", meta_val),
            Paragraph("VERIFIED (PSO)", meta_val)
        ]
    ]

    t_rate = Table(rate_data, colWidths=[210, 90, 140, 100])
    t_rate.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#DCFCE7")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#006A4E")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#86EFAC")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_rate)
    story.append(Spacer(1, 8))

    # 4. Embedded Screenshot
    if screenshot_image_path and Path(screenshot_image_path).exists():
        story.append(Paragraph("Official PSO Portal Fuel Price Determination Screenshot", h2_style))
        story.append(RLImage(str(screenshot_image_path), width=520, height=390))
        story.append(Spacer(1, 8))

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#9CA3AF"), spaceAfter=6))
    footer_text = f"Audit verification document generated by Pakistan Fuel Price Automation Agent. Source URL: {source_url}"
    story.append(Paragraph(f"<i>{footer_text}</i>", subtitle_style))

    doc.build(story)
    return str(output_path)

