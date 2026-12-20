"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import type { LocationDetail } from "@/lib/types";

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const { setLang } = useI18n();
  const [districts, setDistricts] = useState<LocationDetail[]>([]);
  const [fullName, setFullName] = useState("");
  const [language, setLanguage] = useState<"en" | "te">("en");
  const [districtId, setDistrictId] = useState<number | null>(null);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<LocationDetail[]>("/locations/states/andhra-pradesh/districts").then(setDistricts);
  }, []);

  useEffect(() => {
    if (user) {
      setFullName(user.full_name);
      setLanguage(user.preferences?.preferred_language || "en");
      setDistrictId(user.preferences?.home_district_id || null);
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg(null);
    await apiFetch("/users/me", { method: "PATCH", auth: true, body: JSON.stringify({ full_name: fullName }) });
    await apiFetch("/users/preferences", {
      method: "PATCH",
      auth: true,
      body: JSON.stringify({ preferred_language: language, home_district_id: districtId }),
    });
    setLang(language);
    await refreshUser();
    setSavedMsg("Settings saved.");
  };

  if (!user) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center">
        <p className="text-sm text-[#4b5563]">Please sign in to manage your settings.</p>
        <Link href="/login" className="mt-4 inline-block rounded-md bg-[#1e3a5f] px-4 py-2 text-sm text-white">Sign in</Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <div className="flex items-center justify-between pb-4 border-b border-[#e5e2dc]">
        <h1 className="editorial-headline text-3xl font-semibold text-[#111827]">Account Settings</h1>
        <Link href="/settings/notifications" className="text-xs font-semibold text-[#1e3a5f] underline">
          Notification Controls →
        </Link>
      </div>
      <form onSubmit={handleSave} className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6 space-y-5">
        {savedMsg && <p className="rounded border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-800">{savedMsg}</p>}
        <div>
          <label className="text-sm font-medium text-[#111827]">Full name</label>
          <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="mt-1 w-full rounded-md border border-[#d6d2c9] px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="text-sm font-medium text-[#111827]">Preferred language</label>
          <select value={language} onChange={(e) => setLanguage(e.target.value as "en" | "te")} className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm">
            <option value="en">English</option>
            <option value="te">తెలుగు (Telugu)</option>
          </select>
        </div>
        <div>
          <label className="text-sm font-medium text-[#111827]">Home District (Andhra Pradesh)</label>
          <select value={districtId ?? ""} onChange={(e) => setDistrictId(Number(e.target.value) || null)} className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm">
            <option value="">Select district...</option>
            {districts.map((d) => (
              <option key={d.id} value={d.id}>{d.name} (LGD {d.lgd_code})</option>
            ))}
          </select>
        </div>
        <button type="submit" className="rounded-md bg-[#1e3a5f] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#152b47]">
          Save changes
        </button>
      </form>
    </div>
  );
}
