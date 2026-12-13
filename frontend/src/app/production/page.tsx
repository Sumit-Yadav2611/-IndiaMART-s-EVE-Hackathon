"use client";

import React, { useEffect, useState } from "react";
import { AlertOctagon, CalendarClock, CheckCircle2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

export default function ProductionPage() {
  const { language, t } = useLanguage();
  const [orderUnits, setOrderUnits] = useState(400);
  const [monthlyCapacity, setMonthlyCapacity] = useState(300);
  const [committedOct, setCommittedOct] = useState(200);
  const [bufferDays, setBufferDays] = useState(7);
  const [availableDays, setAvailableDays] = useState(45);
  const [note, setNote] = useState("October already has domestic Diwali orders booked");
  const [result, setResult] = useState<any | null>(null);

  const check = async (e?: React.FormEvent) => {
    e?.preventDefault();
    const res = await api.checkProduction({
      enquiry_id: 1,
      total_order_units: Number(orderUnits),
      monthly_capacity_units: Number(monthlyCapacity),
      committed_units_current_month: Number(committedOct),
      packing_dispatch_buffer_days: Number(bufferDays),
      available_days_until_deadline: Number(availableDays),
      existing_commitments_note: note,
    });
    setResult(res);
  };

  useEffect(() => {
    check();
  }, []);

  const sd = result?.structured_data;

  return (
    <AppShell
      title={t("Production Feasibility & Capacity Planner", "उत्पादन क्षमता और डिलीवरी योजना")}
      subtitle={t(
        "Compare order volume, 12-artisan capacity, Diwali bookings & export packing buffer before committing dates",
        "डिलीवरी तारीख देने से पहले ऑर्डर संख्या, दिवाली ऑर्डर और एक्सपोर्ट पैकिंग समय की जांच करें"
      )}
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={check} className="lg:col-span-4 bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3 text-xs h-fit">
          <h2 className="font-bold text-navy-900 text-sm">Workshop Capacity Parameters</h2>
          <div>
            <label className="font-semibold text-slate-600">Total Order Pieces</label>
            <input type="number" min={1} value={orderUnits} onChange={(e) => setOrderUnits(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Monthly Capacity (12 artisans)</label>
            <input type="number" min={1} value={monthlyCapacity} onChange={(e) => setMonthlyCapacity(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Current Month Committed Units (Diwali)</label>
            <input type="number" min={0} value={committedOct} onChange={(e) => setCommittedOct(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Export Packing & Dispatch Buffer (days)</label>
            <input type="number" min={0} value={bufferDays} onChange={(e) => setBufferDays(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Days Until Buyer Deadline (Mid-Nov)</label>
            <input type="number" min={1} value={availableDays} onChange={(e) => setAvailableDays(Number(e.target.value))} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <div>
            <label className="font-semibold text-slate-600">Existing Commitments Note</label>
            <input value={note} onChange={(e) => setNote(e.target.value)} className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2" />
          </div>
          <button type="submit" className="w-full py-2.5 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700">
            Recalculate Feasibility
          </button>
        </form>

        <div className="lg:col-span-8 space-y-5">
          {result && sd && (
            <>
              <div className={`rounded-2xl border p-5 ${sd.feasibility_status === "FEASIBLE" ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"}`}>
                <div className="flex items-center gap-2 font-bold text-lg text-navy-900">
                  {sd.feasibility_status === "FEASIBLE" ? <CheckCircle2 className="w-5 h-5 text-emerald-700" /> : <AlertOctagon className="w-5 h-5 text-rose-700" />}
                  <span>Status: {sd.feasibility_status.replace(/_/g, " ")}</span>
                </div>
                <p className="text-sm text-slate-800 mt-2">{language === "hi" ? result.summary_hi : result.summary_en}</p>
              </div>

              <div className="grid sm:grid-cols-3 gap-4">
                <div className="bg-white rounded-2xl border border-slate-200 p-4">
                  <div className="text-xs text-slate-500">Estimated Days Needed</div>
                  <div className="text-2xl font-bold text-navy-900 mt-1">{sd.estimated_days_needed} days</div>
                  <div className="text-[11px] text-slate-400">Best case w/o Diwali: {sd.unconstrained_days_needed}d</div>
                </div>
                <div className="bg-white rounded-2xl border border-slate-200 p-4">
                  <div className="text-xs text-slate-500">Buyer Deadline Window</div>
                  <div className="text-2xl font-bold text-navy-900 mt-1">{sd.available_days_until_deadline} days</div>
                  <div className="text-[11px] text-slate-400">Before mid-November</div>
                </div>
                <div className="bg-white rounded-2xl border border-slate-200 p-4">
                  <div className="text-xs text-slate-500">Free October Capacity</div>
                  <div className="text-2xl font-bold text-navy-900 mt-1">{sd.free_capacity_month_1} pcs</div>
                  <div className="text-[11px] text-slate-400">Out of {sd.monthly_capacity_units}/mo</div>
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
                <h3 className="font-bold text-navy-900 text-sm flex items-center gap-2">
                  <CalendarClock className="w-4 h-4 text-brand-600" /> Bottlenecks & Practical Alternatives
                </h3>
                <ul className="list-disc pl-5 text-xs text-slate-700 space-y-1">
                  {sd.bottlenecks.map((b: string, i: number) => <li key={i}>{b}</li>)}
                </ul>
                <div className="grid sm:grid-cols-3 gap-3 pt-2">
                  {sd.alternatives.map((a: any, i: number) => (
                    <div key={i} className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-xs">
                      <div className="font-bold text-navy-900">{a.option}</div>
                      <p className="text-slate-700 mt-1">{a.detail}</p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
