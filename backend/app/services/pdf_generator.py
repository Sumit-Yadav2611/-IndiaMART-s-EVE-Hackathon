"""ReportLab PDF generator for Export Quotations, Proforma Invoices, and Document Checklists."""

from __future__ import annotations

import io
from datetime import datetime, timezone
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


NAVY = colors.HexColor("#0F2744")
BLUE = colors.HexColor("#1D4ED8")
LIGHT_BG = colors.HexColor("#F1F5F9")
AMBER_BG = colors.HexColor("#FEF3C7")
BORDER = colors.HexColor("#CBD5E1")


def _build_header(story: list, title: str, subtitle: str, badge_text: str):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Heading1"], fontSize=18, textColor=NAVY, spaceAfter=4)
    sub_style = ParagraphStyle("SubStyle", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor("#475569"), spaceAfter=8)
    badge_style = ParagraphStyle("BadgeStyle", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#92400E"))

    story.append(Paragraph(f"EXPORTSAATHI AI — {title}", title_style))
    story.append(Paragraph(subtitle, sub_style))
    badge_tbl = Table([[Paragraph(f"<b>STATUS:</b> {badge_text}", badge_style)]], colWidths=[175 * mm])
    badge_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#F59E0B")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(badge_tbl)
    story.append(Spacer(1, 8))


def generate_quotation_pdf(
    business_name: str,
    business_location: str,
    buyer_company: str,
    buyer_email: str,
    calc_result: Dict[str, Any],
    is_proforma: bool = False,
    approved: bool = False,
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=9.5, leading=13)
    story: list = []

    doc_title = "PROFORMA INVOICE (DRAFT)" if (is_proforma and not approved) else ("PROFORMA INVOICE" if is_proforma else "EXPORT QUOTATION")
    badge = "APPROVED FOR ISSUE" if approved else "DRAFT — REQUIRES HUMAN APPROVAL & PENDING INPUTS VERIFICATION"
    _build_header(
        story,
        doc_title,
        f"Prepared on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Decision-support export estimate",
        badge,
    )

    meta_data = [
        ["Exporter (Seller)", f"{business_name}, {business_location}"],
        ["Buyer", f"{buyer_company} ({buyer_email})"],
        ["Incoterm & Named Place", f"{calc_result.get('incoterm')} — {calc_result.get('named_place')}"],
        ["Exchange Rate", f"INR {calc_result.get('inr_per_usd')} / USD ({calc_result.get('exchange_rate_source')})"],
        ["Quotation Status", calc_result.get("status", "ESTIMATE")],
    ]
    meta_tbl = Table(meta_data, colWidths=[52 * mm, 123 * mm])
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 10))

    bd = calc_result["breakdown"]
    totals = calc_result["totals"]
    rows = [
        ["Cost / Pricing Component", "Amount (INR)", "Notes"],
        ["Product", f"{calc_result['product_name']} x {calc_result['quantity']} pcs", "User-entered specs"],
        ["Base Manufacturing Cost", f"INR {bd['base_manufacturing_inr']:,.2f}", "Domestic base x qty"],
        ["Customization Cost", f"INR {bd['customization_inr']:,.2f}", "e.g., Brass inlay / special finish"],
        ["Additional Production / Labour", f"INR {bd['additional_production_inr']:,.2f}", "Extra export labour/finishing"],
        ["Export Packaging", f"INR {bd['packaging_inr']:,.2f}", "Corrugated + moisture barrier"],
        ["Inland Transport", f"INR {bd['inland_transport_inr']:,.2f}", "Factory to port/ICD"],
        ["Documentation & CHA", f"INR {bd['documentation_inr']:,.2f}", "Customs, CoO, compliance"],
        ["Port Handling (THC)", f"INR {bd['port_handling_inr']:,.2f}", "Terminal & loading"],
        ["International Freight", f"INR {bd['international_freight_inr']:,.2f}", "Sea/Air carrier quote"],
        ["Marine Insurance", f"INR {bd['insurance_inr']:,.2f}", "Cargo insurance"],
        ["Contingency & Banking", f"INR {bd['contingency_inr'] + bd['banking_charges_inr']:,.2f}", "Buffer + bank fees"],
        ["Total Applicable Cost", f"INR {totals['total_applicable_cost_inr']:,.2f}", f"Per unit: INR {totals['per_unit_cost_inr']:,.2f}"],
        ["Target Profit", f"INR {totals['profit_inr']:,.2f}", f"Margin: {totals['profit_margin_pct']}% (Markup: {totals['equivalent_markup_pct']}%)"],
        ["TOTAL QUOTATION (INR)", f"INR {totals['selling_price_inr']:,.2f}", f"Per unit: INR {totals['per_unit_selling_inr']:,.2f}"],
        ["TOTAL QUOTATION (USD)", f"USD {totals['selling_price_usd']:,.2f}", f"Per unit: USD {totals['per_unit_selling_usd']:,.2f}"],
    ]
    tbl = Table(rows, colWidths=[62 * mm, 45 * mm, 68 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, -2), (-1, -1), LIGHT_BG),
        ("FONTNAME", (0, -2), (-1, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("PADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 10))

    pending = calc_result.get("pending_inputs", [])
    if pending:
        story.append(Paragraph("<b>Pending Inputs (Not Fabricated — Counted as 0 Until Quoted):</b>", body))
        for p in pending:
            story.append(Paragraph(f"• {p['label']}: {p['description']}", body))
        story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Disclaimer:</b> ExportSaathi AI provides decision-support estimates based on user-supplied values. "
        "Verify freight, insurance, bank FX rates, IEC/customs compliance, and buyer credentials with licensed professionals before issuing a binding contract.",
        body,
    ))
    doc.build(story)
    return buf.getvalue()


def generate_checklist_pdf(enquiry_title: str, destination: str, docs: List[Dict[str, Any]]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=14 * mm, bottomMargin=14 * mm)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=8.5, leading=11)
    story: list = []

    _build_header(
        story,
        "EXPORT DOCUMENTATION CHECKLIST",
        f"Enquiry: {enquiry_title} | Destination: {destination} | Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "VERIFY REQUIREMENTS WITH DGFT / ICEGATE / CUSTOMS BROKER",
    )

    rows = [["Document", "Requirement", "Issuing Authority", "Status", "Verification Source"]]
    for d in docs:
        rows.append([
            Paragraph(f"<b>{d.get('name', '')}</b><br/>{d.get('purpose', '')[:90]}", body),
            Paragraph(d.get("requirement_level", ""), body),
            Paragraph(d.get("issuing_authority", ""), body),
            Paragraph(d.get("status", "Not Started"), body),
            Paragraph(d.get("verification_source", ""), body),
        ])

    tbl = Table(rows, colWidths=[52 * mm, 28 * mm, 36 * mm, 24 * mm, 42 * mm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    doc.build(story)
    return buf.getvalue()
