"""Security & Document Intelligence Upload validation tests."""


def test_upload_rejects_disallowed_extension(client):
    res = client.post(
        "/api/uploads",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        data={"document_type": "buyer_enquiry"},
    )
    assert res.status_code == 400


def test_upload_parses_enquiry_and_flags_mismatches(client):
    sample_email = (
        b"From: buyer@gmail.com\n"
        b"We want 200 boxes with brass inlay at Rs 450 per piece.\n"
        b"Payment: 50% after receiving goods, 50% after 60 days.\n"
    )
    res = client.post(
        "/api/uploads",
        files={"file": ("enquiry.txt", sample_email, "text/plain")},
        data={"document_type": "buyer_enquiry", "enquiry_id": "1"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["original_file_preserved"] is True
    codes = {f["code"] for f in data["validation_findings"]}
    assert "PRICE_VARIANT_CONFLICT" in codes
    assert "UNSECURED_DEFERRED_PAYMENT" in codes
    assert "MISSING_DESTINATION" in codes
