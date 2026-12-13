# ExportSaathi AI

> **Your First Export. Your Trusted AI Trade Partner.**

An AI-powered export trade consultant, buyer verification system, transparent export costing calculator, production feasibility planner, documentation readiness tracker, and Human-in-the-Loop (HITL) business communication assistant built for Indian artisans, small manufacturers, and first-time exporters.

---

## 1. Problem Statement & Problem Understanding

**IndiaMART Hackathon — Problem 8: The First Export**

Kamala Devi runs a family-owned handcrafted Sheesham wood workshop in **Saharanpur, India** with **12 artisans**, assisted digitally by **Pooja**. They receive their first international enquiry from **Oakhaven Home Store**:

- **Requested Order (400 pieces total):** 200 small boxes (**Brass-Inlay variant from Photo 3**), 150 wooden trays, 50 carved wall panels.
- **Hidden Pricing Trap:** Domestic prices are ₹450 (plain box), ₹750 (tray), and ₹2,800 (wall panel). Brass inlay adds ~₹120/piece (+₹24,000 across 200 boxes) — quoting ₹450 causes severe margin loss.
- **Capacity & Deadline Mismatch:** Workshop capacity is ~300 pieces/month with **October Diwali domestic orders already booked**, making a **before mid-November** deadline infeasible.
- **Payment Risk:** Buyer proposed **50% after receiving goods + 50% after 60 days** (unsecured open-account credit).
- **Buyer Identity Signals:** Uses a free webmail address (`gmail.com`) and website contact page lacks a phone number (requires verification without falsely declaring fraud).
- **Compliance & Scam Alert:** Business has GST registration but **no IEC** yet, and Pooja found a suspicious website advertising **24-hour IEC & export licensing for ₹15,000** (official DGFT IEC fee is ₹500 on `dgft.gov.in`).
- **Packaging Gap:** Currently uses newspaper and jute sacks, exposing wood & brass inlay to moisture, mold, tarnishing, and crushing.

---

## 2. Proposed Solution & Key Features

ExportSaathi AI coordinates **8 specialist AI agents** with strict factual safety and mandatory **Human-in-the-Loop approvals**:

1. **Bilingual Hindi & English UI + AI Assistant** (`/assistant`) — Plain-language explanations with suggested prompts, file upload intelligence, confidence labels, and JSON export.
2. **12-Step First Export Enquiry Analyzer** (`/enquiries`) — One-click **"Analyze First Export Enquiry"** workflow surfacing product mismatches, buyer risk, payment risk, capacity bottlenecks, missing costing inputs, compliance checklist, packaging plan, and an approval-gated reply draft.
3. **Interactive Export Cost Calculator** (`/calculator`) — Mathematical EXW, FCA, FOB, CFR, CIF, DAP, and DDP calculator with visible formulas, Margin vs Markup explanation, optional free Frankfurter FX lookup + manual override, pending-input disclosure (never fabricating freight/insurance quotes), CSV export, and ReportLab Quotation/Proforma PDFs.
4. **Buyer Risk & Payment Safety Dashboard** (`/risk`) — 6-category risk heatmap (Identity, Communication, Payment, Order, Documentation, Delivery) separating Verified Facts, Warning Signs, and Assumptions, plus 5 international payment method trade-offs.
5. **Documentation Center & 12-Stage Readiness Tracker** (`/documents`) — Authoritative DGFT, ICEGATE, CBIC, GST, and EPCH links, Sheesham (`Dalbergia sissoo`) timber & ISPM-15 verification prompts, ₹15,000 IEC scam warning, evidence-gated stage completion, and downloadable Checklist PDF.
6. **Production Feasibility Planner** (`/production`) — Evaluates capacity vs Diwali commitments and proposes split shipments or realistic timelines.
7. **Export Packing Assistant** (`/packaging`) — Identifies newspaper/jute sack risks and recommends 5-layer export cartons + moisture barriers.
8. **Human-in-the-Loop Communications & Approvals** (`/communications`) — Generates 6 types of English business emails with Hindi summaries; blocks autonomous sending until explicit human approval.
9. **Export Learning Center** (`/learn`) — Incoterms 2020 guide and official government portal directory.

