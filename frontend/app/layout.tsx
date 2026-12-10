// app/layout.tsx - the "frame" around every page (header + footer).
// In the App Router, layout.tsx wraps all pages in its folder and below,
// and it stays on screen when you move between pages.

import type { Metadata } from "next";
import { Bricolage_Grotesque, Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

// next/font downloads fonts at build time and serves them from your own site (fast, no layout jump).
const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });
// Display font for headlines: a modern grotesque with a bit of character.
const display = Bricolage_Grotesque({ variable: "--font-bricolage", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "EvidenceIQ - check it before you share it",
  description:
    "A planner, three researchers and a judge verify any claim and show an evidence strength score.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} ${display.variable} h-full antialiased`}
    >
      <body className="flex min-h-full flex-col">
        <header className="sticky top-0 z-10 border-b border-line bg-paper/85 backdrop-blur">
          <nav className="mx-auto flex h-14 max-w-6xl items-center justify-between px-5">
            <Link href="/" className="flex items-baseline gap-2">
              <span className="font-display font-semibold tracking-tight text-2xl leading-none">
                Evidence<span className="text-signal">IQ</span>
              </span>
              <span className="eyebrow hidden sm:inline">fact verification</span>
            </Link>
            <div className="flex items-center gap-6 font-mono text-xs uppercase tracking-wider">
              <Link href="/" className="text-muted transition hover:text-ink">
                Modes
              </Link>
              <Link href="/about" className="text-muted transition hover:text-ink">
                How it works
              </Link>
            </div>
          </nav>
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 px-5 py-12 sm:py-16">{children}</main>

        <footer className="border-t border-line">
          <div className="mx-auto flex max-w-6xl flex-col gap-2 px-5 py-6 sm:flex-row sm:items-center sm:justify-between">
            <span className="font-display font-semibold tracking-tight text-lg">
              Evidence<span className="text-signal">IQ</span>
            </span>
            <span className="eyebrow">AI can be wrong. Always open the sources.</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
