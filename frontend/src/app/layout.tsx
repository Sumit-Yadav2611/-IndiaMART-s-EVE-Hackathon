import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/lib/i18n";

export const metadata: Metadata = {
  title: "ExportSaathi AI — Your First Export. Your Trusted AI Trade Partner.",
  description:
    "AI-powered export trade consultant, costing calculator, buyer verification, and compliance tracker for Indian artisans and small manufacturers.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">
        <LanguageProvider>{children}</LanguageProvider>
      </body>
    </html>
  );
}
