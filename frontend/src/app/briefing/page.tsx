"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Volume2, FileCheck2, Calendar } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import type { DailyBriefing, LocationDetail } from "@/lib/types";
import { NewsCard } from "@/components/NewsCard";

function BriefingContent() {
  const searchParams = useSearchParams();
  const { user } = useAuth();
  const { lang } = useI18n();

  const initialDistrict = searchParams.get("district") || user?.preferences?.home_district?.slug || "chittoor";
  const [districtSlug, setDistrictSlug] = useState(initialDistrict);
  const [districts, setDistricts] = useState<LocationDetail[]>([]);
  const [brief, setBrief] = useState<DailyBriefing | null>(null);
  const [loading, setLoading] = useState(true);
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    apiFetch<LocationDetail[]>("/locations/states/andhra-pradesh/districts")
      .then((list) => setDistricts(list.filter((d) => d.article_count > 0 || d.is_launch_region)))
      .catch(() => {});
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  useEffect(() => {
    setLoading(true);
    apiFetch<DailyBriefing>(`/news/briefing/${districtSlug}?lang=${lang}`)
      .then(setBrief)
      .finally(() => setLoading(false));
  }, [districtSlug, lang]);

  const handleReadBriefing = () => {
    if (!brief || typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    if (speaking) {
      setSpeaking(false);
      return;
    }
    const text = [brief.headline, brief.overview, ...brief.top_articles.map((a) => `${a.headline}. ${a.summary}`)].join(". ");
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = lang === "te" ? "te-IN" : "en-IN";
    utter.onend = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utter);
  };

  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-8">
      <div className="flex flex-wrap items-end justify-between gap-4 pb-6 border-b border-[#e5e2dc]">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">Daily District Briefing</p>
          <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
            {brief?.headline || "Your District in 5 Minutes"}
          </h1>
          {brief && (
            <p className="mt-1 text-sm text-[#4b5563] inline-flex items-center gap-2">
              <Calendar className="h-3.5 w-3.5" /> {brief.date} • {brief.overview}
            </p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <select
            value={districtSlug}
            onChange={(e) => setDistrictSlug(e.target.value)}
            className="rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm"
          >
            {districts.length > 0 ? (
              districts.map((d) => (
                <option key={d.id} value={d.slug}>
                  {lang === "te" ? d.name_te || d.name : d.name} (LGD {d.lgd_code})
                </option>
              ))
            ) : (
              <option value={districtSlug}>{districtSlug}</option>
            )}
          </select>
          <button
            type="button"
            onClick={handleReadBriefing}
            className="inline-flex items-center gap-1.5 rounded-md bg-[#1e3a5f] px-3.5 py-2 text-xs font-semibold text-white hover:bg-[#152b47]"
          >
            <Volume2 className="h-4 w-4" />
            {speaking ? "Stop Audio" : "Listen"}
          </button>
        </div>
      </div>

      {loading ? (
        <div className="mt-8 h-52 animate-pulse rounded-lg bg-white border border-[#e5e2dc]" />
      ) : brief ? (
        <div className="mt-8 space-y-10">
          <section>
            <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">Top District Updates</h2>
            <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-6">
              {brief.top_articles.map((a) => (
                <NewsCard key={a.id} article={a} />
              ))}
            </div>
          </section>

          {brief.official_notices.length > 0 && (
            <section>
              <h2 className="editorial-headline text-2xl font-semibold text-[#111827] flex items-center gap-2">
                <FileCheck2 className="h-5 w-5 text-[#1e3a5f]" />
                Official Notices &amp; Opportunities
              </h2>
              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-6">
                {brief.official_notices.map((a) => (
                  <NewsCard key={a.id} article={a} />
                ))}
              </div>
            </section>
          )}
        </div>
      ) : null}
    </div>
  );
}

export default function BriefingPage() {
  return (
    <Suspense fallback={<div className="mx-auto max-w-5xl px-4 py-12 text-sm text-[#6b7280]">Loading briefing...</div>}>
      <BriefingContent />
    </Suspense>
  );
}
