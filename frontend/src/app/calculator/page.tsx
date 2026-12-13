"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, Calculator, Download, RefreshCw } from "lucide-react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

const PRESETS = [
  { label: "Brass-Inlay Small Box (200 pcs)", name: "Small Wooden Box (Brass-Inlay Photo 3)", qty: 200, base: 450, custom: 120 },
  { label: "Wooden Tray (150 pcs)", name: "Wooden Tray", qty: 150, base: 750, custom: 0 },
  { label: "Carved Wall Panel (50 pcs)", name: "Carved Wall Panel", qty: 50, base: 2800, custom: 0 },
];

export default function CalculatorPage() {
  const { language, t } = useLanguage();
  const [productName, setProductName] = useState("Small Wooden Box (Brass-Inlay Photo 3)");
  const [quantity, setQuantity] = useState(200);
  const [incoterm, setIncoterm] = useState("FOB");
  const [namedPlace, setNamedPlace] = useState("Nhava Sheva (JNPT) Port, India");
  const [baseCost, setBaseCost] = useState(450);
  const [customCost, setCustomCost] = useState(120);
  const [labourCost, setLabourCost] = useState(0);
  const [packaging, setPackaging] = useState<string>("");
  const [inland, setInland] = useState<string>("");
  const [docsCost, setDocsCost] = useState<string>("");
  const [portCost, setPortCost] = useState<string>("");
  const [freight, setFreight] = useState<string>("");
  const [insurance, setInsurance] = useState<string>("");
  const [banking, setBanking] = useState<string>("");
  const [contingencyPct, setContingencyPct] = useState(5);
  const [marginPct, setMarginPct] = useState(20);
  const [fxRate, setFxRate] = useState(84);
  const [fxSource, setFxSource] = useState("Manual user entry");
  const [result, setResult] = useState<any | null>(null);
  const [error, setError] = useState<string>("");

  const buildPayload = (save = false) => ({
    enquiry_id: 1,
    product_name: productName,
    quantity: Number(quantity) || 1,
    incoterm,
    named_place: namedPlace,
    domestic_base_cost_inr: Number(baseCost) || 0,
    customization_cost_inr: Number(customCost) || 0,
    labour_cost_inr: Number(labourCost) || 0,
    packaging_cost_inr: packaging === "" ? null : Number(packaging),
    inland_transport_inr: inland === "" ? null : Number(inland),
    documentation_inr: docsCost === "" ? null : Number(docsCost),
    port_handling_inr: portCost === "" ? null : Number(portCost),
    international_freight_inr: freight === "" ? null : Number(freight),
    insurance_inr: insurance === "" ? null : Number(insurance),
    banking_charges_inr: banking === "" ? null : Number(banking),
    contingency_pct: Number(contingencyPct) || 0,
    desired_margin_pct: Number(marginPct) || 0,
    inr_per_usd: Number(fxRate) || 84,
    exchange_rate_source: fxSource,
    save_to_enquiry: save,
  });

  const runCalc = async (save = false) => {
    setError("");
    try {
      const res = await api.calculateCosting(buildPayload(save));
      setResult(res);
    } catch (e: any) {
      setError(e.message);
    }
  };

  useEffect(() => {
    runCalc(false);
  }, [productName, quantity, incoterm, namedPlace, baseCost, customCost, labourCost, packaging, inland, docsCost, portCost, freight, insurance, banking, contingencyPct, marginPct, fxRate]);

  const fetchLiveFx = async () => {
    const res = await api.getExchangeRate();
    if (res.available && res.rate) {
      setFxRate(res.rate);
      setFxSource(res.source);
    } else {
      setFxSource(res.source || "Live FX unavailable; manual entry");
    }
  };

  const handleDownloadPdf = async (proforma: boolean) => {
    const blob = await api.downloadCostingPdf(buildPayload(false), proforma);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = proforma ? "exportsaathi-proforma-draft.pdf" : "exportsaathi-quotation-draft.pdf";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadCsv = () => {
    if (!result) return;
    const rows = [
      ["Component", "INR"],
      ...Object.entries(result.breakdown).map(([k, v]) => [k, String(v)]),
      ["Total Applicable Cost", String(result.totals.total_applicable_cost_inr)],
      ["Selling Price INR", String(result.totals.selling_price_inr)],
      ["Selling Price USD", String(result.totals.selling_price_usd)],
    ];
    const csv = rows.map((r) => r.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "exportsaathi-costing-breakdown.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  const chartData = result
    ? [
        { name: "Base Mfg", value: result.breakdown.base_manufacturing_inr },
        { name: "Customization", value: result.breakdown.customization_inr },
        { name: "Packing", value: result.breakdown.packaging_inr },
        { name: "Inland+Port", value: result.breakdown.inland_transport_inr + result.breakdown.port_handling_inr + result.breakdown.documentation_inr },
        { name: "Freight+Ins", value: result.breakdown.international_freight_inr + result.breakdown.insurance_inr },
        { name: "Profit", value: result.totals.profit_inr },
      ]
    : [];

  return (
    <AppShell
      title={t("Interactive Export Cost Calculator", "इंटरैक्टिव निर्यात लागत कैलकुलेटर")}
      subtitle={t(
        "Incoterm-aware pricing with transparent formulas — missing quotes are never fabricated",
        "पारदर्शी फ़ॉर्मूले के साथ निर्यात मूल्य गणना — कोई भी अज्ञात खर्च मनगढ़ंत नहीं"
      )}
    >
      <div className="space-y-6">
        {/* Product Presets */}
        <div className="flex flex-wrap gap-2">
          {PRESETS.map((p) => (
            <button
              key={p.label}
              onClick={() => {
                setProductName(p.name);
                setQuantity(p.qty);
                setBaseCost(p.base);
                setCustomCost(p.custom);
              }}
              className="px-3.5 py-2 rounded-xl bg-white border border-slate-200 text-xs font-semibold text-navy-900 hover:border-brand-600"
            >
              Load: {p.label}
            </button>
          ))}
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          {/* Editable Inputs */}
          <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
            <h2 className="font-bold text-navy-900 flex items-center gap-2 text-sm">
              <Calculator className="w-4 h-4 text-brand-600" />
              <span>Costing & Incoterm Inputs</span>
            </h2>

            <div className="grid sm:grid-cols-2 gap-3 text-xs">
              <div className="sm:col-span-2">
                <label className="font-semibold text-slate-600">Product Name</label>
                <input value={productName} onChange={(e) => setProductName(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Quantity (pcs)</label>
                <input type="number" min={1} value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Incoterm (2020)</label>
                <select value={incoterm} onChange={(e) => setIncoterm(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 bg-white">
                  {["EXW", "FCA", "FOB", "CFR", "CIF", "DAP", "DDP"].map((t) => (
                    <option key={t} value={t}>{t}</option>
                  ))}
                </select>
              </div>

              <div className="sm:col-span-2">
                <label className="font-semibold text-slate-600">Named Place / Port</label>
                <input value={namedPlace} onChange={(e) => setNamedPlace(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Domestic Base Cost / pc (₹)</label>
                <input type="number" min={0} value={baseCost} onChange={(e) => setBaseCost(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Customization / pc (₹)</label>
                <input type="number" min={0} value={customCost} onChange={(e) => setCustomCost(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Extra Labour / pc (₹)</label>
                <input type="number" min={0} value={labourCost} onChange={(e) => setLabourCost(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Export Packaging Total (₹)</label>
                <input type="number" min={0} placeholder="Pending quote" value={packaging} onChange={(e) => setPackaging(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Inland Transport Total (₹)</label>
                <input type="number" min={0} placeholder="Pending quote" value={inland} onChange={(e) => setInland(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Documentation & CHA (₹)</label>
                <input type="number" min={0} placeholder="Pending quote" value={docsCost} onChange={(e) => setDocsCost(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Port Handling / THC (₹)</label>
                <input type="number" min={0} placeholder="Pending quote" value={portCost} onChange={(e) => setPortCost(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Intl. Freight Total (₹)</label>
                <input type="number" min={0} placeholder="Pending forwarder" value={freight} onChange={(e) => setFreight(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Marine Insurance (₹)</label>
                <input type="number" min={0} placeholder="Pending quote" value={insurance} onChange={(e) => setInsurance(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Banking Charges (₹)</label>
                <input type="number" min={0} placeholder="Pending bank" value={banking} onChange={(e) => setBanking(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div>
                <label className="font-semibold text-slate-600">Contingency (%)</label>
                <input type="number" min={0} max={50} value={contingencyPct} onChange={(e) => setContingencyPct(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-600">Desired Profit Margin (%)</label>
                <input type="number" min={0} max={90} value={marginPct} onChange={(e) => setMarginPct(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
              </div>

              <div className="sm:col-span-2">
                <label className="font-semibold text-slate-600 flex items-center justify-between">
                  <span>INR per USD Exchange Rate</span>
                  <button type="button" onClick={fetchLiveFx} className="inline-flex items-center gap-1 text-brand-600 hover:underline">
                    <RefreshCw className="w-3 h-3" /> Fetch Reference Rate
                  </button>
                </label>
                <input type="number" step="0.01" min={1} value={fxRate} onChange={(e) => { setFxRate(Number(e.target.value)); setFxSource("Manual user entry"); }} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
                <p className="text-[11px] text-slate-400 mt-1">{fxSource}</p>
              </div>
            </div>
          </div>

          {/* Results & Breakdown */}
          <div className="lg:col-span-7 space-y-5">
            {error && <div className="p-3 bg-rose-50 text-rose-800 rounded-xl text-xs">{error}</div>}

            {result && (
              <>
                <div className="grid sm:grid-cols-3 gap-4">
                  <div className="bg-navy-900 text-white rounded-2xl p-4">
                    <div className="text-xs text-blue-200">Total Selling ({result.incoterm})</div>
                    <div className="text-2xl font-bold mt-1">${result.totals.selling_price_usd.toLocaleString()}</div>
                    <div className="text-xs text-slate-300 mt-0.5">₹{result.totals.selling_price_inr.toLocaleString()}</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-2xl p-4">
                    <div className="text-xs text-slate-500">Per-Unit Selling Price</div>
                    <div className="text-2xl font-bold text-navy-900 mt-1">${result.totals.per_unit_selling_usd}</div>
                    <div className="text-xs text-slate-500 mt-0.5">₹{result.totals.per_unit_selling_inr} / pc</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-2xl p-4">
                    <div className="text-xs text-slate-500">Profit & Margin</div>
                    <div className="text-2xl font-bold text-emerald-700 mt-1">₹{result.totals.profit_inr.toLocaleString()}</div>
                    <div className="text-xs text-slate-500 mt-0.5">
                      Margin {result.totals.profit_margin_pct}% (Markup {result.totals.equivalent_markup_pct}%)
                    </div>
                  </div>
                </div>

                {result.has_pending_inputs && (
                  <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 text-xs text-amber-900 space-y-1.5">
                    <div className="font-bold flex items-center gap-1.5">
                      <AlertTriangle className="w-4 h-4 text-amber-600" />
                      <span>Pending Cost Inputs (Counted as ₹0 — Not Fabricated!)</span>
                    </div>
                    <ul className="list-disc pl-5 space-y-0.5">
                      {result.pending_inputs.map((p: any, i: number) => (
                        <li key={i}><b>{p.label}:</b> {p.description}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                    <h3 className="font-bold text-navy-900 text-sm">EXW / FOB / CIF Comparison & Cost Chart</h3>
                    <div className="flex flex-wrap gap-2">
                      <button onClick={() => handleDownloadPdf(false)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold">
                        <Download className="w-3.5 h-3.5" /> Quotation PDF
                      </button>
                      <button onClick={() => handleDownloadPdf(true)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-brand-600 text-white text-xs font-semibold">
                        <Download className="w-3.5 h-3.5" /> Proforma PDF
                      </button>
                      <button onClick={handleDownloadCsv} className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-300 text-xs font-semibold">
                        <Download className="w-3.5 h-3.5" /> CSV
                      </button>
                    </div>
                  </div>

                  <div className="grid sm:grid-cols-3 gap-3 text-xs mb-4">
                    <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                      <div className="text-slate-500">EXW Cost Base</div>
                      <div className="font-bold text-navy-900 text-sm">₹{result.incoterm_estimates.exw_inr.toLocaleString()}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                      <div className="text-slate-500">FOB Cost Base</div>
                      <div className="font-bold text-navy-900 text-sm">₹{result.incoterm_estimates.fob_inr.toLocaleString()}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                      <div className="text-slate-500">CIF Cost Base</div>
                      <div className="font-bold text-navy-900 text-sm">₹{result.incoterm_estimates.cif_inr.toLocaleString()}</div>
                    </div>
                  </div>

                  <div className="h-52 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={chartData}>
                        <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                        <YAxis tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="value" fill="#1D4ED8" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Visible Formulas & Margin vs Markup */}
                <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-3">
                  <h3 className="font-bold text-navy-900 text-sm">Transparent Formulas</h3>
                  <div className="space-y-2 text-xs">
                    {result.formulas.map((f: any) => (
                      <div key={f.name} className="p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                        <div className="font-semibold text-navy-900">{f.name}: <span className="font-normal text-slate-600">{f.formula}</span></div>
                        <div className="text-brand-700 font-mono mt-0.5">{f.calculation}</div>
                      </div>
                    ))}
                  </div>
                  <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-xs text-blue-900">
                    <b>Margin vs Markup:</b> {language === "hi" ? result.margin_vs_markup_explanation.hi : result.margin_vs_markup_explanation.en}
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
