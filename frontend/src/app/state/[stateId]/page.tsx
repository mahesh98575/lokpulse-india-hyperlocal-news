"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft, ArrowRight, MapPin, Search } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import type { LocationDetail } from "@/lib/types";
import { InteractiveMap } from "@/components/InteractiveMap";

export default function StateExplorerPage() {
  const params = useParams<{ stateId: string }>();
  const router = useRouter();
  const { lang } = useI18n();
  const [districts, setDistricts] = useState<LocationDetail[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    apiFetch<LocationDetail[]>(`/locations/states/${params.stateId}/districts`)
      .then(setDistricts)
      .catch((err) => setError(err instanceof Error ? err.message : "State not found."))
      .finally(() => setLoading(false));
  }, [params.stateId]);

  const filtered = query.trim()
    ? districts.filter(
        (d) =>
          d.name.toLowerCase().includes(query.toLowerCase()) ||
          (d.name_te && d.name_te.includes(query)) ||
          (d.lgd_code && d.lgd_code.includes(query))
      )
    : districts;

  const center: [number, number] =
    districts.length > 0 && districts[0].latitude && districts[0].longitude
      ? [districts[0].latitude, districts[0].longitude]
      : [15.9129, 79.74];

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <Link href="/map" className="inline-flex items-center gap-1.5 text-xs font-medium text-[#4b5563] hover:text-[#1e3a5f]">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to India map
      </Link>

      <div className="mt-3 flex flex-col md:flex-row md:items-end justify-between gap-4 pb-6 border-b border-[#e5e2dc]">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">State Exploration</p>
          <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
            {String(params.stateId)
              .replace(/-/g, " ")
              .replace(/\b\w/g, (ch) => ch.toUpperCase())}
          </h1>
        </div>
        <div className="relative w-full md:w-72">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#6b7280]" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search districts in this state..."
            className="w-full rounded-md border border-[#d6d2c9] bg-white pl-9 pr-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
          />
        </div>
      </div>

      {error ? (
        <div className="mt-6 rounded-lg border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">{error}</div>
      ) : loading ? (
        <div className="mt-8 h-64 animate-pulse rounded-lg bg-white border border-[#e5e2dc]" />
      ) : districts.length === 0 ? (
        <div className="mt-8 rounded-lg border border-[#e5e2dc] bg-white p-10 text-center">
          <p className="editorial-headline text-xl font-semibold text-[#111827]">Districts not yet seeded for this state</p>
          <p className="mt-2 text-sm text-[#4b5563]">
            Our canonical LGD database supports all Indian states without schema changes. Currently, Andhra Pradesh (Chittoor, Tirupati, Annamayya) is loaded for initial rollout.
          </p>
          <Link href="/state/andhra-pradesh" className="mt-4 inline-block rounded-md bg-[#1e3a5f] px-4 py-2 text-xs font-semibold text-white">
            Explore Andhra Pradesh
          </Link>
        </div>
      ) : (
        <div className="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-8">
            <InteractiveMap
              locations={filtered}
              center={center}
              zoom={7}
              lang={lang}
              onSelect={(d) => router.push(`/district/${d.slug}`)}
            />
          </div>
          <div className="lg:col-span-4 rounded-lg border border-[#e5e2dc] bg-white p-5">
            <h2 className="text-sm font-semibold text-[#111827]">Districts ({filtered.length})</h2>
            <div className="mt-3 divide-y divide-[#efede8] max-h-[420px] overflow-y-auto">
              {filtered.map((d) => (
                <Link
                  key={d.id}
                  href={`/district/${d.slug}`}
                  className="flex items-center justify-between py-3 px-2 rounded hover:bg-[#faf9f6] group"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <MapPin className={`h-3.5 w-3.5 ${d.is_launch_region ? "text-[#b45309]" : "text-[#6b7280]"}`} />
                      <span className="text-sm font-medium text-[#111827] group-hover:text-[#1e3a5f]">
                        {lang === "te" ? d.name_te || d.name : d.name}
                      </span>
                      {d.is_launch_region && (
                        <span className="rounded bg-amber-50 border border-amber-200 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                          Launch
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-[#6b7280] pl-5">
                      LGD {d.lgd_code} • {d.article_count} articles • {d.child_count} mandals
                    </p>
                  </div>
                  <ArrowRight className="h-4 w-4 text-[#9ca3af] group-hover:text-[#1e3a5f]" />
                </Link>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
