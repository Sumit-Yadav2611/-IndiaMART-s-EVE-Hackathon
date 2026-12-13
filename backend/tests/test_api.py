"""API & Database integration tests for ExportSaathi AI."""


def test_health_and_dashboard_endpoints(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["enquiries"] >= 1

    d = client.get("/api/dashboard")
    assert d.status_code == 200
    dash = d.json()
    assert dash["business"]["operator_name"] == "Pooja"
    assert dash["readiness"]["total_stages"] == 12
    assert len(dash["high_risk_alerts"]) >= 3


def test_full_12_step_demo_analysis_and_hitl_approval_flow(client):
    res = client.post("/api/enquiries/1/analyze")
    assert res.status_code == 200
    body = res.json()
    assert len(body["steps_12"]) == 12
    assert len(body["conflicts_detected"]) >= 4
    approval_id = body["approval_request_id"]
    assert approval_id > 0

    # Approve via HITL endpoint
    dec = client.post(
        f"/api/approvals/{approval_id}/decide",
        json={"decision": "APPROVED", "reviewer_note": "Verified with Kamala Devi"},
    )
    assert dec.status_code == 200
    assert dec.json()["status"] == "APPROVED"


def test_readiness_cannot_complete_without_evidence(client):
    readiness = client.get("/api/readiness/1").json()
    stage_id = readiness["stages"][0]["id"]
    bad = client.patch(
        f"/api/readiness/stage/{stage_id}",
        json={"status": "Completed", "evidence_confirmed": False, "evidence_note": ""},
    )
    assert bad.status_code == 400


def test_pdf_generation_endpoints(client):
    q_pdf = client.post(
        "/api/costing/pdf",
        json={
            "enquiry_id": 1,
            "product_name": "Small Wooden Box (Brass-Inlay)",
            "quantity": 200,
            "incoterm": "FOB",
            "named_place": "Nhava Sheva",
            "domestic_base_cost_inr": 450,
            "customization_cost_inr": 120,
        },
    )
    assert q_pdf.status_code == 200
    assert q_pdf.headers["content-type"] == "application/pdf"
    assert q_pdf.content.startswith(b"%PDF")

    c_pdf = client.get("/api/documents/1/pdf")
    assert c_pdf.status_code == 200
    assert c_pdf.content.startswith(b"%PDF")
