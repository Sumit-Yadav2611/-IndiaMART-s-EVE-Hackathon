"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  Bot,
  Calculator,
  CalendarClock,
  FileCheck2,
  FolderKanban,
  Globe2,
  LayoutDashboard,
  MailCheck,
  Menu,
  PackageCheck,
  RotateCcw,
  ShieldAlert,
  X,
} from "lucide-react";
import { useLanguage } from "@/lib/i18n";
import { api } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/dashboard", en: "Dashboard", hi: "डैशबोर्ड", icon: LayoutDashboard },
  { href: "/enquiries", en: "Enquiry Workspace", hi: "निर्यात पूछताछ", icon: FolderKanban },
  { href: "/assistant", en: "AI Export Assistant", hi: "AI निर्यात सहायक", icon: Bot },
  { href: "/calculator", en: "Cost Calculator", hi: "लागत कैलकुलेटर", icon: Calculator },
  { href: "/risk", en: "Buyer Risk Checker", hi: "खरीदार जोखिम जांच", icon: ShieldAlert },
  { href: "/documents", en: "Docs & Readiness", hi: "दस्तावेज़ व तैयारी", icon: FileCheck2 },
  { href: "/production", en: "Production Planner", hi: "उत्पादन योजना", icon: CalendarClock },
  { href: "/packaging", en: "Packing Assistant", hi: "पैकेजिंग सहायक", icon: PackageCheck },
  { href: "/communications", en: "Emails & Approvals", hi: "ईमेल व स्वीकृति", icon: MailCheck },
  { href: "/learn", en: "Learning Center", hi: "निर्यात ज्ञान केंद्र", icon: BookOpen },
];

export function AppShell({
  children,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  title: string;
  subtitle?: string;
}) {
  const pathname = usePathname();
  const { language, setLanguage, t } = useLanguage();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [aiMode, setAiMode] = useState<string>("checking...");
  const [resetting, setResetting] = useState(false);

  useEffect(() => {
    api
      .getHealth()
      .then((h) => setAiMode(h.ai_mode || "demo"))
      .catch(() => setAiMode("offline"));
  }, []);

  const handleResetDemo = async () => {
    setResetting(true);
    try {
      await api.resetDemo();
      window.location.reload();
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className="min-h-screen flex bg-slate-50 text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col bg-navy-900 text-white shrink-0">
        <div className="px-5 py-5 border-b border-navy-800">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center shadow-sm">
              <Globe2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="font-bold text-base tracking-tight">ExportSaathi AI</div>
              <div className="text-[11px] text-slate-300">First Export Partner</div>
            </div>
          </Link>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                  active
                    ? "bg-brand-600 text-white shadow-sm"
                    : "text-slate-300 hover:bg-navy-800 hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{t(item.en, item.hi)}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t border-navy-800 space-y-2.5 text-xs">
          <div className="bg-navy-950 rounded-xl p-3 border border-navy-800">
            <div className="text-slate-400">Workshop Profile</div>
            <div className="font-semibold text-white mt-0.5">Kamala Devi & Pooja</div>
            <div className="text-slate-300">Saharanpur • 12 Artisans</div>
          </div>
          <button
            onClick={handleResetDemo}
            disabled={resetting}
            className="w-full flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg bg-navy-800 hover:bg-navy-950 text-slate-200 border border-slate-700 transition"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>{resetting ? "Resetting..." : t("Reset Demo Scenario", "डेमो रीसेट करें")}</span>
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-72 bg-navy-900 text-white flex flex-col p-4">
            <div className="flex items-center justify-between pb-4 border-b border-navy-800">
              <span className="font-bold">ExportSaathi AI</span>
              <button onClick={() => setMobileOpen(false)} aria-label="Close Menu">
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="mt-4 space-y-1 flex-1 overflow-y-auto">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium ${
                      active ? "bg-brand-600 text-white" : "text-slate-300 hover:bg-navy-800"
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{t(item.en, item.hi)}</span>
                  </Link>
                );
              })}
            </nav>
          </div>
          <div className="flex-1 bg-slate-900/50" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="bg-white border-b border-slate-200 px-4 sm:px-6 py-3.5 flex flex-wrap items-center justify-between gap-3 sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-lg border border-slate-200 text-slate-700"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-lg sm:text-xl font-bold text-navy-900">{title}</h1>
              {subtitle && <p className="text-xs sm:text-sm text-slate-500">{subtitle}</p>}
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <span
              className={`px-2.5 py-1 rounded-full text-xs font-semibold border ${
                aiMode === "gemini" || aiMode === "openai"
                  ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                  : aiMode === "offline"
                  ? "bg-rose-50 text-rose-700 border-rose-200"
                  : "bg-blue-50 text-brand-700 border-blue-200"
              }`}
            >
              AI Mode: {aiMode.toUpperCase()}
            </span>

            <div className="inline-flex rounded-lg border border-slate-200 p-0.5 bg-slate-100">
              <button
                onClick={() => setLanguage("en")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md transition ${
                  language === "en" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                EN
              </button>
              <button
                onClick={() => setLanguage("hi")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md transition ${
                  language === "hi" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                हिंदी
              </button>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
