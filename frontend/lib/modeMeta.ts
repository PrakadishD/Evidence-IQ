// lib/modeMeta.ts - frontend-only extras for each mode: an icon and example claims.
// The backend owns the mode's name, tagline and hint; this file only adds visuals.

import {
  Building2,
  FlaskConical,
  Newspaper,
  ShieldCheck,
  Stethoscope,
  Vote,
  type LucideIcon,
} from "lucide-react";

interface ModeMeta {
  icon: LucideIcon;
  examples: string[];
}

export const MODE_META: Record<string, ModeMeta> = {
  whatsapp_shield: {
    icon: ShieldCheck,
    examples: [
      "Forward to everyone! Drinking hot water every 15 minutes kills the virus in your throat.",
      "From tomorrow all 500 rupee notes will be cancelled, says RBI. Share before it's too late!",
    ],
  },
  medical_myths: {
    icon: Stethoscope,
    examples: ["Drinking turmeric milk every day cures type 2 diabetes.", "Cracking your knuckles causes arthritis."],
  },
  election_watch: {
    icon: Vote,
    examples: [
      "You can vote online in Indian general elections using your Aadhaar number.",
      "Voters can use a passport as photo ID at a polling booth in India.",
    ],
  },
  research_validator: {
    icon: FlaskConical,
    examples: [
      "Scientists found that drinking red wine is as good for you as an hour at the gym.",
      "A study proved that people only use 10% of their brains.",
    ],
  },
  news_scorer: {
    icon: Newspaper,
    examples: [
      "Great Wall of China is the only man-made structure visible from space, say astronauts.",
      "NASA confirms Earth will go dark for six days next month.",
    ],
  },
  due_diligence: {
    icon: Building2,
    examples: [
      "This crypto app is SEBI registered and guarantees 4% returns every week.",
      "Zerodha is registered with SEBI as a stockbroker.",
    ],
  },
};

export function modeIndex(id: string): string {
  const i = Object.keys(MODE_META).indexOf(id);
  return String(i === -1 ? 0 : i + 1).padStart(2, "0");
}
