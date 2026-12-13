"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, ShieldAlert, ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function BuyerRiskPage() {
  const { language, t } = useLanguage();
  const [company, setCompany] = useState("Oakhaven Home Store");
  const [email, setEmail] = useState("oakhaven.purchasing@gmail.com");
  const [website, setWebsite] = useState("https://oakhavenhomestore.example/contact");
  const [phone, setPhone] = useState("");
  const [hasWebPhone, setHasWebPhone] = useState(false);
  const [country, setCountry] = useState("Unspecified");
  const [paymentTerms, setPaymentTerms] = useState("50% after receiving goods, 50% after 60 days");
  const [orderQty, setOrderQty] = useState(400);
  const [result, setResult] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);

  const runCheck = async (e?: React.FormEvent) => {
    e?.preventDefault();
    setLoading(true);
    try {
      const res = await api.checkBuyerRisk({
        enquiry_id: 1,
        company_name: company,
        email,
        website: website || null,
        phone: phone || null,
        has_website_phone: hasWebPhone,
        country,
        proposed_payment_terms: paymentTerms,
        order_quantity: Number(orderQty) || 1,
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runCheck();
  }, []);

  const sd = result?.structured_data;

  return (
    <AppShell
      title={t("Buyer Risk Checker & Payment Safety", "खरीदार जोखिम जांच और भुगतान सुरक्षा")}
      subtitle={t(
        "6-category buyer due diligence & trade-offs of international payment methods",
        "6-श्रेणी खरीदार जांच और सुरक्षित अंतर्राष्ट्रीय भुगतान विकल्प"
      )}
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={runCheck} className="lg:col-span-4 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3 text-xs h-fit">
          <h2 className="font-bold text-navy-900 text-sm">Buyer & Payment Details</h2>
          <div>
            <label className="font-semibold text-slate-600">Company Name</label>
            <input value={company} onChange={(e) => setCompany(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Buyer Email</label>
            <input value={email} onChange={(e) => setEmail(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Website URL</label>
            <input value={website} onChange={(e) => setWebsite(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Direct Phone (if verified)</label>
            <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="Missing" className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <label className="flex items-center gap-2 text-slate-700 pt-1">
            <input type="checkbox" checked={hasWebPhone} onChange={(e) => setHasWebPhone(e.target.checked)} />
            <span>Phone number listed on website</span>
          </label>
          <div>
            <label className="font-semibold text-slate-600">Destination Country</label>
            <input value={country} onChange={(e) => setCountry(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Proposed Payment Terms</label>
            <textarea rows={2} value={paymentTerms} onChange={(e) => setPaymentTerms(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Order Quantity (pcs)</label>
            <input type="number" min={1} value={orderQty} onChange={(e) => setOrderQty(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <button type="submit" disabled={loading} className="w-full py-2.5 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700">
            {loading ? "Analyzing..." : "Analyze Buyer & Payment Risk"}
          </button>
        </form>

        <div className="lg:col-span-8 space-y-5">
          {result && sd && (
            <>
              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-xs text-slate-500 font-semibold uppercase">Overall Risk Assessment</p>
                    <h3 className="text-2xl font-bold text-navy-900 mt-0.5">
                      {sd.risk_level} RISK ({sd.risk_score}/100)
                    </h3>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-bold ${sd.risk_level === "HIGH" ? "bg-rose-100 text-rose-800" : sd.risk_level === "MEDIUM" ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"}`}>
                    {sd.risk_level}
                  </span>
                </div>
                <p className="text-sm text-slate-700 mt-3">{language === "hi" ? result.summary_hi : result.summary_en}</p>
                <p className="text-[11px] text-slate-500 mt-2">{sd.scoring_criteria.important_note}</p>

                {/* 6 Risk Categories Heatmap */}
                <div className="grid sm:grid-cols-3 gap-3 mt-4">
                  {Object.entries(sd.category_scores).map(([cat, score]: [string, any]) => (
                    <div key={cat} className="p-3 rounded-xl border border-slate-200 bg-slate-50">
                      <div className="text-xs font-semibold text-slate-600 capitalize">{cat.replace("_", " ")}</div>
                      <div className="flex items-center justify-between mt-1">
                        <span className={`text-lg font-bold ${score >= 70 ? "text-rose-700" : score >= 45 ? "text-amber-700" : "text-emerald-700"}`}>
                          {score}/100
                        </span>
                        <div className="w-20 h-2 rounded-full bg-slate-200 overflow-hidden">
                          <div className={`h-full ${score >= 70 ? "bg-rose-600" : score >= 45 ? "bg-amber-500" : "bg-emerald-600"}`} style={{ width: `${score}%` }} />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Warning Signs vs Verified Facts */}
              <div className="grid sm:grid-cols-2 gap-4">
                <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-2">
                  <h4 className="font-bold text-rose-800 text-xs uppercase tracking-wider flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4" /> Warning Signs ({sd.warning_signs.length})
                  </h4>
                  {sd.warning_signs.map((w: any, i: number) => (
                    <div key={i} className="p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-900">
                      <div className="font-semibold">{w.title}</div>
                      <p className="mt-0.5 opacity-90">{w.detail}</p>
                    </div>
                  ))}
                </div>

                <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-2">
                  <h4 className="font-bold text-emerald-800 text-xs uppercase tracking-wider flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4" /> Safer Payment Alternatives
                  </h4>
                  {sd.safer_payment_alternatives.map((alt: string, i: number) => (
                    <div key={i} className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 shrink-0 mt-0.5 text-emerald-700" />
                      <span>{alt}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* 5 Payment Methods Comparison */}
              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                <h4 className="font-bold text-navy-900 text-sm mb-3">International Payment Methods & Trade-offs</h4>
                <div className="space-y-2.5">
                  {sd.payment_methods_comparison.map((pm: any, idx: number) => (
                    <div key={idx} className="p-3 rounded-xl border border-slate-200 bg-slate-50 text-xs">
                      <div className="flex flex-wrap items-center justify-between gap-2 font-bold text-navy-900">
                        <span>{pm.method}</span>
                        <span className="px-2 py-0.5 rounded bg-white border border-slate-200 text-[11px]">{pm.risk_for_exporter}</span>
                      </div>
                      <p className="text-slate-600 mt-1">{pm.trade_off}</p>
                    </div>
                  ))}
                </div>
                <p className="text-[11px] text-slate-500 mt-3 flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
                  <span>No international payment method is 100% risk-free. Always confirm bank/ECGC safeguards.</span>
                </p>
              </div>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
