"use client";

import React, { useEffect, useState } from "react";
import { Bot, Download, Send, ShieldAlert, ShieldCheck, Upload } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ApprovalModal } from "@/components/ApprovalModal";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { api } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

const SUGGESTED_EN = [
  "Analyze Oakhaven's enquiry and check all risks",
  "Is ₹450 right for the 200 brass-inlay boxes?",
  "Can we deliver 400 pieces before mid-November?",
  "Should Pooja pay ₹15,000 for 24-hour IEC?",
  "What export certificates do we need?",
  "Draft and send a reply to Oakhaven",
];

const SUGGESTED_HI = [
  "ओकहेवन की पूछताछ की पूरी जांच करें",
  "क्या 200 ब्रास-इनले बॉक्स की कीमत ₹450 सही है?",
  "क्या हम नवंबर से पहले 400 पीस बना सकते हैं?",
  "क्या ₹15,000 वाला 24-घंटे IEC लाइसेंस लेना चाहिए?",
  "खरीदार के 60 दिन वाले भुगतान में क्या जोखिम है?",
];

export default function AssistantPage() {
  const { language, t } = useLanguage();
  const [conversations, setConversations] = useState<any[]>([]);
  const [activeConvoId, setActiveConvoId] = useState<number | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [approvalModal, setApprovalModal] = useState<any | null>(null);

  const loadConversations = async () => {
    const list = await api.getConversations();
    setConversations(list);
    if (list.length > 0) {
      setActiveConvoId(list[0].id);
      setMessages(list[0].messages || []);
    }
  };

  useEffect(() => {
    loadConversations().catch(() => {});
  }, []);

  const sendMessage = async (text: string) => {
    if (!text.trim()) return;
    setSending(true);
    const optimistic = { id: Date.now(), role: "user", content: text };
    setMessages((prev) => [...prev, optimistic]);
    setInput("");
    try {
      const res = await api.sendChat({
        message: text,
        language,
        conversation_id: activeConvoId,
      });
      setActiveConvoId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: res.message_id,
          role: "assistant",
          content: res.reply,
          structured_payload: res,
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleFileAttach = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("document_type", "buyer_enquiry");
    const uploaded = await api.uploadFile(fd);
    await sendMessage(
      `I uploaded file '${uploaded.original_filename}'. Findings: ${uploaded.validation_findings
        .map((f: any) => f.message)
        .join("; ")}. Please explain what to do next.`
    );
  };

  const openApproval = async (approvalId: number) => {
    const all = await api.getApprovals();
    const found = all.find((a: any) => a.id === approvalId);
    if (found) setApprovalModal(found);
  };

  const handleExportChat = () => {
    const blob = new Blob([JSON.stringify({ conversation_id: activeConvoId, messages }, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `exportsaathi-conversation-${activeConvoId || "chat"}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <AppShell
      title={t("AI Export Assistant", "AI निर्यात सहायक")}
      subtitle={t(
        "Bilingual English & Hindi export consultant powered by 8 specialist agents",
        "8 विशेषज्ञ AI एजेंट द्वारा संचालित हिंदी और अंग्रेज़ी निर्यात सलाहकार"
      )}
    >
      <div className="grid lg:grid-cols-12 gap-6">
        {/* Suggested Questions & Controls */}
        <div className="lg:col-span-4 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-bold text-navy-900 text-sm">
                {t("Suggested Questions", "सुझाए गए प्रश्न")}
              </h2>
              <button
                onClick={handleExportChat}
                className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 hover:underline"
              >
                <Download className="w-3.5 h-3.5" />
                Export Chat
              </button>
            </div>
            <div className="space-y-2">
              {(language === "hi" ? SUGGESTED_HI : SUGGESTED_EN).map((q) => (
                <button
                  key={q}
                  onClick={() => sendMessage(q)}
                  disabled={sending}
                  className="w-full text-left px-3 py-2.5 rounded-xl bg-slate-50 hover:bg-blue-50 border border-slate-200 hover:border-blue-300 text-xs text-slate-700 font-medium transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
            <h3 className="font-bold text-navy-900 text-xs uppercase tracking-wider mb-2">
              {t("Upload Enquiry or Quote File", "फ़ाइल अपलोड करें")}
            </h3>
            <label className="flex items-center justify-center gap-2 px-3 py-3 rounded-xl border border-dashed border-slate-300 bg-slate-50 hover:bg-slate-100 cursor-pointer text-xs font-medium text-slate-700">
              <Upload className="w-4 h-4 text-brand-600" />
              <span>Attach PDF / Text / CSV / Photo</span>
              <input type="file" onChange={handleFileAttach} className="hidden" />
            </label>
          </div>
        </div>

        {/* Chat Window */}
        <div className="lg:col-span-8 bg-white rounded-2xl border border-slate-200 shadow-sm flex flex-col h-[72vh]">
          <div className="flex-1 p-5 overflow-y-auto space-y-4">
            {messages.map((m) => (
              <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[88%] rounded-2xl p-4 text-sm space-y-3 ${
                    m.role === "user"
                      ? "bg-navy-900 text-white"
                      : "bg-slate-50 border border-slate-200 text-slate-800"
                  }`}
                >
                  {m.role === "assistant" && (
                    <div className="flex items-center justify-between gap-2 text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1.5 font-semibold text-navy-900">
                        <Bot className="w-4 h-4 text-brand-600" />
                        ExportSaathi Orchestrator
                      </span>
                      {m.structured_payload?.routed_agents && (
                        <span className="text-[11px] bg-white px-2 py-0.5 rounded-full border border-slate-200">
                          {m.structured_payload.routed_agents.length} agent(s)
                        </span>
                      )}
                    </div>
                  )}

                  <div className="whitespace-pre-wrap leading-relaxed text-xs sm:text-sm">{m.content}</div>

                  {/* Structured Agent Findings */}
                  {m.structured_payload?.risk_warnings?.length > 0 && (
                    <div className="space-y-1.5 pt-2 border-t border-slate-200">
                      <div className="text-xs font-bold text-rose-700 flex items-center gap-1">
                        <ShieldAlert className="w-3.5 h-3.5" />
                        <span>Risk Warnings</span>
                      </div>
                      {m.structured_payload.risk_warnings.slice(0, 4).map((rw: any, idx: number) => (
                        <div key={idx} className="text-xs bg-rose-50 border border-rose-200 rounded-lg p-2 text-rose-900">
                          <b>{rw.title}:</b> {rw.detail}
                        </div>
                      ))}
                    </div>
                  )}

                  {m.structured_payload?.facts?.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {m.structured_payload.facts.slice(0, 5).map((f: any, idx: number) => (
                        <div key={idx} className="inline-flex items-center gap-1.5 bg-white border border-slate-200 rounded-lg px-2 py-1 text-[11px]">
                          <span className="font-semibold text-slate-700">{f.label}:</span>
                          <span className="text-slate-600">{f.value}</span>
                          <ConfidenceBadge label={f.confidence} />
                        </div>
                      ))}
                    </div>
                  )}

                  {m.structured_payload?.requires_human_approval && m.structured_payload?.approval_request_id && (
                    <div className="pt-2">
                      <button
                        onClick={() => openApproval(m.structured_payload.approval_request_id)}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
                      >
                        <ShieldCheck className="w-4 h-4" />
                        <span>Review & Approve External Action</span>
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
            className="p-4 border-t border-slate-200 flex items-center gap-2"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={t(
                "Ask about brass-inlay pricing, buyer verification, IEC, Incoterms, packaging...",
                "ब्रास-इनले कीमत, खरीदार जांच, IEC, पैकेजिंग या डिलीवरी के बारे में पूछें..."
              )}
              className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-600"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-brand-600 text-white text-sm font-semibold hover:bg-brand-700 disabled:opacity-50"
            >
              <Send className="w-4 h-4" />
              <span>{t("Send", "भेजें")}</span>
            </button>
          </form>
        </div>
      </div>

      <ApprovalModal
        approval={approvalModal}
        onClose={() => setApprovalModal(null)}
        onDecide={async (id, decision, note) => {
          await api.decideApproval(id, decision, note);
        }}
      />
    </AppShell>
  );
}
