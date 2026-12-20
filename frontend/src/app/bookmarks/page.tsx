"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Bookmark } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import type { ArticleCard } from "@/lib/types";
import { NewsCard } from "@/components/NewsCard";

export default function BookmarksPage() {
  const { user, loading: authLoading } = useAuth();
  const { lang } = useI18n();
  const [items, setItems] = useState<{ article_id: number; article: ArticleCard }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) {
      setLoading(false);
      return;
    }
    apiFetch<{ article_id: number; article: ArticleCard }[]>(`/bookmarks?lang=${lang}`, { auth: true })
      .then(setItems)
      .finally(() => setLoading(false));
  }, [user, lang]);

  if (!authLoading && !user) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center">
        <Bookmark className="mx-auto h-8 w-8 text-[#1e3a5f]" />
        <h1 className="mt-4 editorial-headline text-2xl font-semibold">Sign in to view saved articles</h1>
        <Link href="/login" className="mt-4 inline-block rounded-md bg-[#1e3a5f] px-5 py-2 text-sm font-semibold text-white">
          Sign in
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">Saved Articles</h1>
      <p className="mt-2 text-sm text-[#4b5563]">Your bookmarked district reports and official notices.</p>

      {loading ? (
        <div className="mt-8 h-40 animate-pulse rounded-lg bg-white border border-[#e5e2dc]" />
      ) : items.length === 0 ? (
        <div className="mt-8 rounded-lg border border-[#e5e2dc] bg-white p-10 text-center">
          <p className="text-sm text-[#4b5563]">You haven&apos;t saved any articles yet.</p>
          <Link href="/feed" className="mt-4 inline-block text-sm font-semibold text-[#1e3a5f] underline">
            Browse your feed
          </Link>
        </div>
      ) : (
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          {items.map((item) => (
            <NewsCard
              key={item.article_id}
              article={item.article}
              onBookmarkChange={(id, saved) => {
                if (!saved) setItems((prev) => prev.filter((x) => x.article_id !== id));
              }}
            />
          ))}
        </div>
      )}
    </div>
  );
}