---

## 3. AI Agent Architecture & Eve Compatibility

ExportSaathi AI uses a modular multi-agent architecture (`backend/app/agents/`) rather than a single monolithic prompt:

| Agent | Module | Responsibility |
| :--- | :--- | :--- |
| **1. Export Orchestrator** | `agents/orchestrator.py` | Intent routing, specialist coordination, conflict detection, bilingual synthesis, HITL gating |
| **2. Buyer Risk Intelligence Agent** | `agents/buyer_risk.py` | Free webmail/missing phone checks, deferred payment detection, 6-category transparent scoring |
| **3. Export Costing Agent** | `agents/costing_agent.py` | Brass-inlay mismatch detection, EXW/FOB/CIF math, missing logistics disclosure |
| **4. Trade Terms Expert** | `agents/trade_terms.py` | Incoterms 2020 (EXW, FCA, FOB, CFR, CIF, DAP, DDP) with Named Place rules |
| **5. Export Documentation Agent** | `agents/documentation.py` | IEC, GST LUT, AD Code, Shipping Bill, e-CoO, timber/ISPM-15 checks, ₹15k scam warning |
| **6. Production Feasibility Agent** | `agents/production.py` | Capacity vs Diwali bookings vs packing buffer timeline analysis |
| **7. Packaging & Logistics Agent** | `agents/packaging.py` | Newspaper/jute assessment, 5-layer export packaging & ISPM-15 compliance prompts |
| **8. Business Reply Writer Agent** | `agents/reply_writer.py` | Polite English B2B email drafting + Hindi explanations + mandatory HITL approval payload |

### Eve Integration Status
The local environment does not have the `eve` CLI or Eve SDK installed (`eve not found`). Rather than inventing non-existent Eve SDK calls, `backend/app/agents/base.py` implements an **Eve-compatible modular abstraction** (`AgentSpec`, `AgentSkill`, `ToolDefinition`, `AgentExecution` audit traces, `ConfidenceLabel` taxonomy, and `ApprovalRequest` HITL gates) ready to bind to Eve runtime hooks/subagents when deployed in an Eve environment.

### Factual Safety & Confidence Taxonomy
Every specialist output distinguishes:
- `Confirmed` | `User-Provided` | `Calculated` | `Estimate` | `Missing Information` | `Requires Official Verification`

---

## 4. Technology Stack

- **Frontend:** Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Lucide Icons, Recharts, React Hook Form, Zod, Vitest + React Testing Library.
- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, ReportLab (PDFs), PyPDF + Pillow (document intelligence), httpx (optional Frankfurter FX API), pytest.
- **Database:** Local SQLite (`backend/exportsaathi.db`) with full relational schema (19 tables).
- **AI Modes:** `GEMINI_API_KEY` (Google Gemini), `OPENAI_API_KEY` (OpenAI-compatible), or **Deterministic Demo Mode** (zero-key local operation).

---

## 5. Database Structure (`backend/app/models.py`)

Relational SQLite schema with foreign keys enabled:
- `users`, `businesses`, `products`, `product_specifications`
- `buyers`, `buyer_verification_records`, `export_enquiries`, `enquiry_items`
- `quotations`, `cost_breakdowns`, `payment_terms`
- `export_documents`, `production_plans`, `packaging_plans`, `readiness_stages`
- `conversations`, `messages`, `agent_executions`, `approval_requests`, `audit_logs`, `uploaded_files`

---

## 6. Local Installation & Startup

### Prerequisites
- Python 3.11+ (tested on Python 3.12.15)
- Node.js 18+ and npm (tested on Node v22.12.0)

### Quick Start (macOS / Linux)
```bash
chmod +x start.sh
./start.sh
```

