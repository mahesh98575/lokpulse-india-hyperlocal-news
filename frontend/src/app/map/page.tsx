"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Search, MapPin, ArrowRight } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import type { LocationBrief, LocationDetail } from "@/lib/types";
import { InteractiveMap } from "@/components/InteractiveMap";

export default function MapExplorerPage() {
  const router = useRouter();
  const { lang } = useI18n();
  const [states, setStates] = useState<LocationDetail[]>([]);
  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState<LocationBrief[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<LocationDetail[]>("/locations/states")
      .then(setStates)
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!query.trim()) {
      setSearchResults([]);
      return;
    }
    const timer = setTimeout(() => {
      apiFetch<LocationBrief[]>(`/locations/search?q=${encodeURIComponent(query)}&level=state`)
        .then(setSearchResults)
        .catch(() => setSearchResults([]));
    }, 200);
    return () => clearTimeout(timer);
  }, [query]);

  const displayed = query.trim()
    ? states.filter((s) => searchResults.some((r) => r.id === s.id) || s.name.toLowerCase().includes(query.toLowerCase()))
    : states;

  const handleSelectState = (loc: LocationDetail) => {
    router.push(`/state/${loc.slug}`);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 pb-6 border-b border-[#e5e2dc]">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">
            India → State → District → Mandal
          </p>
          <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
            {lang === "te" ? "భారతదేశ మ్యాప్ అన్వేషణ" : "Interactive India Explorer"}
          </h1>
          <p className="mt-2 text-sm text-[#4b5563]">
            Select a state to view its districts. Andhra Pradesh is our initial launch region with Chittoor, Tirupati, and Annamayya.
          </p>
        </div>

        <div className="relative w-full md:w-72">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#6b7280]" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={lang === "te" ? "రాష్ట్రాలను శోధించండి..." : "Search states (India level)..."}
            className="w-full rounded-md border border-[#d6d2c9] bg-white pl-9 pr-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
          />
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8">
          <InteractiveMap
            locations={displayed}
            center={[20.5937, 78.9629]}
            zoom={5}
            lang={lang}
            onSelect={handleSelectState}
          />
        </div>

        <div className="lg:col-span-4 rounded-lg border border-[#e5e2dc] bg-white p-5">
          <h2 className="text-sm font-semibold text-[#111827]">
            {lang === "te" ? "రాష్ట్రాలు (LGD కోడ్‌లతో)" : "States & UTs"} ({displayed.length})
          </h2>
          {loading ? (
            <p className="mt-4 text-sm text-[#6b7280]">Loading locations...</p>
          ) : (
            <div className="mt-3 divide-y divide-[#efede8] max-h-[420px] overflow-y-auto">
              {displayed.map((s) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => handleSelectState(s)}
                  className="flex w-full items-center justify-between py-3 text-left hover:bg-[#faf9f6] px-2 rounded transition-colors group"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <MapPin className={`h-3.5 w-3.5 ${s.is_launch_region ? "text-[#b45309]" : "text-[#6b7280]"}`} />
                      <span className="font-medium text-sm text-[#111827] group-hover:text-[#1e3a5f]">
                        {lang === "te" ? s.name_te || s.name : s.name}
                      </span>
                      {s.is_launch_region && (
                        <span className="rounded bg-amber-50 border border-amber-200 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                          Launch
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-[#6b7280] pl-5">
                      LGD {s.lgd_code} • {s.child_count} districts indexed
                    </p>
                  </div>
                  <ArrowRight className="h-4 w-4 text-[#9ca3af] group-hover:text-[#1e3a5f]" />
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
