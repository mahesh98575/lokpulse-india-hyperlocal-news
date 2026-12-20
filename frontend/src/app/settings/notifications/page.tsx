"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function NotificationSettingsPage() {
  const { user, refreshUser } = useAuth();
  const [dailyDigest, setDailyDigest] = useState(false);
  const [digestTime, setDigestTime] = useState("08:00");
  const [breaking, setBreaking] = useState(false);
  const [storyUpdates, setStoryUpdates] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    if (user?.preferences) {
      setDailyDigest(user.preferences.daily_digest_enabled);
      setDigestTime(user.preferences.daily_digest_time || "08:00");
      setBreaking(user.preferences.breaking_alerts_enabled);
      setStoryUpdates(user.preferences.followed_story_alerts_enabled);
    }
  }, [user]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/users/preferences", {
      method: "PATCH",
      auth: true,
      body: JSON.stringify({
        daily_digest_enabled: dailyDigest,
        daily_digest_time: digestTime,
        breaking_alerts_enabled: breaking,
        followed_story_alerts_enabled: storyUpdates,
      }),
    });
    await refreshUser();
    setMsg("Notification preferences updated.");
  };

  if (!user) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center">
        <Link href="/login" className="text-sm font-semibold text-[#1e3a5f] underline">Sign in to manage notifications</Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <Link href="/settings" className="text-xs text-[#4b5563] hover:text-[#1e3a5f]">← Back to settings</Link>
      <h1 className="mt-2 editorial-headline text-3xl font-semibold text-[#111827]">Notification Controls</h1>
      <p className="mt-2 text-sm text-[#4b5563]">
        We never send an email for every article. All alerts are strictly opt-in.
      </p>

      <form onSubmit={save} className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6 space-y-5">
        {msg && <p className="rounded border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-800">{msg}</p>}

        <label className="flex items-start gap-3">
          <input type="checkbox" checked={dailyDigest} onChange={(e) => setDailyDigest(e.target.checked)} className="mt-1" />
          <div>
            <p className="text-sm font-semibold text-[#111827]">Daily District Email Digest</p>
            <p className="text-xs text-[#6b7280]">At most one summary email per day at your chosen time (IST).</p>
            {dailyDigest && (
              <input type="time" value={digestTime} onChange={(e) => setDigestTime(e.target.value)} className="mt-2 rounded border border-[#d6d2c9] px-2 py-1 text-xs" />
            )}
          </div>
        </label>

        <label className="flex items-start gap-3">
          <input type="checkbox" checked={breaking} onChange={(e) => setBreaking(e.target.checked)} className="mt-1" />
          <div>
            <p className="text-sm font-semibold text-[#111827]">Breaking Local Alerts (Opt-in)</p>
            <p className="text-xs text-[#6b7280]">Only sent for editor-approved high-impact public safety or district events.</p>
          </div>
        </label>

        <label className="flex items-start gap-3">
          <input type="checkbox" checked={storyUpdates} onChange={(e) => setStoryUpdates(e.target.checked)} className="mt-1" />
          <div>
            <p className="text-sm font-semibold text-[#111827]">Followed Story Updates</p>
            <p className="text-xs text-[#6b7280]">Notify when a story timeline you explicitly follow receives a verified update.</p>
          </div>
        </label>

        <button type="submit" className="rounded-md bg-[#1e3a5f] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#152b47]">
          Save preferences
        </button>
      </form>
    </div>
  );
}