### Quick Start (Windows)
```bat
start.bat
```

### Manual Setup
**Backend:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Application URLs
- **Frontend App:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **Interactive OpenAPI Docs:** http://localhost:8000/docs

---

## 7. Environment Variables (`.env.example`)

Configure via `.env` in `backend/` and `.env.local` in `frontend/` (names only; never commit keys):
- `AI_PROVIDER_MODE` (`auto` | `gemini` | `openai` | `demo`)
- `GEMINI_API_KEY`, `GEMINI_MODEL`
- `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`
- `DATABASE_URL`, `UPLOAD_DIR`, `MAX_UPLOAD_SIZE_MB`
- `CORS_ORIGINS`, `RATE_LIMIT_PER_MINUTE`, `ENABLE_LIVE_EXCHANGE_RATE`
- `NEXT_PUBLIC_API_URL`

---

## 8. Key API Endpoints

- `GET /api/health` — System health, AI mode, Eve runtime status
- `GET /api/dashboard` — Readiness score, enquiries, high-risk alerts, approvals, audit trail
- `GET / POST /api/enquiries`, `POST /api/enquiries/{id}/analyze` — 12-step multi-agent analysis
- `POST /api/costing/calculate`, `GET /api/costing/exchange-rate`, `POST /api/costing/pdf`, `GET /api/trade-terms`
- `POST /api/risk/check` — Buyer risk & payment safety check
- `GET / PATCH /api/documents/{enquiry_id}`, `GET / PATCH /api/readiness/{enquiry_id}`, `GET /api/documents/{enquiry_id}/pdf`
- `POST /api/production/check`, `POST /api/packaging/assess`
- `POST /api/assistant/chat`, `GET /api/assistant/conversations`
- `GET /api/approvals`, `POST /api/approvals/draft-email`, `POST /api/approvals/{id}/decide`
- `POST /api/uploads` — Safe file upload + extraction + validation

---

## 9. Testing Instructions

**Backend & AI Critical Scenario Tests (14 tests):**
```bash
cd backend
.venv/bin/pytest -v
```
**Frontend Unit Tests (3 tests):**
```bash
cd frontend
CI=true npm test
```
**Frontend Production Build Verification:**
```bash
cd frontend
npm run build
```

---

## 10. 3–5 Minute Hackathon Demo Scenario

1. **Landing & Language Toggle** (`/`): Toggle **EN ↔ हिंदी** to demonstrate artisan-first accessibility, then open **Launch Kamala Devi Demo Scenario**.
2. **Enquiry Workspace** (`/enquiries`): Show the preloaded **Oakhaven Home Store** enquiry and click **Analyze First Export Enquiry** to run all 8 specialist agents across the 12-step workflow.
3. **Cost Calculator** (`/calculator`): Show the +₹120 brass-inlay adjustment, transparent EXW/FOB/CIF formulas, unfabricated pending logistics inputs, and download a draft **Quotation PDF**.
4. **Buyer Risk & Docs** (`/risk` & `/documents`): Highlight the 60-day payment risk vs free-email nuance, the **₹15,000 IEC scam alert** (`dgft.gov.in` ₹500 official fee), and evidence-gated readiness stages.
5. **HITL Approval** (`/communications`): Inspect the drafted English reply + Hindi summary and explicitly click **Approve** (proving nothing is ever sent autonomously).

---

## 11. Known Limitations & Future Improvements

- **Known Limitations:** External customs registries, live forwarder freight quotes, ECGC credit reports, and DGFT API filings are not directly integrated (no fabricated data is substituted; users enter real quotes or verify on official portals). Eve CLI/SDK was unavailable in the build environment so an Eve-compatible modular layer is used.
- **Future Improvements:** Direct ICEGATE/DGFT API sandbox connectors, WhatsApp Business voice/text integration in Hindi/regional languages, and automated freight-forwarder RFQ comparison.
