"use client";

import { useEffect, useState } from "react";
import { AlertCircle, MapPin, Shield } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import type { LocalIssue, LocationDetail } from "@/lib/types";

export default function IssuesPage() {
  const { user } = useAuth();
  const { lang } = useI18n();
  const [issues, setIssues] = useState<LocalIssue[]>([]);
  const [districts, setDistricts] = useState<LocationDetail[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("roads");
  const [locationId, setLocationId] = useState<number | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<LocalIssue[]>("/issues").then(setIssues);
    apiFetch<LocationDetail[]>("/locations/states/andhra-pradesh/districts").then((list) => {
      setDistricts(list);
      const ctr = list.find((d) => d.slug === "chittoor");
      if (ctr) setLocationId(ctr.id);
    });
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !locationId) return;
    setNotice(null);
    setError(null);
    try {
      await apiFetch("/issues", {
        method: "POST",
        auth: true,
        body: JSON.stringify({ location_id: locationId, category, title, description }),
      });
      setTitle("");
      setDescription("");
      setNotice("Submitted to moderation queue. Resident reports are reviewed before publication to protect privacy.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit issue.");
    }
  };

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-8">
      <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">Civic Intelligence</p>
      <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
        Local Issues Tracker
      </h1>
      <p className="mt-2 text-sm text-[#4b5563]">
        Public-interest reports covering roads, water supply, electricity, transport, and waste. Do not name private individuals or submit unverified accusations.
      </p>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-7 space-y-4">
          <h2 className="text-sm font-semibold text-[#111827]">Active Moderated Issues ({issues.length})</h2>
          {issues.map((item) => (
            <div key={item.id} className="rounded-lg border border-[#e5e2dc] bg-white p-5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-semibold uppercase text-[#b45309]">{item.category}</span>
                  <span className="inline-flex items-center gap-1 text-[#4b5563]">
                    <MapPin className="h-3 w-3" />
                    {lang === "te" ? item.location_name_te || item.location_name : item.location_name}
                  </span>
                </div>
                <span className="rounded-full bg-[#f3f1ec] px-2.5 py-0.5 font-medium capitalize text-[#1e3a5f]">
                  {item.status.replace("_", " ")}
                </span>
              </div>
              <h3 className="mt-2 editorial-headline text-lg font-semibold text-[#111827]">{item.title}</h3>
              <p className="mt-1 text-sm text-[#4b5563]">{item.description}</p>
            </div>
          ))}
        </div>

        <div className="lg:col-span-5">
          <div className="rounded-xl border border-[#e5e2dc] bg-white p-6">
            <h2 className="font-semibold text-[#111827] flex items-center gap-2">
              <Shield className="h-4 w-4 text-[#1e3a5f]" /> Report a Civic Issue
            </h2>
            {!user ? (
              <p className="mt-3 text-sm text-[#4b5563]">Sign in to submit a moderated public-interest issue.</p>
            ) : (
              <form onSubmit={handleSubmit} className="mt-4 space-y-4">
                {notice && <p className="rounded border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-800">{notice}</p>}
                {error && <p className="rounded border border-rose-200 bg-rose-50 p-2.5 text-xs text-rose-800">{error}</p>}
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-medium text-[#374151]">District</label>
                    <select
                      value={locationId ?? ""}
                      onChange={(e) => setLocationId(Number(e.target.value))}
                      className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-2.5 py-2 text-xs"
                    >
                      {districts.map((d) => (
                        <option key={d.id} value={d.id}>{d.name}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-[#374151]">Category</label>
                    <select
                      value={category}
                      onChange={(e) => setCategory(e.target.value)}
                      className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-2.5 py-2 text-xs"
                    >
                      <option value="roads">Roads</option>
                      <option value="water">Water supply</option>
                      <option value="electricity">Electricity</option>
                      <option value="transport">Public transport</option>
                      <option value="waste">Waste management</option>
                      <option value="other">Other</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="text-xs font-medium text-[#374151]">Title</label>
                  <input
                    required
                    minLength={5}
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Concise description of the civic issue"
                    className="mt-1 w-full rounded-md border border-[#d6d2c9] px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="text-xs font-medium text-[#374151]">Details</label>
                  <textarea
                    required
                    minLength={15}
                    rows={3}
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Location landmark and issue details (no personal accusations)"
                    className="mt-1 w-full rounded-md border border-[#d6d2c9] px-3 py-2 text-sm"
                  />
                </div>
                <button
                  type="submit"
                  className="w-full rounded-md bg-[#1e3a5f] py-2 text-sm font-semibold text-white hover:bg-[#152b47]"
                >
                  Submit for Moderation
                </button>
              </form>
            )}
            <p className="mt-4 flex items-start gap-1.5 text-[11px] text-[#6b7280]">
              <AlertCircle className="h-3.5 w-3.5 shrink-0 mt-0.5" />
              All user submissions enter a moderation queue before public visibility.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
