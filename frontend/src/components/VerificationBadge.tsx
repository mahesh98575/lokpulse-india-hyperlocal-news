"use client";

import { ShieldCheck, ShieldAlert, ShieldQuestion, BadgeCheck, AlertTriangle } from "lucide-react";
import { VERIFICATION_META } from "@/lib/config";
import type { Lang } from "@/lib/i18n";

export function VerificationBadge({
  status,
  lang,
  compact = false,
}: {
  status: string;
  lang: Lang;
  compact?: boolean;
}) {
  const meta = VERIFICATION_META[status] || VERIFICATION_META.unverified;
  const label = lang === "te" ? meta.labelTe : meta.labelEn;

  const Icon =
    status === "officially_confirmed"
      ? BadgeCheck
      : status === "corroborated"
      ? ShieldCheck
      : status === "partially_verified"
      ? ShieldAlert
      : status === "disputed" || status === "false_claim"
      ? AlertTriangle
      : ShieldQuestion;

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium ${meta.bg} ${meta.text} ${meta.border}`}
      title={label}
    >
      <Icon className="h-3.5 w-3.5 shrink-0" />
      {compact ? label : <span>{label}</span>}
    </span>
  );
}
