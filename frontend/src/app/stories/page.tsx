"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Clock, Check, Plus, MapPin } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import type { StorySummary, StoryTimeline } from "@/lib/types";

function StoriesContent() {
  const searchParams = useSearchParams();
  const targetStoryId = Number(searchParams.get("story") || 0) || null;
  const { user } = useAuth();
  const { lang, t } = useI18n();
  const [stories, setStories] = useState<StorySummary[]>([]);
  const [expanded, setExpanded] = useState<Record<number, StoryTimeline>>({});
  const [loading, setLoading] = useState(true);

  const loadStories = () => {
    setLoading(true);
    apiFetch<StorySummary[]>("/stories")
      .then((list) => {
        setStories(list);
        const autoId = targetStoryId && list.some((s) => s.id === targetStoryId) ? targetStoryId : list[0]?.id;
        if (autoId) {
          apiFetch<StoryTimeline>(`/stories/${autoId}?lang=${lang}`).then((tl) =>
            setExpanded((prev) => ({ ...prev, [tl.id]: tl }))
          );
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadStories();
  }, [lang, user, targetStoryId]);

  const toggleFollow = async (story: StorySummary) => {
    if (!user) return;
    if (story.is_followed) {
      await apiFetch(`/stories/${story.id}/follow`, { method: "DELETE", auth: true });
    } else {
      await apiFetch(`/stories/${story.id}/follow`, { method: "POST", auth: true });
    }
    setStories((prev) => prev.map((s) => (s.id === story.id ? { ...s, is_followed: !s.is_followed } : s)));
  };

  const loadTimeline = async (storyId: number) => {
    if (expanded[storyId]) return;
    const tl = await apiFetch<StoryTimeline>(`/stories/${storyId}?lang=${lang}`);
    setExpanded((prev) => ({ ...prev, [storyId]: tl }));
  };

  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-8">
      <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">One Story, One Timeline</p>
      <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">
        {lang === "te" ? "కథన కాలక్రమాలు" : "Tracked Story Timelines"}
      </h1>
      <p className="mt-2 text-sm text-[#4b5563]">
        Multi-publisher events grouped chronologically, separating new developments from repeated coverage.
      </p>

      {loading ? (
        <div className="mt-8 h-52 animate-pulse rounded-lg bg-white border border-[#e5e2dc]" />
      ) : stories.length === 0 ? (
        <p className="mt-8 text-sm text-[#4b5563]">No tracked story timelines yet.</p>
      ) : (
        <div className="mt-8 space-y-6">
          {stories.map((story) => {
            const tl = expanded[story.id];
            return (
              <div key={story.id} className="rounded-xl border border-[#e5e2dc] bg-white p-6 shadow-sm">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <span className="font-semibold uppercase text-[#b45309]">{story.status}</span>
                      {story.primary_location && (
                        <span className="inline-flex items-center gap-1 text-[#4b5563]">
                          <MapPin className="h-3 w-3" />
                          {lang === "te" ? story.primary_location.name_te || story.primary_location.name : story.primary_location.name}
                        </span>
                      )}
                      {story.is_demo && (
                        <span className="rounded bg-amber-50 border border-amber-200 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                          {t("demo_badge")}
                        </span>
                      )}
                    </div>
                    <h2 className="mt-2 editorial-headline text-2xl font-semibold text-[#111827]">
                      {lang === "te" ? story.title_te || story.title : story.title}
                    </h2>
                    <p className="mt-1.5 text-sm text-[#4b5563]">
                      {lang === "te" ? story.summary_te || story.summary : story.summary}
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {user && (
                      <button
                        type="button"
                        onClick={() => toggleFollow(story)}
                        className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold ${
                          story.is_followed
                            ? "border border-[#1e3a5f] bg-[#1e3a5f]/10 text-[#1e3a5f]"
                            : "bg-[#1e3a5f] text-white hover:bg-[#152b47]"
                        }`}
                      >
                        {story.is_followed ? <Check className="h-3.5 w-3.5" /> : <Plus className="h-3.5 w-3.5" />}
                        {story.is_followed ? "Following" : "Follow Story"}
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => loadTimeline(story.id)}
                      className="rounded-md border border-[#d6d2c9] px-3 py-1.5 text-xs font-medium text-[#111827] hover:bg-[#f3f1ec]"
                    >
                      {tl ? `${tl.updates.length} updates` : "Open timeline"}
                    </button>
                  </div>
                </div>

                {tl && tl.updates.length > 0 && (
                  <ol className="mt-6 border-l-2 border-[#e5e2dc] pl-5 space-y-5">
                    {tl.updates.map((u) => (
                      <li key={u.id} className="relative">
                        <span className="absolute -left-[27px] top-1 h-3 w-3 rounded-full bg-[#1e3a5f] ring-4 ring-white" />
                        <div className="flex flex-wrap items-center gap-2 text-xs text-[#6b7280]">
                          <Clock className="h-3 w-3" />
                          <span>{new Date(u.occurred_at).toLocaleDateString()}</span>
                          <span className="rounded bg-[#f3f1ec] px-1.5 py-0.5 text-[10px] font-semibold uppercase text-[#1e3a5f]">
                            {u.update_type.replace("_", " ")}
                          </span>
                          <span>• {u.source_name}</span>
                        </div>
                        <h3 className="mt-1 text-sm font-semibold text-[#111827]">
                          {lang === "te" ? u.title_te || u.title : u.title}
                        </h3>
                        <p className="mt-0.5 text-xs text-[#4b5563]">
                          {lang === "te" ? u.details_te || u.details : u.details}
                        </p>
                      </li>
                    ))}
                  </ol>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default function StoriesPage() {
  return (
    <Suspense fallback={<div className="mx-auto max-w-5xl px-4 py-12 text-sm text-[#6b7280]">Loading timelines...</div>}>
      <StoriesContent />
    </Suspense>
  );
}
