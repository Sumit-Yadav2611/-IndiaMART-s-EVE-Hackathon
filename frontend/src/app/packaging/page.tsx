"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, PackageCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function PackagingPage() {
  const { language, t } = useLanguage();
  const [currentMethod, setCurrentMethod] = useState("Newspaper and jute sacks");
  const [shippingMode, setShippingMode] = useState("Unspecified (Sea or Air)");
  const [result, setResult] = useState<any | null>(null);

  const assess = async (e?: React.FormEvent) => {
    e?.preventDefault();
    const res = await api.assessPackaging({
      enquiry_id: 1,
      current_method: currentMethod,
      shipping_mode: shippingMode,
    });
    setResult(res);
  };

  useEffect(() => {
    assess();
  }, []);

  const sd = result?.structured_data;

  return (
    <AppShell
      title={t("Export Packing Assistant", "एक्सपोर्ट पैकेजिंग सहायक")}
      subtitle={t(
        "Protect brass-inlay boxes, trays & carved panels from moisture, crushing, and ISPM-15 holds",
        "शीशम की लकड़ी और ब्रास-इनले उत्पादों को नमी और टूट-फूट से बचाने की पैकेजिंग गाइड"
      )}
    >
      <div className="space-y-6">
        <form onSubmit={assess} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-end gap-4 text-xs">
          <div className="flex-1 min-w-[220px]">
            <label className="font-semibold text-slate-600">Current Packaging Method</label>
            <input value={currentMethod} onChange={(e) => setCurrentMethod(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div className="w-60">
            <label className="font-semibold text-slate-600">Shipping Mode</label>
            <select value={shippingMode} onChange={(e) => setShippingMode(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 bg-white">
              <option>Unspecified (Sea or Air)</option>
              <option>Sea Freight (LCL / FCL)</option>
              <option>Air Cargo</option>
            </select>
          </div>
          <button type="submit" className="px-4 py-2 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700">
            Assess Packaging
          </button>
        </form>

        {result && sd && (
          <>
            <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 text-sm text-amber-950">
              <p className="font-bold flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-600" />
                <span>{language === "hi" ? result.summary_hi : result.summary_en}</span>
              </p>
            </div>

            <div className="grid lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
                <h3 className="font-bold text-rose-800 text-sm">Risks of Newspaper & Jute Sacks</h3>
                {sd.identified_risks.map((r: any, i: number) => (
                  <div key={i} className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-900">
                    <div className="font-bold">{r.risk}</div>
                    <p className="mt-1">{r.detail}</p>
                  </div>
                ))}
              </div>

              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
                <h3 className="font-bold text-navy-900 text-sm flex items-center gap-2">
                  <PackageCheck className="w-4 h-4 text-emerald-600" /> Recommended 5-Layer Export Packing
                </h3>
                {sd.recommended_layers.map((l: any, i: number) => (
                  <div key={i} className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs">
                    <div className="font-bold text-navy-900">{l.layer} — {l.material}</div>
                    <p className="text-slate-600 mt-0.5">{l.purpose}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm text-xs space-y-2">
              <h4 className="font-bold text-navy-900 text-sm">Carton, Pallet & ISPM-15 Questions for Your Logistics Provider</h4>
              <p className="text-slate-700">{sd.carton_pallet_plan}</p>
              <ul className="list-disc pl-5 text-slate-700 space-y-1">
                {sd.compliance_questions.map((q: string, i: number) => <li key={i}>{q}</li>)}
              </ul>
              <p className="text-slate-500 pt-2 border-t border-slate-100">{sd.disclaimer}</p>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
}
