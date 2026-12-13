"use client";

import React from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Bot,
  Calculator,
  CheckCircle2,
  FileCheck2,
  Globe2,
  Languages,
  PackageCheck,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { useLanguage } from "@/lib/i18n";

export default function LandingPage() {
  const { language, setLanguage, t } = useLanguage();

  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Top Navbar */}
      <header className="border-b border-slate-200 bg-white/95 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-navy-900 flex items-center justify-center">
              <Globe2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="font-bold text-lg text-navy-900">ExportSaathi AI</span>
              <span className="hidden sm:inline-block ml-2 text-xs text-slate-500 border-l border-slate-200 pl-2">
                {t("Your First Export. Your Trusted AI Trade Partner.", "आपका पहला निर्यात। आपका विश्वसनीय AI व्यापार साथी।")}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="inline-flex rounded-lg border border-slate-200 p-0.5 bg-slate-100">
              <button
                onClick={() => setLanguage("en")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md ${
                  language === "en" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                EN
              </button>
              <button
                onClick={() => setLanguage("hi")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md ${
                  language === "hi" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                हिंदी
              </button>
            </div>
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-navy-900 text-white text-sm font-semibold hover:bg-navy-800 transition"
            >
              <span>{t("Open Workspace", "वर्कस्पेस खोलें")}</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="bg-slate-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-14 sm:py-20 grid lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-50 border border-blue-200 text-brand-700 text-xs font-semibold">
              <ShieldCheck className="w-4 h-4" />
              <span>{t("Built for Indian Artisans, MSMEs & First-Time Exporters", "भारतीय कारीगरों और पहली बार निर्यात करने वाले व्यवसायों के लिए")}</span>
            </div>

            <h1 className="text-3xl sm:text-5xl font-bold text-navy-900 tracking-tight leading-tight">
              {t(
                "Your First Export. Your Trusted AI Trade Partner.",
                "आपका पहला निर्यात। आपका विश्वसनीय AI व्यापार साथी।"
              )}
            </h1>

            <p className="text-base sm:text-lg text-slate-600 max-w-2xl leading-relaxed">
              {t(
                "ExportSaathi AI coordinates 8 specialist trade agents to verify overseas buyers, catch hidden pricing mismatches, check workshop capacity, calculate EXW/FOB/CIF costs accurately, and block risky commitments until you approve.",
                "ExportSaathi AI के 8 विशेषज्ञ AI एजेंट खरीदार की जांच करते हैं, छिपी हुई लागत की गलतियां पकड़ते हैं, उत्पादन क्षमता जांचते हैं, और आपकी अनुमति के बिना कोई भी ईमेल या कोटेशन नहीं भेजते।"
              )}
            </p>

            <div className="flex flex-wrap gap-3 pt-2">
              <Link
                href="/enquiries"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700 shadow-sm transition"
              >
                <span>{t("Launch Kamala Devi Demo Scenario", "कमला देवी डेमो चलाएं")}</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                href="/assistant"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-white border border-slate-300 text-navy-900 font-semibold hover:bg-slate-100 transition"
              >
                <Languages className="w-4 h-4 text-brand-600" />
                <span>{t("Ask AI in Hindi / English", "हिंदी / अंग्रेज़ी में AI से पूछें")}</span>
              </Link>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Preloaded Case Study</p>
                  <h2 className="text-base font-bold text-navy-900">Saharanpur Sheesham Crafts → Oakhaven</h2>
                </div>
                <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-200">
                  6 Risks Caught
                </span>
              </div>

              <div className="space-y-2.5 text-sm">
                {[
                  { label: "Brass-inlay box (Photo 3) vs ₹450 plain price", tag: "+₹120/pc mismatch", color: "text-rose-700 bg-rose-50" },
                  { label: "50% post-delivery + 50% at 60 days payment", tag: "Unsecured Credit Risk", color: "text-rose-700 bg-rose-50" },
                  { label: "400 pcs order vs 300/mo capacity + Diwali orders", tag: "Timeline Infeasible", color: "text-amber-800 bg-amber-50" },
                  { label: "₹15,000 '24-hour IEC' third-party website", tag: "Scam Alert (Gov fee ₹500)", color: "text-rose-700 bg-rose-50" },
                  { label: "Newspaper & jute sacks current packaging", tag: "Moisture/Breakage Risk", color: "text-amber-800 bg-amber-50" },
                ].map((row, idx) => (
                  <div key={idx} className="flex items-center justify-between gap-2 p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <span className="text-slate-700 text-xs font-medium">{row.label}</span>
                    <span className={`px-2 py-0.5 rounded-md text-[11px] font-semibold shrink-0 ${row.color}`}>
                      {row.tag}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-14">
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-navy-900">{t("How ExportSaathi AI Protects First-Time Exporters", "ExportSaathi AI कैसे काम करता है")}</h2>
          <p className="text-slate-600 mt-1 text-sm">
            {t("From raw buyer email to verified, human-approved export action in four structured stages.", "खरीदार के पहले ईमेल से सुरक्षित निर्यात निर्णय तक 4 आसान चरण।")}
          </p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            {
              step: "01",
              title: t("Read & Extract Enquiry", "पूछताछ पढ़ें और जांचें"),
              desc: t("Upload buyer emails or catalogs; detect missing fields and variant cost differences automatically.", "ईमेल या कैटलॉग अपलोड करें; छूटी जानकारी और वैरिएंट लागत अंतर तुरंत पकड़ें।"),
            },
            {
              step: "02",
              title: t("8-Agent Risk & Capacity Audit", "8 AI एजेंट द्वारा जांच"),
              desc: t("Verify buyer email/website signals, payment terms, workshop capacity, IEC status, and packaging.", "खरीदार, भुगतान शर्तें, वर्कशॉप क्षमता, IEC और पैकेजिंग जोखिम एक साथ जांचें।"),
            },
            {
              step: "03",
              title: t("Transparent EXW/FOB/CIF Pricing", "पारदर्शी निर्यात लागत गणना"),
              desc: t("Calculate USD pricing with visible formulas. Pending freight or bank quotes are never fabricated.", "स्पष्ट फ़ॉर्मूले के साथ USD कीमत निकालें — कोई भी अनुमानित किराया मनगढ़ंत नहीं।"),
            },
            {
              step: "04",
              title: t("Human-in-the-Loop Approval", "आपकी मंजूरी के बाद ही कार्रवाई"),
              desc: t("Review bilingual drafts, risks, and consequences. Nothing is sent or committed without your click.", "अंग्रेज़ी ड्राफ्ट और हिंदी सारांश देखें — आपकी अनुमति के बिना कुछ नहीं भेजा जाता।"),
            },
          ].map((item) => (
            <div key={item.step} className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
              <div className="text-xs font-bold text-brand-600 mb-2">STEP {item.step}</div>
              <h3 className="font-bold text-navy-900 mb-1.5">{item.title}</h3>
              <p className="text-xs text-slate-600 leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Main Capabilities */}
      <section className="bg-slate-50 border-y border-slate-200 py-14">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <h2 className="text-2xl font-bold text-navy-900 mb-8">{t("Core Platform Modules", "मुख्य सुविधाएं")}</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {[
              { icon: Bot, title: "Multi-Agent Orchestrator", desc: "8 specialist agents with transparent reasoning trace and confidence labels.", href: "/assistant" },
              { icon: ShieldAlert, title: "Buyer Risk & Payment Safety", desc: "6-category scoring + 5 international payment method trade-offs.", href: "/risk" },
              { icon: Calculator, title: "Interactive Cost Calculator", desc: "EXW, FCA, FOB, CFR, CIF, DAP, DDP with Margin vs Markup & PDF export.", href: "/calculator" },
              { icon: FileCheck2, title: "12-Stage Readiness & Docs", desc: "DGFT IEC guidance, ₹15k scam warning, Sheesham timber checks & evidence tracker.", href: "/documents" },
              { icon: PackageCheck, title: "Production & Export Packaging", desc: "Workshop capacity conflict check + 5-layer moisture/impact packing plan.", href: "/packaging" },
              { icon: CheckCircle2, title: "HITL Communications Center", desc: "Bilingual email templates & Proforma Invoice drafts gated by explicit approval.", href: "/communications" },
            ].map((cap) => {
              const Icon = cap.icon;
              return (
                <Link
                  key={cap.title}
                  href={cap.href}
                  className="bg-white rounded-2xl border border-slate-200 p-5 hover:border-brand-600 hover:shadow-sm transition group"
                >
                  <Icon className="w-6 h-6 text-brand-600 mb-3" />
                  <h3 className="font-bold text-navy-900 group-hover:text-brand-600 transition">{cap.title}</h3>
                  <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{cap.desc}</p>
                </Link>
              );
            })}
          </div>
        </div>
      </section>

      {/* Safety-first Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-14">
        <div className="bg-navy-900 text-white rounded-2xl p-8 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 text-amber-300 text-xs font-semibold uppercase tracking-wider">
              <AlertTriangle className="w-4 h-4" />
              <span>Safety-First & Zero-Fabrication Guarantee</span>
            </div>
            <h2 className="text-2xl font-bold">
              {t("Never Guessing Regulations. Never Auto-Sending Emails.", "नियमों का अंदाज़ा नहीं। बिना मंजूरी कोई ईमेल नहीं।")}
            </h2>
            <p className="text-sm text-slate-300">
              Every output distinguishes Confirmed, User-Provided, Calculated, Estimate, Missing, and Official-Verification-Required information, citing official portals (DGFT, ICEGATE, CBIC, EPCH).
            </p>
          </div>
          <Link
            href="/dashboard"
            className="px-5 py-3 rounded-xl bg-white text-navy-900 font-semibold text-sm hover:bg-slate-100 shrink-0"
          >
            {t("Enter ExportSaathi Dashboard", "डैशबोर्ड पर जाएं")}
          </Link>
        </div>
      </section>

      <footer className="border-t border-slate-200 py-8 text-center text-xs text-slate-500">
        ExportSaathi AI — IndiaMART Hackathon Problem 8: The First Export | Decision-support tool; verify statutory compliance with licensed CHA, AD Bank, and DGFT.
      </footer>
    </div>
  );
}
