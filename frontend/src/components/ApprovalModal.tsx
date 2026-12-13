"use client";

import React, { useState } from "react";
import { AlertTriangle, CheckCircle2, ShieldCheck, X, XCircle } from "lucide-react";

interface ApprovalModalProps {
  approval: any | null;
  onClose: () => void;
  onDecide: (id: number, decision: "APPROVED" | "REJECTED", note: string) => Promise<void>;
}

export function ApprovalModal({ approval, onClose, onDecide }: ApprovalModalProps) {
  const [note, setNote] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (!approval) return null;

  const handleAction = async (decision: "APPROVED" | "REJECTED") => {
    setSubmitting(true);
    try {
      await onDecide(approval.id, decision, note);
      onClose();
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4">
      <div className="bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto border border-slate-200">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-navy-900 text-white rounded-t-2xl">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="w-5 h-5 text-emerald-400" />
            <h3 className="font-semibold text-base">Human-in-the-Loop Approval Required</h3>
          </div>
          <button onClick={onClose} className="text-slate-300 hover:text-white" aria-label="Close">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 space-y-4 text-sm">
          <div>
            <p className="text-xs uppercase tracking-wider text-slate-500 font-semibold">Action Requested</p>
            <p className="text-base font-semibold text-slate-900 mt-0.5">{approval.title}</p>
            <p className="text-slate-600 mt-1">{approval.action_description}</p>
          </div>

          {approval.risks && approval.risks.length > 0 && (
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
              <div className="flex items-center gap-2 font-semibold text-amber-900 mb-1.5">
                <AlertTriangle className="w-4 h-4 text-amber-600" />
                <span>Risks & Checks Before Approving</span>
              </div>
              <ul className="list-disc pl-5 space-y-1 text-amber-900 text-xs">
                {approval.risks.map((r: string, idx: number) => (
                  <li key={idx}>{r}</li>
                ))}
              </ul>
            </div>
          )}

          {approval.expected_consequences && (
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
              <span className="font-semibold text-slate-700">Expected Consequence: </span>
              <span className="text-slate-600">{approval.expected_consequences}</span>
            </div>
          )}

          {approval.draft_content && (
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-500 font-semibold mb-1.5">
                Draft Content Preview (English)
              </p>
              <pre className="whitespace-pre-wrap font-sans bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs text-slate-800 max-h-60 overflow-y-auto">
                {approval.draft_content}
              </pre>
            </div>
          )}

          {approval.draft_content_hi && (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-3.5 text-xs text-blue-900">
              <p className="font-semibold mb-1">सरल हिंदी सारांश (Hindi Explanation):</p>
              <p>{approval.draft_content_hi}</p>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Reviewer Note (Optional)
            </label>
            <input
              type="text"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="e.g., Reviewed with Kamala Devi, okay to copy & send after checking buyer phone"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-600"
            />
          </div>

          <div className="flex flex-wrap items-center justify-end gap-3 pt-2 border-t border-slate-200">
            <button
              disabled={submitting}
              onClick={() => handleAction("REJECTED")}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-rose-300 bg-rose-50 text-rose-700 font-medium hover:bg-rose-100 disabled:opacity-50"
            >
              <XCircle className="w-4 h-4" />
              Reject
            </button>
            <button
              disabled={submitting}
              onClick={() => handleAction("APPROVED")}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-emerald-600 text-white font-medium hover:bg-emerald-700 disabled:opacity-50"
            >
              <CheckCircle2 className="w-4 h-4" />
              Explicitly Approve
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
