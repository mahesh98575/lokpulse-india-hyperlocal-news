"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { MapPin, Info, SlidersHorizontal } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import { NEWS_CATEGORIES } from "@/lib/config";
import type { ArticleCard, NewsListResponse } from "@/lib/types";
import { NewsCard } from "@/components/NewsCard";

export default function FeedPage() {
  const { user } = useAuth();
  const { lang, t } = useI18n();

  const [tab, setTab] = useState<"personalized" | "latest" | "followed">("personalized");
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [articles, setArticles] = useState<ArticleCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    const params = new URLSearchParams({ lang, page_size: "24" });
    if (selectedCategory) params.set("category", selectedCategory);
    if (tab === "personalized" && user?.preferences?.home_district_id) {
      params.set("personalized", "true");
    } else if (tab === "followed" && user) {
      params.set("followed_only", "true");
    }

    apiFetch<NewsListResponse>(`/news?${params.toString()}`)
      .then((res) => setArticles(res.items))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load news feed."))
      .finally(() => setLoading(false));
  }, [lang, tab, selectedCategory, user]);

  const homeDistrict = user?.preferences?.home_district;
  const hasDemo = articles.some((a) => a.is_demo);

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      {/* Honest Demo Notice Banner */}
      {hasDemo && (
        <div className="mb-6 flex items-start gap-2.5 rounded-lg border border-amber-200 bg-amber-50/80 px-4 py-3 text-xs text-amber-900">
          <Info className="h-4 w-4 shrink-0 mt-0.5 text-amber-700" />
          <span>{t("demo_banner")}</span>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-6 border-b border-[#e5e2dc]">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309] flex items-center gap-1.5">
            <MapPin className="h-3.5 w-3.5" />
            {homeDistrict
              ? `${lang === "te" ? homeDistrict.name_te || homeDistrict.name : homeDistrict.name} • LGD ${homeDistrict.lgd_code}`
              : lang === "te"
              ? "ఆంధ్రప్రదేశ్ ప్రారంభ ప్రాంతాలు"
              : "Andhra Pradesh Launch Regions"}
          </p>
          <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
            {tab === "personalized" ? t("for_you") : tab === "followed" ? t("followed_locs") : t("latest")}
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/map"
            className="inline-flex items-center gap-1.5 rounded-md border border-[#d6d2c9] bg-white px-3 py-1.5 text-xs font-medium text-[#111827] hover:bg-[#f3f1ec]"
          >
            <MapPin className="h-3.5 w-3.5 text-[#1e3a5f]" />
            {lang === "te" ? "ప్రాంతం మార్చండి" : "Explore Map"}
          </Link>
          {user && (
            <Link
              href="/settings"
              className="inline-flex items-center gap-1.5 rounded-md border border-[#d6d2c9] bg-white px-3 py-1.5 text-xs font-medium text-[#111827] hover:bg-[#f3f1ec]"
            >
              <SlidersHorizontal className="h-3.5 w-3.5" />
              {lang === "te" ? "ప్రాధాన్యతలు" : "Preferences"}
            </Link>
          )}
        </div>
      </div>

      {/* Tabs + Category Filter Bar */}
      <div className="mt-5 flex flex-col gap-4">
        <div className="flex items-center gap-2 border-b border-[#e5e2dc]">
          {[
            { id: "personalized" as const, label: t("for_you") },
            { id: "latest" as const, label: t("latest") },
            { id: "followed" as const, label: t("followed_locs") },
          ].map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`border-b-2 px-4 py-2.5 text-sm font-medium transition-colors ${
                tab === item.id
                  ? "border-[#1e3a5f] text-[#1e3a5f]"
                  : "border-transparent text-[#6b7280] hover:text-[#111827]"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          <button
            type="button"
            onClick={() => setSelectedCategory("")}
            className={`shrink-0 rounded-full border px-3 py-1 text-xs font-medium transition-colors ${
              selectedCategory === ""
                ? "border-[#1e3a5f] bg-[#1e3a5f] text-white"
                : "border-[#d6d2c9] bg-white text-[#374151] hover:bg-[#f3f1ec]"
            }`}
          >
            {t("all_categories")}
          </button>
          {NEWS_CATEGORIES.slice(0, 10).map((cat) => (
            <button
              key={cat.key}
              type="button"
              onClick={() => setSelectedCategory(cat.key)}
              className={`shrink-0 rounded-full border px-3 py-1 text-xs font-medium transition-colors ${
                selectedCategory === cat.key
                  ? "border-[#1e3a5f] bg-[#1e3a5f] text-white"
                  : "border-[#d6d2c9] bg-white text-[#374151] hover:bg-[#f3f1ec]"
              }`}
            >
              {lang === "te" ? cat.labelTe : cat.labelEn}
            </button>
          ))}
        </div>
      </div>

      {/* Feed Grid */}
      {loading ? (
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-52 animate-pulse rounded-lg border border-[#e5e2dc] bg-white p-5" />
          ))}
        </div>
      ) : error ? (
        <div className="mt-8 rounded-lg border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">
          {error}
        </div>
      ) : articles.length === 0 ? (
        <div className="mt-8 rounded-lg border border-[#e5e2dc] bg-white p-10 text-center">
          <p className="editorial-headline text-xl font-semibold text-[#111827]">
            No articles match this filter yet
          </p>
          <p className="mt-2 text-sm text-[#4b5563]">
            Try switching to Latest, clearing the category filter, or selecting a launch district (Chittoor, Tirupati, Annamayya).
          </p>
          <button
            type="button"
            onClick={() => {
              setSelectedCategory("");
              setTab("latest");
            }}
            className="mt-4 rounded-md bg-[#1e3a5f] px-4 py-2 text-xs font-semibold text-white hover:bg-[#152b47]"
          >
            View all latest
          </button>
        </div>
      ) : (
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          {articles.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      )}
    </div>
  );
}
