import type { Metadata } from "next";
import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata: Metadata = {
  title: "SupeRR Pressure Intelligence | Rajasthan Royals Hackathon",
  description: "Advanced Bayesian Cricket Clutch & Leverage Intelligence System for Rajasthan Royals IPL 2027 Recruitment",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#080D1F] text-slate-100 flex flex-col">
        <Navbar />
        <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8">
          {children}
        </main>
        <footer className="border-t border-[#1E2C52] bg-[#0A1128] py-6 text-center text-xs text-slate-400">
          <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
            <div>
              <span className="text-[#E83A82] font-bold">SupeRR Pressure Intelligence</span> — Built for Rajasthan Royals SupeRR Selector Season 2
            </div>
            <div>
              Validated on 200,999 deliveries (IPL & T20I 2022–2026) | 34 Automated Tests Certified
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
