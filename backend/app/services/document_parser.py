"""Document intelligence & validation service for PDFs, text enquiries, catalogues, and product images."""

from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image
from pypdf import PdfReader


ALLOWED_EXTENSIONS = {".pdf", ".txt", ".csv", ".json", ".png", ".jpg", ".jpeg", ".webp"}


def parse_and_validate_upload(
    file_bytes: bytes,
    filename: str,
    document_type: str = "buyer_enquiry",
    known_catalog: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    """Extract text/metadata and validate for missing fields, price conflicts, and inconsistencies without altering the file."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}")

    extracted: Dict[str, Any] = {
        "filename": filename,
        "extension": ext,
        "document_type": document_type,
        "text_preview": "",
        "detected_emails": [],
        "detected_quantities": [],
        "detected_prices_inr": [],
        "detected_payment_mentions": [],
        "detected_deadline_mentions": [],
        "detected_products": [],
        "image_metadata": None,
    }
    findings: List[Dict[str, str]] = []

    raw_text = ""
    if ext == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            pages = [p.extract_text() or "" for p in reader.pages]
            raw_text = "\n".join(pages).strip()
            extracted["page_count"] = len(reader.pages)
            if not raw_text:
                findings.append({
                    "severity": "warning",
                    "code": "EMPTY_PDF_TEXT",
                    "message": "No selectable text found in PDF (it may be a scanned image PDF). Please verify details manually.",
                })
        except Exception as exc:
            findings.append({
                "severity": "error",
                "code": "PDF_PARSE_ERROR",
                "message": f"Could not extract text from PDF: {exc}",
            })
    elif ext in {".png", ".jpg", ".jpeg", ".webp"}:
        try:
            with Image.open(io.BytesIO(file_bytes)) as img:
                extracted["image_metadata"] = {
                    "format": img.format,
                    "mode": img.mode,
                    "width_px": img.width,
                    "height_px": img.height,
                }
            if document_type == "product_image":
                findings.append({
                    "severity": "info",
                    "code": "IMAGE_INSPECTION_REQUIRED",
                    "message": "Product image uploaded. Confirm whether photo shows plain wood or value-added craftsmanship (e.g., brass inlay) so costing matches the exact variant.",
                })
        except Exception as exc:
            findings.append({
                "severity": "error",
                "code": "IMAGE_PARSE_ERROR",
                "message": f"Invalid or corrupted image file: {exc}",
            })
    elif ext == ".json":
        try:
            parsed = json.loads(file_bytes.decode("utf-8", errors="replace"))
            raw_text = json.dumps(parsed, indent=2)
            extracted["structured_json"] = parsed
        except Exception as exc:
            findings.append({
                "severity": "error",
                "code": "JSON_PARSE_ERROR",
                "message": f"Invalid JSON format: {exc}",
            })
    elif ext == ".csv":
        text = file_bytes.decode("utf-8", errors="replace")
        raw_text = text
        try:
            rows = list(csv.DictReader(io.StringIO(text)))
            extracted["csv_row_count"] = len(rows)
            extracted["csv_headers"] = list(rows[0].keys()) if rows else []
        except Exception as exc:
            findings.append({
                "severity": "warning",
                "code": "CSV_PARSE_WARNING",
                "message": f"CSV parsing issue: {exc}",
            })
    else:
        raw_text = file_bytes.decode("utf-8", errors="replace")

    if raw_text:
        extracted["text_preview"] = raw_text[:1500]
        lower = raw_text.lower()

        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_text)
        extracted["detected_emails"] = sorted(set(emails))

        qty_matches = re.findall(r"(\d{1,6})\s*(?:pcs|pieces|units|boxes|trays|panels|nos)\b", lower)
        extracted["detected_quantities"] = [int(q) for q in qty_matches]

        price_matches = re.findall(r"(?:rs\.?|inr|₹)\s*([0-9,]+(?:\.\d+)?)", lower)
        extracted["detected_prices_inr"] = [float(p.replace(",", "")) for p in price_matches]

        for kw in ["advance", "60 days", "after receiving", "after delivery", "letter of credit", "lc", "open account", "net 30", "net 60"]:
            if kw in lower:
                extracted["detected_payment_mentions"].append(kw)

        for kw in ["november", "december", "october", "urgent", "deadline", "before ", "weeks", "days"]:
            if kw in lower:
                extracted["detected_deadline_mentions"].append(kw)

        for prod_kw in ["box", "boxes", "brass inlay", "brass-inlay", "tray", "trays", "wall panel", "wall panels", "sheesham"]:
            if prod_kw in lower:
                extracted["detected_products"].append(prod_kw)

        # Validation checks
        if document_type in {"buyer_enquiry", "invoice", "catalogue"}:
            if not emails and document_type == "buyer_enquiry":
                findings.append({
                    "severity": "warning",
                    "code": "MISSING_EMAIL",
                    "message": "No buyer email address detected in the uploaded enquiry.",
                })
            if not re.search(r"(\+\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3,4}[\s.-]?\d{4}", raw_text):
                findings.append({
                    "severity": "warning",
                    "code": "MISSING_PHONE",
                    "message": "No phone number found in the uploaded document. Independent phone/business verification is recommended.",
                })
            if not any(c in lower for c in ["usa", "uk", "united states", "united kingdom", "germany", "france", "canada", "australia", "uae", "dubai", "europe", "destination", "port"]):
                findings.append({
                    "severity": "warning",
                    "code": "MISSING_DESTINATION",
                    "message": "Destination country or port of discharge is not clearly stated; required before confirming freight and export compliance rules.",
                })
            if "brass" in lower and ("450" in raw_text or "plain" in lower):
                findings.append({
                    "severity": "critical",
                    "code": "PRICE_VARIANT_CONFLICT",
                    "message": "Document mentions brass inlay alongside ₹450/plain box pricing. Confirm customization cost (~₹120/piece) so it is not under-quoted.",
                })
            if any(term in lower for term in ["after receiving", "60 days", "net 60"]):
                findings.append({
                    "severity": "critical",
                    "code": "UNSECURED_DEFERRED_PAYMENT",
                    "message": "Deferred payment after delivery / 60 days detected. High default risk for a first-time exporter without LC/ECGC/advance safeguards.",
                })
            if "signature" not in lower and "regards" not in lower and "authorised" not in lower and "authorized" not in lower:
                findings.append({
                    "severity": "info",
                    "code": "NO_SIGNATURE_DETECTED",
                    "message": "No formal signature or authorized signatory block detected.",
                })

            if known_catalog:
                for cat_item in known_catalog:
                    name = cat_item.get("name", "").lower()
                    base_price = cat_item.get("domestic_base_price_inr")
                    if name and name in lower and base_price and extracted["detected_prices_inr"]:
                        for p in extracted["detected_prices_inr"]:
                            if p < base_price * 0.8:
                                findings.append({
                                    "severity": "warning",
                                    "code": "PRICE_BELOW_CATALOG",
                                    "message": f"Detected price ₹{p:,.0f} is lower than catalog base price ₹{base_price:,.0f} for '{cat_item.get('name')}'.",
                                })

    return {
        "extracted_data": extracted,
        "validation_findings": findings,
        "original_file_preserved": True,
    }
