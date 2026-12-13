"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Download, FileCheck2, ShieldAlert } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { API_BASE, api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

const STATUS_COLORS: Record<string, string> = {
  Completed: "bg-emerald-50 text-emerald-800 border-emerald-200",
  "In Progress": "bg-blue-50 text-blue-800 border-blue-200",
  "Needs Verification": "bg-amber-50 text-amber-800 border-amber-200",
  Blocked: "bg-rose-50 text-rose-800 border-rose-200",
  "Not Started": "bg-slate-100 text-slate-700 border-slate-200",
};

export default function DocumentsPage() {
  const { language, t } = useLanguage();
  const [docsData, setDocsData] = useState<any | null>(null);
  const [readinessData, setReadinessData] = useState<any | null>(null);
  const [destInput, setDestInput] = useState("Unspecified");
  const [msg, setMsg] = useState("");

  const loadAll = async (country?: string) => {
    const [d, r] = await Promise.all([api.getDocuments(1, country), api.getReadiness(1)]);
    setDocsData(d);
    setReadinessData(r);
  };

  useEffect(() => {
    loadAll().catch(() => {});
  }, []);

  const updateDoc = async (docId: number, status: string) => {
    setMsg("");
    let evidence = "";
    let confirmed = false;
    if (status === "Completed") {
      evidence = window.prompt("Enter document/reference proof (e.g., IEC # or receipt) before marking Completed:") || "";
      if (!evidence.trim()) {
        setMsg("Cancelled: Cannot mark Completed without evidence or confirmation.");
        return;
      }
      confirmed = true;
    }
    try {
      await api.updateDocument(docId, { status, evidence_note: evidence, confirmed_by_user: confirmed });
      await loadAll(destInput);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const updateStage = async (stageId: number, status: string) => {
    setMsg("");
    let evidence = "";
    let confirmed = false;
    if (status === "Completed") {
      evidence = window.prompt("Confirm verified evidence for this stage:") || "";
      if (!evidence.trim()) {
        setMsg("Cancelled: Evidence is mandatory before marking any readiness stage Completed.");
        return;
      }
      confirmed = true;
    }
    try {
      await api.updateReadinessStage(stageId, { status, evidence_note: evidence, evidence_confirmed: confirmed });
      await loadAll(destInput);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  return (
    <AppShell
      title={t("Documentation Center & 12-Stage Export Readiness", "दस्तावेज़ केंद्र और 12-चरणीय निर्यात तैयारी")}
      subtitle={t(
        "Official DGFT/ICEGATE/CBIC/EPCH checklist + IEC ₹15,000 scam protection + evidence-gated tracker",
        "आधिकारिक DGFT/ICEGATE/EPCH सूची, ₹15,000 IEC धोखाधड़ी चेतावनी और प्रमाण-आधारित ट्रैकर"
      )}
    >
      <div className="space-y-6">
        {msg && <div className="p-3 bg-amber-50 border border-amber-200 text-amber-900 rounded-xl text-xs font-medium">{msg}</div>}

        {/* IEC Scam & Timber Alert Banner */}
        {docsData?.agent_guidance?.risk_flags?.length > 0 && (
          <div className="grid md:grid-cols-2 gap-4">
            {docsData.agent_guidance.risk_flags.map((rf: any, i: number) => (
              <div key={i} className={`p-4 rounded-2xl border text-xs ${rf.severity === "CRITICAL" ? "bg-rose-50 border-rose-200 text-rose-900" : "bg-amber-50 border-amber-200 text-amber-900"}`}>
                <div className="font-bold flex items-center gap-1.5 text-sm">
                  <ShieldAlert className="w-4 h-4 shrink-0" />
                  <span>{rf.title}</span>
                </div>
                <p className="mt-1 leading-relaxed">{rf.detail}</p>
              </div>
            ))}
          </div>
        )}

        {/* Destination Country Check */}
        <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="font-bold text-navy-900">Destination Country Check:</span>
            <input
              value={destInput}
              onChange={(e) => setDestInput(e.target.value)}
              placeholder="e.g., United Kingdom, USA, Germany"
              className="border border-slate-300 rounded-lg px-3 py-1.5"
            />
            <button
              onClick={() => loadAll(destInput)}
              className="px-3 py-1.5 rounded-lg bg-brand-600 text-white font-semibold"
            >
              Re-Evaluate Rules
            </button>
          </div>
          <a
            href={`${API_BASE}/api/documents/1/pdf`}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-navy-900 text-white text-xs font-semibold"
          >
            <Download className="w-3.5 h-3.5" /> Download Checklist PDF
          </a>
        </div>

        {/* 12-Stage Export Readiness Tracker */}
        {readinessData && (
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="font-bold text-navy-900 flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-brand-600" />
                  <span>12-Stage Export Readiness Journey ({readinessData.summary.score_pct}%)</span>
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">{readinessData.summary.criteria_note}</p>
              </div>
            </div>

            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {readinessData.stages.map((st: any) => (
                <div key={st.id} className="p-3.5 rounded-xl border border-slate-200 bg-slate-50 flex flex-col justify-between space-y-2">
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-navy-900">
                        {st.stage_number}. {st.title}
                      </span>
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${STATUS_COLORS[st.status] || ""}`}>
                        {st.status}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-700 mt-1.5">{st.required_action}</p>
                    <p className="text-[11px] text-slate-500 mt-1">Owner: {st.responsible_person} • {st.deadline}</p>
                  </div>
                  <select
                    value={st.status}
                    onChange={(e) => updateStage(st.id, e.target.value)}
                    className="w-full text-[11px] border border-slate-300 rounded-lg px-2 py-1 bg-white"
                  >
                    {["Not Started", "In Progress", "Needs Verification", "Blocked", "Completed"].map((opt) => (
                      <option key={opt} value={opt}>{opt}</option>
                    ))}
                  </select>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Personalized Document Checklist */}
        {docsData && (
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="font-bold text-navy-900 flex items-center gap-2">
              <FileCheck2 className="w-5 h-5 text-brand-600" />
              <span>Personalized Export Document Checklist</span>
            </h2>
            <p className="text-xs text-slate-600">
              {language === "hi" ? docsData.agent_guidance.summary_hi : docsData.agent_guidance.summary_en}
            </p>
            <div className="space-y-2.5">
              {docsData.documents.map((d: any) => (
                <div key={d.id} className="p-3.5 rounded-xl border border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs">
                  <div className="space-y-1 max-w-3xl">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-bold text-navy-900 text-sm">{d.name}</span>
                      <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 text-[11px]">{d.requirement_level}</span>
                    </div>
                    <p className="text-slate-600">{d.purpose}</p>
                    <p className="text-slate-500">
                      <b>Issuing Authority:</b> {d.issuing_authority} • <b>When:</b> {d.when_needed}
                    </p>
                    <p className="text-brand-700"><b>Verify:</b> {d.verification_source}</p>
                  </div>
                  <div className="shrink-0 flex items-center gap-2">
                    <select
                      value={d.status}
                      onChange={(e) => updateDoc(d.id, e.target.value)}
                      className={`text-xs font-semibold border rounded-lg px-2.5 py-1.5 ${STATUS_COLORS[d.status] || "bg-white"}`}
                    >
                      {["Not Started", "In Progress", "Needs Verification", "Blocked", "Completed"].map((opt) => (
                        <option key={opt} value={opt}>{opt}</option>
                      ))}
                    </select>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
