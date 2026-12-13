"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, BookOpen, ExternalLink } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function LearningCenterPage() {
  const { language, t } = useLanguage();
  const [terms, setTerms] = useState<any[]>([]);

  useEffect(() => {
    api
      .getTradeTerms()
      .then((res) => setTerms(res.structured_data?.terms || []))
      .catch(() => {});
  }, []);

  return (
    <AppShell
      title={t("First-Time Exporter Learning Center", "प्रथम-बार निर्यातक ज्ञान केंद्र")}
      subtitle={t(
        "Incoterms 2020 explained simply, IEC scam protection, and official Government of India portals",
        "Incoterms 2020, IEC धोखाधड़ी से बचाव और भारत सरकार के आधिकारिक पोर्टल"
      )}
    >
      <div className="space-y-6">
        <div className="bg-rose-50 border border-rose-200 rounded-2xl p-5 text-xs text-rose-900 space-y-1.5">
          <div className="font-bold text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-700" />
            <span>Critical Warning: Beware of Paid '24-Hour IEC & Export License' Websites (₹15,000)</span>
          </div>
          <p>
            Official DGFT Importer Exporter Code (IEC) registration is done online directly at <b>https://www.dgft.gov.in</b> with an official government fee of <b>₹500</b>. There is no private ₹15,000 '24-hour export license' package.
          </p>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h2 className="font-bold text-navy-900 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-brand-600" />
            <span>Incoterms 2020 Reference Guide</span>
          </h2>
          <div className="grid md:grid-cols-2 gap-4">
            {terms.map((tm) => (
              <div key={tm.code} className="p-4 rounded-xl border border-slate-200 bg-slate-50 text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-base font-bold text-navy-900">{tm.code} — {tm.full_name}</span>
                  <span className="px-2 py-0.5 rounded bg-blue-100 text-brand-700 font-semibold text-[11px]">{tm.transport_mode}</span>
                </div>
                <p className="text-slate-700">{language === "hi" ? tm.simple_meaning_hi : tm.simple_meaning_en}</p>
                <p className="text-slate-600"><b>Named Place:</b> {tm.named_place_example}</p>
                <p className="text-slate-600"><b>Risk Transfer:</b> {tm.risk_transfer}</p>
                <p className="text-slate-600"><b>When Appropriate:</b> {tm.when_appropriate}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-bold text-navy-900 text-sm mb-3">Authoritative Government & Trade Portals</h3>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
            {[
              { name: "DGFT (Directorate General of Foreign Trade)", url: "https://www.dgft.gov.in", note: "Official IEC, FTP & e-CoO" },
              { name: "ICEGATE (Indian Customs Electronic Gateway)", url: "https://www.icegate.gov.in", note: "Shipping Bill & AD Code" },
              { name: "CBIC (Central Board of Indirect Taxes & Customs)", url: "https://www.cbic.gov.in", note: "Customs circulars & tariffs" },
              { name: "EPCH (Export Promotion Council for Handicrafts)", url: "https://www.epch.in", note: "Handicrafts & timber guidance" },
              { name: "GST Portal (LUT Filing)", url: "https://www.gst.gov.in", note: "Zero-rated export LUT" },
              { name: "Indian Trade Portal", url: "https://www.indiantradeportal.in", note: "HS codes & destination tariffs" },
            ].map((p) => (
              <a
                key={p.url}
                href={p.url}
                target="_blank"
                rel="noreferrer"
                className="p-3 rounded-xl border border-slate-200 hover:border-brand-600 flex items-center justify-between gap-2"
              >
                <div>
                  <div className="font-bold text-navy-900">{p.name}</div>
                  <div className="text-slate-500">{p.note}</div>
                </div>
                <ExternalLink className="w-4 h-4 text-brand-600 shrink-0" />
              </a>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
