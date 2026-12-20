"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft, Search, BookOpenCheck, Plus, Check } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { useAuth } from "@/lib/auth-context";
import type { ArticleCard, LocationBrief, LocationDetail, NewsListResponse } from "@/lib/types";
import { NewsCard } from "@/components/NewsCard";

export default function DistrictPage() {
  const params = useParams<{ districtId: string }>();
  const { lang } = useI18n();
  const { user, refreshUser } = useAuth();

  const [district, setDistrict] = useState<LocationDetail | null>(null);
  const [stateLoc, setStateLoc] = useState<LocationBrief | null>(null);
  const [subdistricts, setSubdistricts] = useState<LocationDetail[]>([]);
  const [articles, setArticles] = useState<ArticleCard[]>([]);
  const [mandalQuery, setMandalQuery] = useState("");
  const [selectedMandal, setSelectedMandal] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [followBusy, setFollowBusy] = useState(false);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      apiFetch<{ district: LocationDetail; state: LocationBrief | null; subdistricts: LocationDetail[] }>(
        `/locations/districts/${params.districtId}`
      ),
      apiFetch<NewsListResponse>(`/news/district/${params.districtId}?lang=${lang}`),
    ])
      .then(([locData, newsData]) => {
        setDistrict(locData.district);
        setStateLoc(locData.state);
        setSubdistricts(locData.subdistricts || []);
        setArticles(newsData.items);
      })
      .finally(() => setLoading(false));
  }, [params.districtId, lang]);

  useEffect(() => {
    if (!district) return;
    const path = selectedMandal
      ? `/news/district/${selectedMandal}?lang=${lang}`
      : `/news/district/${district.id}?lang=${lang}`;
    apiFetch<NewsListResponse>(path)
      .then((res) => setArticles(res.items))
      .catch(() => {});
  }, [selectedMandal, district, lang]);

  const isFollowed = Boolean(district && user?.preferences?.followed_location_ids.includes(district.id));

  const toggleFollowDistrict = async () => {
    if (!user || !district || followBusy) return;
    setFollowBusy(true);
    try {
      const current = user.preferences?.followed_location_ids || [];
      const next = isFollowed ? current.filter((id) => id !== district.id) : [...current, district.id];
      await apiFetch("/users/preferences", {
        method: "PATCH",
        auth: true,
        body: JSON.stringify({ followed_location_ids: next }),
      });
      await refreshUser();
    } finally {
      setFollowBusy(false);
    }
  };

  const filteredMandals = mandalQuery.trim()
    ? subdistricts.filter(
        (m) => m.name.toLowerCase().includes(mandalQuery.toLowerCase()) || (m.name_te && m.name_te.includes(mandalQuery))
      )
    : subdistricts;

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex flex-wrap items-center gap-3 text-xs text-[#4b5563]">
        <Link href="/map" className="hover:text-[#1e3a5f] inline-flex items-center gap-1">
          <ArrowLeft className="h-3.5 w-3.5" /> India
        </Link>
        {stateLoc && (
          <>
            <span>/</span>
            <Link href={`/state/${stateLoc.slug}`} className="hover:text-[#1e3a5f]">
              {lang === "te" ? stateLoc.name_te || stateLoc.name : stateLoc.name}
            </Link>
          </>
        )}
      </div>

      {loading ? (
        <div className="mt-6 h-48 animate-pulse rounded-lg border border-[#e5e2dc] bg-white" />
      ) : district ? (
        <>
          <div className="mt-3 flex flex-col md:flex-row md:items-end justify-between gap-4 pb-6 border-b border-[#e5e2dc]">
            <div>
              <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">
                {lang === "te" ? `అధికారిక జిల్లా • LGD ${district.lgd_code}` : `Canonical District • LGD ${district.lgd_code}`}
              </p>
              <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
                {lang === "te" ? district.name_te || district.name : district.name}
              </h1>
              <p className="mt-1 text-sm text-[#4b5563]">
                {lang === "te"
                  ? `${subdistricts.length} మండలాలు • ${articles.length} ప్రచురిత వార్తలు`
                  : `${subdistricts.length} mandals/subdistricts indexed • ${articles.length} published items shown`}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <Link
                href={`/briefing?district=${district.slug}`}
                className="inline-flex items-center gap-1.5 rounded-md border border-[#d6d2c9] bg-white px-3.5 py-2 text-xs font-semibold text-[#111827] hover:bg-[#f3f1ec]"
              >
                <BookOpenCheck className="h-4 w-4 text-[#1e3a5f]" />
                {lang === "te" ? "5-ని. సంక్షిప్తం" : "5-Min Briefing"}
              </Link>
              {user && (
                <button
                  type="button"
                  onClick={toggleFollowDistrict}
                  disabled={followBusy}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3.5 py-2 text-xs font-semibold transition-colors ${
                    isFollowed
                      ? "border border-[#1e3a5f] bg-[#1e3a5f]/10 text-[#1e3a5f]"
                      : "bg-[#1e3a5f] text-white hover:bg-[#152b47]"
                  }`}
                >
                  {isFollowed ? <Check className="h-3.5 w-3.5" /> : <Plus className="h-3.5 w-3.5" />}
                  {isFollowed ? (lang === "te" ? "అనుసరిస్తున్నారు" : "Following") : lang === "te" ? "జిల్లాను అనుసరించండి" : "Follow District"}
                </button>
              )}
            </div>
          </div>

          {/* Searchable Mandal / Town Selector (no invented village polygon boundaries) */}
          {subdistricts.length > 0 && (
            <section className="mt-6 rounded-lg border border-[#e5e2dc] bg-white p-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-[#4b5563]">
                  {lang === "te"
                    ? "మండలాలు & పట్టణాలను అన్వేషించండి (LGD శోధన)"
                    : "Explore Mandals & Towns (Searchable LGD Selector)"}
                </h2>
                <div className="relative w-full sm:w-64">
                  <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-[#6b7280]" />
                  <input
                    type="search"
                    value={mandalQuery}
                    onChange={(e) => setMandalQuery(e.target.value)}
                    placeholder={lang === "te" ? "మండలాలను ఫిల్టర్ చేయండి..." : "Filter mandals..."}
                    className="w-full rounded-md border border-[#d6d2c9] pl-8 pr-2.5 py-1.5 text-xs focus:border-[#1e3a5f] focus:outline-none"
                  />
                </div>
              </div>
              <div className="mt-3 flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => setSelectedMandal(null)}
                  className={`rounded-full border px-3 py-1 text-xs font-medium ${
                    selectedMandal === null
                      ? "border-[#1e3a5f] bg-[#1e3a5f] text-white"
                      : "border-[#d6d2c9] bg-[#faf9f6] text-[#374151]"
                  }`}
                >
                  {lang === "te" ? `అన్నీ (${district.name_te || district.name})` : `All ${district.name}`}
                </button>
                {filteredMandals.map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    onClick={() => setSelectedMandal(m.id)}
                    className={`rounded-full border px-3 py-1 text-xs font-medium ${
                      selectedMandal === m.id
                        ? "border-[#1e3a5f] bg-[#1e3a5f] text-white"
                        : "border-[#d6d2c9] bg-white text-[#374151] hover:bg-[#f3f1ec]"
                    }`}
                  >
                    {lang === "te" ? m.name_te || m.name : m.name}
                    {m.lgd_code ? ` (${m.lgd_code})` : ""}
                  </button>
                ))}
              </div>
            </section>
          )}

          {/* District Articles */}
          {articles.length === 0 ? (
            <div className="mt-8 rounded-lg border border-[#e5e2dc] bg-white p-10 text-center">
              <p className="editorial-headline text-xl font-semibold text-[#111827]">
                No published articles for this selection yet
              </p>
              <p className="mt-2 text-sm text-[#4b5563]">
                Try clearing the mandal filter or connecting live feeds via the Editorial Dashboard.
              </p>
            </div>
          ) : (
            <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
              {articles.map((a) => (
                <NewsCard key={a.id} article={a} />
              ))}
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}
