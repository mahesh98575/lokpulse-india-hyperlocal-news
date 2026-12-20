"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Check, MapPin, ArrowRight } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import { NEWS_CATEGORIES } from "@/lib/config";
import type { LocationDetail } from "@/lib/types";

export default function OnboardingPage() {
  const router = useRouter();
  const { user, loading, refreshUser } = useAuth();
  const { setLang } = useI18n();

  const [preferredLang, setPreferredLang] = useState<"en" | "te">("en");
  const [states, setStates] = useState<LocationDetail[]>([]);
  const [districts, setDistricts] = useState<LocationDetail[]>([]);
  const [subdistricts, setSubdistricts] = useState<LocationDetail[]>([]);

  const [stateId, setStateId] = useState<number | null>(null);
  const [districtId, setDistrictId] = useState<number | null>(null);
  const [subdistrictId, setSubdistrictId] = useState<number | null>(null);
  const [categories, setCategories] = useState<string[]>(["education", "government", "agriculture", "technology"]);
  const [dailyDigest, setDailyDigest] = useState(false);
  const [digestTime, setDigestTime] = useState("08:00");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
    }
  }, [loading, user, router]);

  useEffect(() => {
    apiFetch<LocationDetail[]>("/locations/states").then((list) => {
      setStates(list);
      const ap = list.find((s) => s.slug === "andhra-pradesh");
      if (ap) setStateId(ap.id);
    });
  }, []);

  useEffect(() => {
    if (!stateId) {
      setDistricts([]);
      return;
    }
    apiFetch<LocationDetail[]>(`/locations/states/${stateId}/districts`).then((list) => {
      setDistricts(list);
      const chittoor = list.find((d) => d.slug === "chittoor");
      if (chittoor && !districtId) setDistrictId(chittoor.id);
    });
  }, [stateId]);

  useEffect(() => {
    if (!districtId) {
      setSubdistricts([]);
      return;
    }
    apiFetch<{ subdistricts: LocationDetail[] }>(`/locations/districts/${districtId}`).then((data) => {
      setSubdistricts(data.subdistricts || []);
    });
  }, [districtId]);

  const toggleCategory = (key: string) => {
    setCategories((prev) => (prev.includes(key) ? prev.filter((c) => c !== key) : [...prev, key]));
  };

  const handleComplete = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!stateId || !districtId) {
      setError("Please explicitly select both your home state and home district.");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await apiFetch("/users/preferences", {
        method: "PATCH",
        auth: true,
        body: JSON.stringify({
          preferred_language: preferredLang,
          home_state_id: stateId,
          home_district_id: districtId,
          home_subdistrict_id: subdistrictId,
          preferred_categories: categories,
          daily_digest_enabled: dailyDigest,
          daily_digest_time: digestTime,
          complete_onboarding: true,
        }),
      });
      setLang(preferredLang);
      await refreshUser();
      router.push("/feed");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save preferences.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-12">
      <div className="rounded-xl border border-[#e5e2dc] bg-white p-8 shadow-sm">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#b45309]">
          <MapPin className="h-3.5 w-3.5" />
          <span>Explicit Location Onboarding</span>
        </div>
        <h1 className="mt-2 editorial-headline text-3xl font-semibold text-[#111827]">
          Personalize your local newsroom
        </h1>
        <p className="mt-2 text-sm text-[#4b5563]">
          We never infer your home district from your IP address. Select your preferred language, district, and topics below.
        </p>

        {error && (
          <div className="mt-4 rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
            {error}
          </div>
        )}

        <form onSubmit={handleComplete} className="mt-8 space-y-8">
          {/* 1. Preferred Language */}
          <section>
            <h2 className="text-sm font-semibold text-[#111827]">1. Preferred Reading Language</h2>
            <div className="mt-3 grid grid-cols-2 gap-3 max-w-md">
              {[
                { code: "en" as const, title: "English", sub: "Standard editorial feed" },
                { code: "te" as const, title: "తెలుగు (Telugu)", sub: "తెలుగు శీర్షికలు & UI" },
              ].map((opt) => (
                <button
                  key={opt.code}
                  type="button"
                  id={`onboard-lang-${opt.code}`}
                  onClick={() => setPreferredLang(opt.code)}
                  className={`rounded-lg border p-4 text-left transition-all ${
                    preferredLang === opt.code
                      ? "border-[#1e3a5f] bg-[#1e3a5f]/5 ring-1 ring-[#1e3a5f]"
                      : "border-[#e5e2dc] hover:bg-[#faf9f6]"
                  }`}
                >
                  <p className="font-semibold text-[#111827]">{opt.title}</p>
                  <p className="text-xs text-[#6b7280] mt-0.5">{opt.sub}</p>
                </button>
              ))}
            </div>
          </section>

          {/* 2. Home Location */}
          <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label htmlFor="onboard-state" className="block text-sm font-semibold text-[#111827]">
                2. Home State
              </label>
              <select
                id="onboard-state"
                value={stateId ?? ""}
                onChange={(e) => {
                  setStateId(Number(e.target.value) || null);
                  setDistrictId(null);
                  setSubdistrictId(null);
                }}
                className="mt-2 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm"
              >
                <option value="">Select state...</option>
                {states.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} {s.is_launch_region ? "★" : ""}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="onboard-district" className="block text-sm font-semibold text-[#111827]">
                3. Home District
              </label>
              <select
                id="onboard-district"
                value={districtId ?? ""}
                onChange={(e) => {
                  setDistrictId(Number(e.target.value) || null);
                  setSubdistrictId(null);
                }}
                className="mt-2 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm"
              >
                <option value="">Select district...</option>
                {districts.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name} (LGD {d.lgd_code})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="onboard-subdistrict" className="block text-sm font-semibold text-[#111827]">
                4. Mandal / Town (Optional)
              </label>
              <select
                id="onboard-subdistrict"
                value={subdistrictId ?? ""}
                onChange={(e) => setSubdistrictId(Number(e.target.value) || null)}
                className="mt-2 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm"
              >
                <option value="">All mandals</option>
                {subdistricts.map((sd) => (
                  <option key={sd.id} value={sd.id}>
                    {sd.name} {sd.lgd_code ? `(${sd.lgd_code})` : ""}
                  </option>
                ))}
              </select>
            </div>
          </section>

          {/* 3. Categories */}
          <section>
            <h2 className="text-sm font-semibold text-[#111827]">5. Topics you care about</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {NEWS_CATEGORIES.map((cat) => {
                const selected = categories.includes(cat.key);
                return (
                  <button
                    key={cat.key}
                    type="button"
                    onClick={() => toggleCategory(cat.key)}
                    className={`inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-xs font-medium transition-colors ${
                      selected
                        ? "border-[#1e3a5f] bg-[#1e3a5f] text-white"
                        : "border-[#d6d2c9] bg-white text-[#374151] hover:bg-[#f3f1ec]"
                    }`}
                  >
                    {selected && <Check className="h-3 w-3" />}
                    <span>{preferredLang === "te" ? cat.labelTe : cat.labelEn}</span>
                  </button>
                );
              })}
            </div>
          </section>

          {/* 4. Notification Preferences */}
          <section className="rounded-lg border border-[#e5e2dc] bg-[#faf9f6] p-4">
            <h2 className="text-sm font-semibold text-[#111827]">6. Quiet Notification Defaults</h2>
            <p className="text-xs text-[#6b7280] mt-1">
              We never email you for every article. Choose an optional single daily digest below.
            </p>
            <div className="mt-3 flex flex-wrap items-center gap-4">
              <label className="inline-flex items-center gap-2 text-sm text-[#111827]">
                <input
                  type="checkbox"
                  checked={dailyDigest}
                  onChange={(e) => setDailyDigest(e.target.checked)}
                  className="rounded border-[#d6d2c9]"
                />
                Enable daily district digest (optional)
              </label>
              {dailyDigest && (
                <input
                  type="time"
                  value={digestTime}
                  onChange={(e) => setDigestTime(e.target.value)}
                  className="rounded border border-[#d6d2c9] bg-white px-2 py-1 text-sm"
                />
              )}
            </div>
          </section>

          <button
            type="submit"
            id="onboard-submit-btn"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-md bg-[#1e3a5f] px-6 py-3 text-sm font-semibold text-white hover:bg-[#152b47] disabled:opacity-60"
          >
            <span>{saving ? "Saving preferences..." : "Launch My District Feed"}</span>
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>
      </div>
    </div>
  );
}
