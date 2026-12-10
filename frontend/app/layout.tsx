// app/layout.tsx - the "frame" around every page (header + footer).
// In the App Router, layout.tsx wraps all pages in its folder and below,
// and it stays on screen when you move between pages.

import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "EvidenceIQ - AI fact verification",
  description:
    "A planner, three web-grounded researchers and a judge verify any claim with cited sources and an evidence strength score.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">
        <header className="border-b border-slate-200 bg-white">
          <nav className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4">
            <Link href="/" className="flex items-center gap-2 text-lg font-bold tracking-tight">
              <span aria-hidden>🧠</span>
              <span>
                Evidence<span className="text-indigo-600">IQ</span>
              </span>
            </Link>
            <div className="flex gap-6 text-sm font-medium text-slate-600">
              <Link href="/" className="hover:text-indigo-600">
                Modes
              </Link>
              <Link href="/about" className="hover:text-indigo-600">
                How it works
              </Link>
            </div>
          </nav>
        </header>

        <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-10">{children}</main>

        <footer className="border-t border-slate-200 bg-white">
          <div className="mx-auto max-w-5xl px-4 py-6 text-center text-xs text-slate-500">
            EvidenceIQ uses AI and live web search. It can make mistakes, so always check the sources.
          </div>
        </footer>
      </body>
    </html>
  );
}
