"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  CheckCircle2,
  FileUp,
  Play,
  Plus,
  ShieldAlert,
  Sparkles,
  Upload,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ApprovalModal } from "@/components/ApprovalModal";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function EnquiriesPage() {
  const { t } = useLanguage();
  const [enquiries, setEnquiries] = useState<any[]>([]);
  const [selected, setSelected] = useState<any | null>(null);
  const [analysis, setAnalysis] = useState<any | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const [uploadResult, setUploadResult] = useState<any | null>(null);
  const [approvalToReview, setApprovalToReview] = useState<any | null>(null);
  const [statusMsg, setStatusMsg] = useState<string>("");

  // Create form state
  const [title, setTitle] = useState("");
  const [buyerCompany, setBuyerCompany] = useState("");
  const [buyerEmail, setBuyerEmail] = useState("");
  const [buyerWebsite, setBuyerWebsite] = useState("");
  const [destination, setDestination] = useState("");
  const [deadline, setDeadline] = useState("Before mid-November");
  const [paymentTerms, setPaymentTerms] = useState("");
  const [prodName, setProdName] = useState("Small Wooden Box");
  const [variant, setVariant] = useState("Brass-Inlay (Photo 3)");
  const [qty, setQty] = useState(100);
  const [basePrice, setBasePrice] = useState(450);
  const [customCost, setCustomCost] = useState(120);

  const loadEnquiries = async () => {
    const list = await api.getEnquiries();
    setEnquiries(list);
    if (list.length > 0 && !selected) {
      setSelected(list[0]);
    }
  };

  useEffect(() => {
    loadEnquiries().catch(() => {});
  }, []);

  const handleAnalyze = async () => {
    if (!selected) return;
    setAnalyzing(true);
    setStatusMsg("");
    try {
      const res = await api.analyzeEnquiry(selected.id);
      setAnalysis(res);
      await loadEnquiries();
    } catch (e: any) {
      setStatusMsg(e.message);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const created = await api.createEnquiry({
        title,
        destination_country: destination || "Unspecified",
        delivery_deadline_label: deadline,
        proposed_payment_terms: paymentTerms,
        buyer: {
          company_name: buyerCompany,
          email: buyerEmail,
          website: buyerWebsite || null,
          country: destination || "Unspecified",
        },
        items: [
          {
            product_name: prodName,
            requested_variant: variant,
            quantity: Number(qty),
            domestic_base_price_inr: Number(basePrice),
            customization_cost_inr: Number(customCost),
          },
        ],
      });
      setShowCreate(false);
      setSelected(created);
      setAnalysis(null);
      await loadEnquiries();
    } catch (err: any) {
      setStatusMsg(err.message);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !selected) return;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("document_type", "buyer_enquiry");
    fd.append("enquiry_id", String(selected.id));
    try {
      const res = await api.uploadFile(fd);
      setUploadResult(res);
    } catch (err: any) {
      setStatusMsg(err.message);
    }
  };

  const openApproval = async () => {
    if (!analysis?.approval_request_id) return;
    const all = await api.getApprovals();
    const found = all.find((a: any) => a.id === analysis.approval_request_id);
    if (found) setApprovalToReview(found);
  };

  const handleDecide = async (id: number, decision: "APPROVED" | "REJECTED", note: string) => {
    await api.decideApproval(id, decision, note);
    setStatusMsg(`Approval #${id} marked as ${decision}.`);
  };

  return (
    <AppShell
      title={t("Export Enquiry Workspace", "निर्यात पूछताछ कार्यक्षेत्र")}
      subtitle={t(
        "Inspect buyer emails, detect product/price mismatches, and run the 12-step First Export Analysis",
        "खरीदार के ईमेल की जांच करें और 12-चरणीय मल्टी-एजेंट विश्लेषण चलाएं"
      )}
    >
      <div className="space-y-6">
        {/* Top Action Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex flex-wrap items-center gap-2">
            {enquiries.map((enq) => (
              <button
                key={enq.id}
                onClick={() => {
                  setSelected(enq);
                  setAnalysis(null);
                }}
                className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition ${
                  selected?.id === enq.id
                    ? "bg-navy-900 text-white border-navy-900"
                    : "bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100"
                }`}
              >
                {enq.buyer?.company_name || enq.title} ({enq.items?.reduce((s: number, i: any) => s + i.quantity, 0)} pcs)
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowCreate(!showCreate)}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <Plus className="w-4 h-4" />
              <span>{t("New Enquiry", "नई पूछताछ")}</span>
            </button>
            {selected && (
              <button
                onClick={handleAnalyze}
                disabled={analyzing}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-600 text-white text-xs sm:text-sm font-semibold hover:bg-brand-700 shadow-sm disabled:opacity-50"
              >
                <Play className="w-4 h-4" />
                <span>
                  {analyzing
                    ? t("Running 8 Specialist Agents...", "8 AI एजेंट जांच कर रहे हैं...")
                    : t("Analyze First Export Enquiry", "पहली निर्यात पूछताछ का विश्लेषण करें")}
                </span>
              </button>
            )}
          </div>
        </div>

        {statusMsg && (
          <div className="p-3.5 rounded-xl bg-blue-50 border border-blue-200 text-xs text-blue-900 font-medium">
            {statusMsg}
          </div>
        )}

        {/* Create New Enquiry Form */}
        {showCreate && (
          <form onSubmit={handleCreate} className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <h3 className="font-bold text-navy-900">Create New Export Enquiry</h3>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
              <input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Enquiry Title *" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input required value={buyerCompany} onChange={(e) => setBuyerCompany(e.target.value)} placeholder="Buyer Company *" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input required type="email" value={buyerEmail} onChange={(e) => setBuyerEmail(e.target.value)} placeholder="Buyer Email *" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input value={buyerWebsite} onChange={(e) => setBuyerWebsite(e.target.value)} placeholder="Buyer Website" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input value={destination} onChange={(e) => setDestination(e.target.value)} placeholder="Destination Country (or Unspecified)" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input value={deadline} onChange={(e) => setDeadline(e.target.value)} placeholder="Delivery Deadline" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input value={paymentTerms} onChange={(e) => setPaymentTerms(e.target.value)} placeholder="Proposed Payment Terms" className="border border-slate-300 rounded-lg px-3 py-2 sm:col-span-2" />
            </div>
            <div className="grid sm:grid-cols-5 gap-3 text-sm pt-2 border-t border-slate-100">
              <input value={prodName} onChange={(e) => setProdName(e.target.value)} placeholder="Product" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input value={variant} onChange={(e) => setVariant(e.target.value)} placeholder="Variant" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value))} placeholder="Qty" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input type="number" min={0} value={basePrice} onChange={(e) => setBasePrice(Number(e.target.value))} placeholder="Domestic Base ₹" className="border border-slate-300 rounded-lg px-3 py-2" />
              <input type="number" min={0} value={customCost} onChange={(e) => setCustomCost(Number(e.target.value))} placeholder="Customization ₹" className="border border-slate-300 rounded-lg px-3 py-2" />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowCreate(false)} className="px-4 py-2 rounded-lg border text-xs">Cancel</button>
              <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold">Save Enquiry</button>
            </div>
          </form>
        )}

        {/* Selected Enquiry Overview */}
        {selected && (
          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
              <div className="flex items-start justify-between">
                <div>
                  <span className="text-[11px] font-bold uppercase tracking-wider text-brand-600">
                    {selected.is_demo_scenario ? "Hackathon Demo Scenario" : "Export Enquiry"}
                  </span>
                  <h2 className="font-bold text-navy-900 text-base mt-0.5">{selected.title}</h2>
                </div>
                <span className="px-2.5 py-1 rounded-full text-[11px] font-semibold bg-amber-50 text-amber-800 border border-amber-200">
                  {selected.status}
                </span>
              </div>

              <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 text-xs space-y-1.5">
                <div><span className="font-semibold">Buyer:</span> {selected.buyer?.company_name}</div>
                <div><span className="font-semibold">Email:</span> {selected.buyer?.email} {selected.buyer?.is_free_webmail && <span className="text-amber-700 font-semibold">(Free Webmail)</span>}</div>
                <div><span className="font-semibold">Website Phone:</span> {selected.buyer?.has_website_phone ? "Listed" : "Missing on contact page"}</div>
                <div><span className="font-semibold">Destination:</span> {selected.destination_country}</div>
                <div><span className="font-semibold">Deadline:</span> {selected.delivery_deadline_label}</div>
                <div><span className="font-semibold">Proposed Payment:</span> {selected.proposed_payment_terms}</div>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">Line Items & Price Mismatch Check</h3>
                <div className="space-y-2">
                  {selected.items.map((item: any) => (
                    <div key={item.id} className="p-3 rounded-xl border border-slate-200 text-xs">
                      <div className="flex items-center justify-between font-semibold text-slate-800">
                        <span>{item.quantity} × {item.product_name} ({item.requested_variant})</span>
                        <span>₹{item.domestic_base_price_inr}/pc base</span>
                      </div>
                      {item.price_mismatch_detected && (
                        <div className="mt-1.5 text-rose-700 bg-rose-50 border border-rose-200 rounded-lg p-2 flex items-start gap-1.5">
                          <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                          <span>{item.mismatch_note} (+₹{item.customization_cost_inr}/pc customization)</span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Document / Image Intelligence Upload */}
              <div className="pt-3 border-t border-slate-200">
                <label className="block text-xs font-bold text-slate-700 mb-2">
                  <FileUp className="w-4 h-4 inline mr-1 text-brand-600" />
                  Upload Buyer Enquiry / Invoice / Product Photo (.pdf, .txt, .csv, .png, .jpg)
                </label>
                <label className="flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl border border-dashed border-slate-300 bg-slate-50 hover:bg-slate-100 cursor-pointer text-xs font-medium text-slate-700">
                  <Upload className="w-4 h-4 text-brand-600" />
                  <span>Select File for Document Intelligence Check</span>
                  <input type="file" onChange={handleFileUpload} className="hidden" />
                </label>
                {uploadResult && (
                  <div className="mt-3 p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-1.5">
                    <div className="font-semibold text-navy-900">
                      Parsed: {uploadResult.original_filename} (Original preserved)
                    </div>
                    {uploadResult.validation_findings?.map((f: any, idx: number) => (
                      <div key={idx} className={`p-2 rounded-lg ${f.severity === "critical" ? "bg-rose-50 text-rose-800" : "bg-amber-50 text-amber-800"}`}>
                        <b>{f.code}:</b> {f.message}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Right Pane: 12-Step Analysis Results */}
            <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              {!analysis ? (
                <div className="h-full flex flex-col items-center justify-center text-center py-12 px-4 space-y-4">
                  <Sparkles className="w-10 h-10 text-brand-600" />
                  <h3 className="text-lg font-bold text-navy-900">
                    {t("Click 'Analyze First Export Enquiry' to Run All 8 AI Agents", "सभी 8 AI एजेंट चलाने के लिए 'पहली निर्यात पूछताछ का विश्लेषण करें' पर क्लिक करें")}
                  </h3>
                  <p className="text-xs text-slate-500 max-w-md">
                    Executes the 12-step First Export workflow: extracts items, catches the ₹120 brass-inlay mismatch, checks Oakhaven buyer/payment risk, checks October Diwali capacity, builds the DGFT checklist, flags the ₹15,000 IEC scam, and queues an approval-gated reply.
                  </p>
                  <button
                    onClick={handleAnalyze}
                    disabled={analyzing}
                    className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-brand-600 text-white text-sm font-semibold hover:bg-brand-700"
                  >
                    <Play className="w-4 h-4" />
                    <span>{analyzing ? "Analyzing..." : "Analyze First Export Enquiry"}</span>
                  </button>
                </div>
              ) : (
                <div className="space-y-5">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3">
                    <div>
                      <h3 className="font-bold text-navy-900">12-Step Multi-Agent Analysis Complete</h3>
                      <p className="text-xs text-slate-500">
                        Orchestrator: {analysis.orchestrator} • Mode: {analysis.provider_mode.toUpperCase()} • {analysis.duration_ms}ms
                      </p>
                    </div>
                    <button
                      onClick={openApproval}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Review & Approve Draft Reply</span>
                    </button>
                  </div>

                  {/* 12 Steps Timeline */}
                  <div className="grid sm:grid-cols-2 gap-2.5 max-h-80 overflow-y-auto pr-1">
                    {analysis.steps_12.map((st: any) => (
                      <div
                        key={st.step}
                        className={`p-3 rounded-xl border text-xs ${
                          st.status === "critical"
                            ? "bg-rose-50 border-rose-200"
                            : st.status === "warning"
                            ? "bg-amber-50 border-amber-200"
                            : st.status === "pending_approval"
                            ? "bg-blue-50 border-blue-200"
                            : "bg-slate-50 border-slate-200"
                        }`}
                      >
                        <div className="font-bold text-navy-900">
                          Step {st.step}: {st.title}
                        </div>
                        <p className="text-slate-700 mt-1">{st.detail}</p>
                      </div>
                    ))}
                  </div>

                  {/* Conflicts Detected */}
                  <div className="bg-rose-50 border border-rose-200 rounded-xl p-4">
                    <h4 className="font-bold text-rose-900 text-xs uppercase tracking-wider flex items-center gap-1.5 mb-2">
                      <ShieldAlert className="w-4 h-4" />
                      <span>Orchestrator Conflict Detection ({analysis.conflicts_detected.length})</span>
                    </h4>
                    <ul className="list-disc pl-5 space-y-1 text-xs text-rose-900">
                      {analysis.conflicts_detected.map((c: string, i: number) => (
                        <li key={i}>{c}</li>
                      ))}
                    </ul>
                  </div>

                  {/* Quick Links */}
                  <div className="flex flex-wrap gap-2 pt-2">
                    <Link href="/calculator" className="px-3 py-1.5 rounded-lg bg-slate-100 text-xs font-semibold text-navy-900 hover:bg-slate-200">
                      Open Cost Calculator →
                    </Link>
                    <Link href="/risk" className="px-3 py-1.5 rounded-lg bg-slate-100 text-xs font-semibold text-navy-900 hover:bg-slate-200">
                      Buyer Risk Dashboard →
                    </Link>
                    <Link href="/documents" className="px-3 py-1.5 rounded-lg bg-slate-100 text-xs font-semibold text-navy-900 hover:bg-slate-200">
                      12-Stage Readiness Tracker →
                    </Link>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      <ApprovalModal
        approval={approvalToReview}
        onClose={() => setApprovalToReview(null)}
        onDecide={handleDecide}
      />
    </AppShell>
  );
}
