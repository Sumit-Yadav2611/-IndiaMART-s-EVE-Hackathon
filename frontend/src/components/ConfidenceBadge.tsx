"use client";

import React from "react";

const STYLES: Record<string, string> = {
  Confirmed: "bg-emerald-50 text-emerald-800 border-emerald-200",
  "User-Provided": "bg-blue-50 text-blue-800 border-blue-200",
  Calculated: "bg-indigo-50 text-indigo-800 border-indigo-200",
  Estimate: "bg-amber-50 text-amber-800 border-amber-200",
  "Missing Information": "bg-rose-50 text-rose-800 border-rose-200",
  "Requires Official Verification": "bg-purple-50 text-purple-800 border-purple-200",
};

export function ConfidenceBadge({ label }: { label: string }) {
  const cls = STYLES[label] || "bg-slate-100 text-slate-700 border-slate-200";
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${cls}`}>
      {label}
    </span>
  );
}
