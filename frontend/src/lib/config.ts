export const APP_CONFIG = {
  appName: process.env.NEXT_PUBLIC_APP_NAME || "LokPulse",
  appNameTe: process.env.NEXT_PUBLIC_APP_NAME_TE || "లోక్‌పల్స్",
  apiUrl: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1",
  defaultLanguage: (process.env.NEXT_PUBLIC_DEFAULT_LANGUAGE === "te" ? "te" : "en") as "en" | "te",
};

export const NEWS_CATEGORIES = [
  { key: "government", labelEn: "Government", labelTe: "ప్రభుత్వం" },
  { key: "education", labelEn: "Education", labelTe: "విద్య" },
  { key: "agriculture", labelEn: "Agriculture", labelTe: "వ్యవసాయం" },
  { key: "public_infrastructure", labelEn: "Infrastructure", labelTe: "మౌలిక సదుపాయాలు" },
  { key: "employment", labelEn: "Employment", labelTe: "ఉద్యోగాలు" },
  { key: "health", labelEn: "Health", labelTe: "ఆరోగ్యం" },
  { key: "technology", labelEn: "Technology", labelTe: "టెక్నాలజీ" },
  { key: "ai", labelEn: "AI", labelTe: "ఏఐ" },
  { key: "politics", labelEn: "Politics", labelTe: "రాజకీయాలు" },
  { key: "sports", labelEn: "Sports", labelTe: "క్రీడలు" },
  { key: "business", labelEn: "Business", labelTe: "వ్యాపారం" },
  { key: "environment", labelEn: "Environment", labelTe: "పర్యావరణం" },
  { key: "crime", labelEn: "Crime", labelTe: "నేరాలు" },
  { key: "entertainment", labelEn: "Entertainment", labelTe: "వినోదం" },
];

export const VERIFICATION_META: Record<
  string,
  { labelEn: string; labelTe: string; bg: string; text: string; border: string }
> = {
  officially_confirmed: {
    labelEn: "Officially Confirmed",
    labelTe: "అధికారికంగా ధృవీకరించబడింది",
    bg: "bg-emerald-50",
    text: "text-emerald-800",
    border: "border-emerald-200",
  },
  corroborated: {
    labelEn: "Corroborated",
    labelTe: "బహుళ మూలాల ధృవీకరణ",
    bg: "bg-teal-50",
    text: "text-teal-800",
    border: "border-teal-200",
  },
  partially_verified: {
    labelEn: "Partially Verified",
    labelTe: "పాక్షికంగా ధృవీకరించబడింది",
    bg: "bg-amber-50",
    text: "text-amber-800",
    border: "border-amber-200",
  },
  unverified: {
    labelEn: "Unverified",
    labelTe: "ధృవీకరించబడలేదు",
    bg: "bg-stone-100",
    text: "text-stone-700",
    border: "border-stone-300",
  },
  disputed: {
    labelEn: "Disputed",
    labelTe: "వివాదాస్పదం",
    bg: "bg-orange-50",
    text: "text-orange-800",
    border: "border-orange-200",
  },
  false_claim: {
    labelEn: "False Claim",
    labelTe: "తప్పుడు సమాచారం",
    bg: "bg-rose-50",
    text: "text-rose-800",
    border: "border-rose-200",
  },
};

export function getCategoryLabel(key: string, lang: "en" | "te"): string {
  const found = NEWS_CATEGORIES.find((c) => c.key === key);
  if (!found) return key.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());
  return lang === "te" ? found.labelTe : found.labelEn;
}
