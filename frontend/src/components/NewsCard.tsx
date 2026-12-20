"use client";

import Link from "next/link";
import { Bookmark, ExternalLink, MapPin, Clock, ArrowRight, FileCheck2 } from "lucide-react";
import { useState } from "react";
import type { ArticleCard } from "@/lib/types";
import { getCategoryLabel } from "@/lib/config";
import { useI18n } from "@/lib/i18n";
import { useAuth } from "@/lib/auth-context";
import { apiFetch } from "@/lib/api";
import { VerificationBadge } from "./VerificationBadge";

function formatRelativeTime(iso: string, lang: "en" | "te"): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  const mins = Math.max(1, Math.round(diffMs / 60000));
  if (mins < 60) return lang === "te" ? `${mins} ని. క్రితం` : `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return lang === "te" ? `${hrs} గం. క్రితం` : `${hrs}h ago`;
  const days = Math.round(hrs / 24);
  return lang === "te" ? `${days} రో. క్రితం` : `${days}d ago`;
}

export function NewsCard({
  article,
  onBookmarkChange,
}: {
  article: ArticleCard;
  onBookmarkChange?: (articleId: number, saved: boolean) => void;
}) {
  const { lang, t } = useI18n();
  const { user } = useAuth();
  const [saved, setSaved] = useState(article.is_bookmarked);
  const [busy, setBusy] = useState(false);

  const locationLabel = article.primary_location
    ? lang === "te"
      ? article.primary_location.name_te || article.primary_location.name
      : article.primary_location.name
    : null;

  const toggleBookmark = async () => {
    if (!user || busy) return;
    setBusy(true);
    try {
      if (saved) {
        await apiFetch(`/bookmarks/${article.id}`, { method: "DELETE", auth: true });
        setSaved(false);
        onBookmarkChange?.(article.id, false);
      } else {
        await apiFetch("/bookmarks", {
          method: "POST",
          auth: true,
          body: JSON.stringify({ article_id: article.id }),
        });
        setSaved(true);
        onBookmarkChange?.(article.id, true);
      }
    } catch {
      // keep previous UI state on error
    } finally {
      setBusy(false);
    }
  };

  return (
    <article className="group flex flex-col justify-between rounded-lg border border-[#e5e2dc] bg-white p-5 transition-all hover:border-[#c8c2b6] hover:shadow-sm">
      <div>
        {/* Top Meta Row: Category, Location, Time, Demo Badge */}
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-semibold uppercase tracking-wider text-[#b45309]">
              {getCategoryLabel(article.category, lang)}
            </span>
            {locationLabel && (
              <Link
                href={
                  article.primary_location?.level === "district"
                    ? `/district/${article.primary_location.slug}`
                    : "/map"
                }
                className="inline-flex items-center gap-1 text-[#4b5563] hover:text-[#1e3a5f]"
              >
                <MapPin className="h-3 w-3" />
                <span>{locationLabel}</span>
              </Link>
            )}
            <span className="inline-flex items-center gap-1 text-[#6b7280]">
              <Clock className="h-3 w-3" />
              {formatRelativeTime(article.published_at, lang)}
            </span>
          </div>

          {article.is_demo && (
            <span className="rounded bg-amber-50 border border-amber-200 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-amber-800">
              {t("demo_badge")}
            </span>
          )}
        </div>

        {/* Permitted Image ONLY (never unrelated or unverified copyright photos) */}
        {article.permitted_image && (
          <div className="mt-3 overflow-hidden rounded-md border border-[#ece9e2]">
            <img
              src={article.permitted_image.image_url}
              alt={article.permitted_image.alt_text || article.headline}
              className="h-44 w-full object-cover"
            />
            {article.permitted_image.attribution && (
              <p className="bg-[#f8f7f3] px-2.5 py-1 text-[11px] text-[#6b7280]">
                {article.permitted_image.attribution}
              </p>
            )}
          </div>
        )}

        {/* Headline */}
        <h3 className="mt-3 editorial-headline text-xl font-semibold leading-snug text-[#111827] group-hover:text-[#1e3a5f] transition-colors">
          <Link href={`/article/${article.id}`}>{article.headline}</Link>
        </h3>

        {/* Concise Summary */}
        <p className="mt-2.5 text-sm leading-relaxed text-[#4b5563] line-clamp-3">
          {article.summary}
        </p>

        {/* Recommendation Explanation */}
        {article.recommendation_reason && (
          <p className="mt-3 text-xs text-[#1e3a5f] bg-[#1e3a5f]/5 border border-[#1e3a5f]/15 rounded px-2.5 py-1 inline-block">
            {article.recommendation_reason}
          </p>
        )}
      </div>

      {/* Footer: Attribution, Verification, Actions */}
      <div className="mt-5 pt-3.5 border-t border-[#efede8] space-y-2.5">
        <div className="flex flex-wrap items-center gap-2">
          <VerificationBadge status={article.verification_status} lang={lang} />
          <span className="inline-flex items-center gap-1 text-xs text-[#6b7280]">
            {article.content_kind === "gov_notice" && <FileCheck2 className="h-3.5 w-3.5 text-[#1e3a5f] shrink-0" />}
            <span className="truncate max-w-[240px]">{article.publisher_name}</span>
          </span>
        </div>

        <div className="flex items-center justify-end gap-2">
          {user && (
            <button
              type="button"
              onClick={toggleBookmark}
              disabled={busy}
              className={`inline-flex items-center gap-1 rounded-md border px-2 py-1 text-xs font-medium transition-colors ${
                saved
                  ? "border-[#1e3a5f] bg-[#1e3a5f]/10 text-[#1e3a5f]"
                  : "border-[#e5e2dc] text-[#4b5563] hover:bg-[#f3f1ec]"
              }`}
              title={saved ? t("saved") : t("save")}
            >
              <Bookmark className={`h-3.5 w-3.5 ${saved ? "fill-current" : ""}`} />
              <span className="hidden sm:inline">{saved ? t("saved") : t("save")}</span>
            </button>
          )}
          <a
            href={article.original_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 rounded-md border border-[#e5e2dc] px-2 py-1 text-xs font-medium text-[#4b5563] hover:bg-[#f3f1ec]"
            title={t("read_original")}
          >
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
          <Link
            href={`/article/${article.id}`}
            className="inline-flex items-center gap-1 rounded-md bg-[#1e3a5f] px-2.5 py-1 text-xs font-medium text-white hover:bg-[#152b47]"
          >
            <span>{t("open_article")}</span>
            <ArrowRight className="h-3 w-3" />
          </Link>
        </div>
      </div>
    </article>
  );
}
