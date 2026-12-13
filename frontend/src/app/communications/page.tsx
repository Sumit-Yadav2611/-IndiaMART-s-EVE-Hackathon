"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Clock, MailCheck, ShieldCheck, XCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ApprovalModal } from "@/components/ApprovalModal";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

const EMAIL_TYPES = [
  { value: "initial_response", label: "Initial Buyer Clarification Reply" },
  { value: "price_quotation", label: "Price & Brass-Inlay Clarification" },
  { value: "payment_negotiation", label: "Safe Payment Negotiation (Reject 60-Day Credit)" },
  { value: "delivery_negotiation", label: "Delivery & Split-Shipment Proposal" },
  { value: "document_request", label: "Buyer Verification & Country Request" },
  { value: "follow_up", label: "Polite Follow-Up" },
];

export default function CommunicationsPage() {
  const { t } = useLanguage();
  const [emailType, setEmailType] = useState("initial_response");
  const [customNotes, setCustomNotes] = useState("");
  const [approvals, setApprovals] = useState<any[]>([]);
  const [traces, setTraces] = useState<any[]>([]);
  const [activeApproval, setActiveApproval] = useState<any | null>(null);
  const [generating, setGenerating] = useState(false);

  const load = async () => {
    const [a, tr] = await Promise.all([api.getApprovals(), api.getAgentExecutions()]);
    setApprovals(a);
    setTraces(tr);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    try {
      const res = await api.draftEmail({
        enquiry_id: 1,
        email_type: emailType,
        custom_notes: customNotes,
      });
      await load();
      setActiveApproval(res.approval_request);
    } finally {
      setGenerating(false);
    }
  };

  const handleDecide = async (id: number, decision: "APPROVED" | "REJECTED", note: string) => {
    await api.decideApproval(id, decision, note);
    await load();
  };

  return (
    <AppShell
      title={t("Email Generator & Human-in-the-Loop Approvals", "ईमेल जनरेटर और मानव स्वीकृति केंद्र")}
      subtitle={t(
        "AI prepares English business emails with Hindi summaries — nothing is ever sent automatically",
        "AI अंग्रेज़ी ईमेल और हिंदी सारांश तैयार करता है — आपकी मंजूरी के बिना कोई ईमेल नहीं भेजा जाता"
      )}
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={handleGenerate} className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4 h-fit">
          <h2 className="font-bold text-navy-900 text-sm flex items-center gap-2">
            <MailCheck className="w-4 h-4 text-brand-600" />
            <span>Generate Buyer Email Draft</span>
          </h2>
          <div className="space-y-3 text-xs">
            <div>
              <label className="font-semibold text-slate-600">Communication Type</label>
              <select value={emailType} onChange={(e) => setEmailType(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 bg-white">
                {EMAIL_TYPES.map((et) => (
                  <option key={et.value} value={et.value}>{et.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="font-semibold text-slate-600">Optional Custom Note</label>
              <textarea rows={3} value={customNotes} onChange={(e) => setCustomNotes(e.target.value)} placeholder="e.g., Mention sample dispatch option via courier" className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
            </div>
            <button type="submit" disabled={generating} className="w-full py-2.5 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700">
              {generating ? "Drafting..." : "Draft Email & Queue for Approval"}
            </button>
          </div>
          <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-[11px] text-blue-900">
            Safety Guarantee: ExportSaathi AI blocks autonomous sending, quoting, or delivery commitments. Explicit user click is mandatory.
          </div>
        </form>

        <div className="lg:col-span-7 space-y-5">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h3 className="font-bold text-navy-900 text-sm flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              <span>Human Approval Queue ({approvals.length})</span>
            </h3>
            {approvals.length === 0 ? (
              <p className="text-xs text-slate-500">No approval requests queued yet. Generate a draft or run Enquiry Analysis.</p>
            ) : (
              <div className="space-y-2.5">
                {approvals.map((ap) => (
                  <div key={ap.id} className="p-3.5 rounded-xl border border-slate-200 bg-slate-50 flex flex-wrap items-center justify-between gap-3 text-xs">
                    <div>
                      <div className="font-bold text-navy-900">{ap.title}</div>
                      <p className="text-slate-600 mt-0.5">{ap.action_description}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-bold ${
                        ap.status === "APPROVED" ? "bg-emerald-100 text-emerald-800" : ap.status === "REJECTED" ? "bg-rose-100 text-rose-800" : "bg-amber-100 text-amber-800"
                      }`}>
                        {ap.status === "APPROVED" ? <CheckCircle2 className="w-3 h-3" /> : ap.status === "REJECTED" ? <XCircle className="w-3 h-3" /> : <Clock className="w-3 h-3" />}
                        {ap.status}
                      </span>
                      <button onClick={() => setActiveApproval(ap)} className="px-3 py-1.5 rounded-lg bg-navy-900 text-white font-semibold">
                        Inspect
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h3 className="font-bold text-navy-900 text-sm">AI Agent Execution Trace</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
              {traces.slice(0, 15).map((tr) => (
                <div key={tr.id} className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 text-xs">
                  <div className="flex justify-between font-semibold text-navy-900">
                    <span>{tr.agent_name}</span>
                    <span className="text-slate-400">{tr.provider_mode.toUpperCase()} • {tr.duration_ms}ms</span>
                  </div>
                  <p className="text-slate-600 mt-0.5">{tr.output_summary}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <ApprovalModal approval={activeApproval} onClose={() => setActiveApproval(null)} onDecide={handleDecide} />
    </AppShell>
  );
}
