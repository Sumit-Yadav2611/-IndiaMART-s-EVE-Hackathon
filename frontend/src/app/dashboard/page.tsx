"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertOctagon,
  ArrowRight,
  CalendarClock,
  CheckCircle2,
  ClipboardCheck,
  FileWarning,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function DashboardPage() {
  const { t } = useLanguage();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getDashboard()
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppShell
      title={t("Export Readiness Dashboard", "निर्यात तैयारी डैशबोर्ड")}
      subtitle={t(
        "Live status grounded in your workshop profile, enquiries, documents, and approvals",
        "आपकी वर्कशॉप, पूछताछ, दस्तावेज़ और स्वीकृतियों पर आधारित वास्तविक स्थिति"
      )}
    >
      {loading && (
        <div className="p-8 bg-white rounded-2xl border border-slate-200 text-sm text-slate-500">
          Loading ExportSaathi workspace...
        </div>
      )}

      {error && (
        <div className="p-5 bg-rose-50 border border-rose-200 rounded-2xl text-sm text-rose-800">
          Could not connect to backend API ({error}). Ensure FastAPI is running on port 8000.
        </div>
      )}

      {data && (
        <div className="space-y-6">
          {/* Welcome Banner */}
          <div className="bg-navy-900 text-white rounded-2xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <p className="text-xs text-blue-200 font-semibold uppercase tracking-wider">
                {data.business?.name || "Workshop"} • {data.business?.location}
              </p>
              <h2 className="text-xl sm:text-2xl font-bold mt-1">
                {t(
                  `Namaste ${data.business?.operator_name || "Pooja"} & Kamala Devi — Ready to review your first export safely.`,
                  `नमस्ते ${data.business?.operator_name || "पूजा"} और कमला देवी — आइए आपके पहले निर्यात की सुरक्षित जांच करें।`
                )}
              </h2>
              <p className="text-xs sm:text-sm text-slate-300 mt-1">
                {data.business?.artisan_count} artisans • Capacity: ~{data.business?.monthly_capacity_units} pcs/month •{" "}
                {data.business?.existing_commitments_summary}
              </p>
            </div>
            <Link
              href="/enquiries"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-sm font-semibold shrink-0"
            >
              <Sparkles className="w-4 h-4" />
              <span>{t("Analyze First Export Enquiry", "पहली निर्यात पूछताछ जांचें")}</span>
            </Link>
          </div>

          {/* KPI Cards */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
                <span>{t("Export Readiness Score", "निर्यात तैयारी स्कोर")}</span>
                <CheckCircle2 className="w-4 h-4 text-brand-600" />
              </div>
              <div className="text-3xl font-bold text-navy-900 mt-2">{data.readiness.score_pct}%</div>
              <p className="text-xs text-slate-500 mt-1">
                {data.readiness.completed_count}/{data.readiness.total_stages} stages confirmed •{" "}
                {data.readiness.blocked_count} blocked
              </p>
              <p className="text-[11px] text-slate-400 mt-2">{data.readiness.criteria_note}</p>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
                <span>{t("Active Enquiries", "सक्रिय पूछताछ")}</span>
                <ClipboardCheck className="w-4 h-4 text-brand-600" />
              </div>
              <div className="text-3xl font-bold text-navy-900 mt-2">{data.active_enquiries_count}</div>
              <p className="text-xs text-slate-500 mt-1">
                {data.enquiries_summary[0]?.buyer_name || "None"} ({data.enquiries_summary[0]?.total_pieces || 0} pcs)
              </p>
              <Link href="/enquiries" className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 mt-2">
                <span>View enquiries</span>
                <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
                <span>{t("Pending Human Approvals", "मानव स्वीकृति बाकी")}</span>
                <ShieldAlert className="w-4 h-4 text-amber-600" />
              </div>
              <div className="text-3xl font-bold text-navy-900 mt-2">{data.pending_approvals_count}</div>
              <p className="text-xs text-slate-500 mt-1">
                {t("AI never sends emails or quotes automatically", "AI बिना मंजूरी कोई ईमेल नहीं भेजता")}
              </p>
              <Link href="/communications" className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 mt-2">
                <span>Review approval queue</span>
                <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs text-slate-500 font-semibold">
                <span>{t("Documentation & Production", "दस्तावेज़ और उत्पादन")}</span>
                <CalendarClock className="w-4 h-4 text-emerald-600" />
              </div>
              <div className="text-lg font-bold text-navy-900 mt-2">
                {data.documentation_progress.completed}/{data.documentation_progress.total} Docs Done
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {data.documentation_progress.blocked} blocked (IEC) • Production: {data.production_readiness.status}
              </p>
              <Link href="/documents" className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 mt-2">
                <span>Open checklist</span>
                <ArrowRight className="w-3 h-3" />
              </Link>
            </div>
          </div>

          {/* High-Risk Alerts & Recent Activity */}
          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-bold text-navy-900 flex items-center gap-2">
                  <AlertOctagon className="w-5 h-5 text-rose-600" />
                  <span>{t("High-Risk Alerts Requiring Attention", "तुरंत ध्यान देने योग्य उच्च जोखिम")}</span>
                </h3>
                <span className="text-xs text-slate-500">{data.high_risk_alerts.length} alert(s)</span>
              </div>
              <div className="space-y-3">
                {data.high_risk_alerts.map((alert: any, i: number) => (
                  <div
                    key={i}
                    className={`p-3.5 rounded-xl border ${
                      alert.severity === "CRITICAL"
                        ? "bg-rose-50 border-rose-200 text-rose-900"
                        : "bg-amber-50 border-amber-200 text-amber-900"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-sm">{alert.title}</span>
                      <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-white/80">
                        {alert.severity}
                      </span>
                    </div>
                    <p className="text-xs mt-1 opacity-90">{alert.detail}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-bold text-navy-900 flex items-center gap-2 mb-4">
                <FileWarning className="w-5 h-5 text-brand-600" />
                <span>{t("Recent Audit Activity", "हाल की गतिविधि")}</span>
              </h3>
              <div className="space-y-2.5 max-h-80 overflow-y-auto pr-1">
                {data.recent_activity.map((log: any) => (
                  <div key={log.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs">
                    <div className="flex items-center justify-between font-semibold text-slate-800">
                      <span>{log.action}</span>
                      <span className="text-slate-400 font-normal">{log.actor}</span>
                    </div>
                    <p className="text-slate-600 mt-1">{log.details}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
