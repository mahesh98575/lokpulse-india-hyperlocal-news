"use client";

import { useState } from "react";
import { Search } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import type { ArticleCard, LocationBrief, NewsListResponse } from "@/lib/types";
import { NewsCard } from "@/components/NewsCard";
import Link from "next/link";

export default function SearchPage() {
  const { lang } = useI18n();
  const [query, setQuery] = useState("");
  const [articles, setArticles] = useState<ArticleCard[]>([]);
  const [locations, setLocations] = useState<LocationBrief[]>([]);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);

  const runSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setSearched(true);
    try {
      const [newsRes, locRes] = await Promise.all([
        apiFetch<NewsListResponse>(`/news/search?q=${encodeURIComponent(query)}&lang=${lang}`),
        apiFetch<LocationBrief[]>(`/locations/search?q=${encodeURIComponent(query)}`),
      ]);
      setArticles(newsRes.items);
      setLocations(locRes);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-10">
      <h1 className="editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
        {lang === "te" ? "వార్తలు మరియు ప్రాంతాలను శోధించండి" : "Search news & locations"}
      </h1>
      <p className="mt-2 text-sm text-[#4b5563]">
        Searches both English and Telugu article records as well as canonical LGD states, districts, and mandals.
      </p>

      <form onSubmit={runSearch} className="mt-6 flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 h-4 w-4 text-[#6b7280]" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Try: Chittoor, mango, Kuppam, Tirupati, చిత్తూరు..."
            className="w-full rounded-md border border-[#d6d2c9] bg-white pl-10 pr-4 py-2.5 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
          />
        </div>
        <button
          type="submit"
          className="rounded-md bg-[#1e3a5f] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#152b47]"
        >
          Search
        </button>
      </form>

      {locations.length > 0 && (
        <section className="mt-8">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-[#6b7280]">Matching Locations</h2>
          <div className="mt-3 flex flex-wrap gap-2">
            {locations.map((loc) => (
              <Link
                key={loc.id}
                href={loc.level === "state" ? `/state/${loc.slug}` : loc.level === "district" ? `/district/${loc.slug}` : "/map"}
                className="rounded-full border border-[#d6d2c9] bg-white px-3.5 py-1.5 text-xs font-medium text-[#111827] hover:border-[#1e3a5f]"
              >
                {lang === "te" ? loc.name_te || loc.name : loc.name}
                <span className="ml-1.5 text-[#6b7280] capitalize">({loc.level})</span>
              </Link>
            ))}
          </div>
        </section>
      )}

      {loading ? (
        <p className="mt-8 text-sm text-[#6b7280]">Searching...</p>
      ) : searched ? (
        <section className="mt-8">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-[#6b7280]">
            Matching Articles ({articles.length})
          </h2>
          {articles.length === 0 ? (
            <p className="mt-4 text-sm text-[#4b5563]">No articles found matching &ldquo;{query}&rdquo;.</p>
          ) : (
            <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-6">
              {articles.map((a) => (
                <NewsCard key={a.id} article={a} />
              ))}
            </div>
          )}
        </section>
      ) : null}
    </div>
  );
}
