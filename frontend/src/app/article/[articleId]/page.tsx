"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import {
  ArrowLeft,
  ExternalLink,
  Volume2,
  ShieldCheck,
  History,
  MessageSquare,
  MapPin,
  Clock,
  CheckCircle2,
  HelpCircle,
  AlertCircle,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { getCategoryLabel } from "@/lib/config";
import type { ArticleDetail, VerificationReport } from "@/lib/types";
import { VerificationBadge } from "@/components/VerificationBadge";
import { NewsCard } from "@/components/NewsCard";

export default function ArticleDetailPage() {
  const params = useParams<{ articleId: string }>();
  const { lang, t } = useI18n();

  const [article, setArticle] = useState<ArticleDetail | null>(null);
  const [report, setReport] = useState<VerificationReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Ask This News state
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<{ answer: string; note: string; grounded: boolean } | null>(null);
  const [asking, setAsking] = useState(false);

  // Audio Read-Aloud state
  const [audioMsg, setAudioMsg] = useState<string | null>(null);
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      apiFetch<ArticleDetail>(`/news/${params.articleId}?lang=${lang}`),
      apiFetch<VerificationReport>(`/news/${params.articleId}/verification`),
    ])
      .then(([art, rep]) => {
        setArticle(art);
        setReport(rep);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Article not found."))
      .finally(() => setLoading(false));

    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [params.articleId, lang]);

  const handleListen = async () => {
    if (!article) return;
    setAudioMsg(null);
    try {
      const res = await apiFetch<{ status: string; public_url?: string | null; message?: string }>(
        `/news/${article.id}/audio`,
        { method: "POST", body: JSON.stringify({ language: lang }) }
      );
      if (res.status === "ready" && res.public_url) {
        const audio = new Audio(res.public_url);
        audio.play();
        setAudioMsg("Playing cached audio asset.");
        return;
      }
      // Honest browser Web Speech API fallback when server TTS is not configured
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        if (speaking) {
          setSpeaking(false);
          return;
        }
        const utter = new SpeechSynthesisUtterance(`${article.headline}. ${article.summary}`);
        utter.lang = lang === "te" ? "te-IN" : "en-IN";
        utter.onend = () => setSpeaking(false);
        setSpeaking(true);
        window.speechSynthesis.speak(utter);
        setAudioMsg("Using browser speech synthesis (configure TTS_PROVIDER in .env for cached server MP3 audio).");
      } else {
        setAudioMsg(res.message || "Audio TTS not configured on server.");
      }
    } catch {
      setAudioMsg("Could not initiate audio playback.");
    }
  };

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!article || !question.trim()) return;
    setAsking(true);
    try {
      const res = await apiFetch<{ answer: string; note: string; grounded: boolean }>(
        `/news/${article.id}/ask`,
        { method: "POST", body: JSON.stringify({ question, language: lang }) }
      );
      setAnswer(res);
    } finally {
      setAsking(false);
    }
  };

  if (loading) {
    return <div className="mx-auto max-w-4xl px-4 py-12"><div className="h-72 animate-pulse rounded-lg bg-white border border-[#e5e2dc]" /></div>;
  }
  if (error || !article) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-12">
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">{error || "Article not found."}</div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-8">
      <Link href="/feed" className="inline-flex items-center gap-1.5 text-xs font-medium text-[#4b5563] hover:text-[#1e3a5f]">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to feed
      </Link>

      <article className="mt-4 rounded-xl border border-[#e5e2dc] bg-white p-6 sm:p-8 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2.5">
            <span className="font-semibold uppercase tracking-wider text-[#b45309]">
              {getCategoryLabel(article.category, lang)}
            </span>
            {article.primary_location && (
              <span className="inline-flex items-center gap-1 text-[#4b5563]">
                <MapPin className="h-3.5 w-3.5" />
                {lang === "te" ? article.primary_location.name_te || article.primary_location.name : article.primary_location.name}
                {article.primary_location.lgd_code ? ` (LGD ${article.primary_location.lgd_code})` : ""}
              </span>
            )}
            <span className="inline-flex items-center gap-1 text-[#6b7280]">
              <Clock className="h-3.5 w-3.5" />
              {new Date(article.published_at).toLocaleString()}
            </span>
          </div>
          {article.is_demo && (
            <span className="rounded bg-amber-50 border border-amber-200 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
              {t("demo_badge")}
            </span>
          )}
        </div>

        <h1 className="mt-4 editorial-headline text-3xl sm:text-4xl font-semibold leading-tight text-[#111827]">
          {article.headline}
        </h1>

        <div className="mt-4 flex flex-wrap items-center gap-3 pb-5 border-b border-[#efede8]">
          <VerificationBadge status={article.verification_status} lang={lang} />
          <span className="text-xs text-[#4b5563]">Source: <strong>{article.publisher_name}</strong></span>
          <div className="ml-auto flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleListen}
              className="inline-flex items-center gap-1.5 rounded-md border border-[#d6d2c9] bg-[#faf9f6] px-3 py-1.5 text-xs font-medium text-[#111827] hover:bg-[#efede8]"
            >
              <Volume2 className="h-3.5 w-3.5 text-[#1e3a5f]" />
              {speaking ? "Stop" : t("listen")}
            </button>
            <a
              href={article.original_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 rounded-md bg-[#1e3a5f] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#152b47]"
            >
              <span>{t("read_original")}</span>
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        </div>

        {audioMsg && (
          <p className="mt-3 text-xs text-[#4b5563] bg-[#f8f7f3] rounded px-3 py-2">{audioMsg}</p>
        )}

        <div className="mt-6 text-base leading-relaxed text-[#1f2937]">
          <p>{article.summary}</p>
          <p className="mt-4 text-xs text-[#6b7280]">
            Copyright notice: Full copyrighted article text is never copied. Review the original publisher link above for complete reporting.
          </p>
        </div>

        {article.event_id && (
          <div className="mt-5 rounded-lg border border-[#1e3a5f]/20 bg-[#1e3a5f]/5 px-4 py-3 flex items-center justify-between gap-4">
            <span className="text-xs font-medium text-[#1e3a5f]">
              Part of a developing story timeline (&ldquo;One Story, One Timeline&rdquo;)
            </span>
            <Link href={`/stories?story=${article.event_id}`} className="text-xs font-semibold text-[#1e3a5f] underline">
              View timeline
            </Link>
          </div>
        )}
      </article>

      {/* How Does This Affect Me? */}
      <section className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6">
        <h2 className="editorial-headline text-xl font-semibold text-[#111827]">{t("impact_title")}</h2>
        <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div className="rounded-lg border border-emerald-200 bg-emerald-50/50 p-4">
            <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Confirmed Local Impact</p>
            <p className="mt-1.5 text-[#1f2937] text-xs leading-relaxed">
              {article.impact_summary_json?.confirmed_local_impact || "No confirmed district-level impact recorded yet."}
            </p>
          </div>
          <div className="rounded-lg border border-amber-200 bg-amber-50/50 p-4">
            <p className="text-xs font-semibold uppercase tracking-wide text-amber-800">Potential Impact</p>
            <p className="mt-1.5 text-[#1f2937] text-xs leading-relaxed">
              {article.impact_summary_json?.potential_impact || "Pending further reporting."}
            </p>
          </div>
          <div className="rounded-lg border border-stone-200 bg-stone-50 p-4">
            <p className="text-xs font-semibold uppercase tracking-wide text-stone-700">Unknown / Unconfirmed</p>
            <p className="mt-1.5 text-[#1f2937] text-xs leading-relaxed">
              {article.impact_summary_json?.unknowns || "Refer to official announcements for updates."}
            </p>
          </div>
        </div>
      </section>

      {/* TrustLayer AI Verification Panel */}
      {report && (
        <section className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="editorial-headline text-xl font-semibold text-[#111827] flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#1e3a5f]" />
              {t("trustlayer_title")}
            </h2>
            <div className="text-xs text-[#6b7280] flex flex-wrap items-center gap-3">
              <span>
                Independent sources tracked: <strong>{report.independent_source_count}</strong>
              </span>
              {report.verified_at && (
                <span>Checked: {new Date(report.verified_at).toLocaleString()}</span>
              )}
            </div>
          </div>
          <p className="mt-2 text-xs text-[#4b5563]">{report.methodology_note}</p>

          {report.claims.length > 0 && (
            <div className="mt-4 space-y-2.5">
              {report.claims.map((c) => {
                const Icon = c.claim_status === "confirmed" ? CheckCircle2 : c.claim_status === "disputed" ? AlertCircle : HelpCircle;
                const tone =
                  c.claim_status === "confirmed"
                    ? "text-emerald-700"
                    : c.claim_status === "disputed"
                    ? "text-orange-700"
                    : "text-stone-600";
                return (
                  <div key={c.id} className="rounded-md border border-[#efede8] bg-[#faf9f6] p-3 text-xs">
                    <div className="flex items-start gap-2">
                      <Icon className={`h-4 w-4 shrink-0 mt-0.5 ${tone}`} />
                      <div>
                        <p className="font-medium text-[#111827]">{c.claim_text}</p>
                        <p className="mt-0.5 text-[#6b7280]">
                          Status: <strong className="capitalize">{c.claim_status.replace("_", " ")}</strong>
                          {c.notes ? ` — ${c.notes}` : ""}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {report.evidence.length > 0 && (
            <div className="mt-4 pt-4 border-t border-[#efede8]">
              <h3 className="text-xs font-semibold uppercase tracking-wide text-[#4b5563]">Supporting &amp; Contrasting Evidence</h3>
              <ul className="mt-2 space-y-2">
                {report.evidence.map((ev) => (
                  <li key={ev.id} className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#374151] bg-[#faf9f6] rounded px-3 py-2 border border-[#efede8]">
                    <div>
                      <span className="font-semibold capitalize text-[#1e3a5f]">[{ev.stance}]</span>{" "}
                      <span>{ev.source_name}</span>
                      {ev.is_official && <span className="ml-1.5 rounded bg-emerald-50 border border-emerald-200 px-1 text-[10px] font-semibold text-emerald-800">Official</span>}
                      <p className="text-[#6b7280] mt-0.5">{ev.excerpt}</p>
                    </div>
                    {ev.source_url && (
                      <a href={ev.source_url} target="_blank" rel="noopener noreferrer" className="text-[#1e3a5f] underline shrink-0">
                        Source ↗
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {report.conflicting_info && (
            <p className="mt-4 rounded border border-orange-200 bg-orange-50 px-3 py-2 text-xs text-orange-900">
              <strong>Conflicting information:</strong> {report.conflicting_info}
            </p>
          )}

          {report.unresolved_questions && (
            <p className="mt-4 text-xs text-[#6b7280]">
              <strong>Unresolved:</strong> {report.unresolved_questions}
            </p>
          )}
        </section>
      )}

      {/* Ask This News */}
      <section className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6">
        <h2 className="editorial-headline text-xl font-semibold text-[#111827] flex items-center gap-2">
          <MessageSquare className="h-5 w-5 text-[#1e3a5f]" />
          {t("ask_title")}
        </h2>
        <p className="mt-1 text-xs text-[#4b5563]">
          Answers are strictly grounded in this article&apos;s stored summary and supporting evidence.
        </p>
        <form onSubmit={handleAsk} className="mt-4 flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. Which wards or mandals are affected?"
            className="flex-1 rounded-md border border-[#d6d2c9] px-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none"
          />
          <button
            type="submit"
            disabled={asking}
            className="rounded-md bg-[#1e3a5f] px-4 py-2 text-sm font-semibold text-white hover:bg-[#152b47] disabled:opacity-60"
          >
            {asking ? "Checking..." : "Ask"}
          </button>
        </form>
        {answer && (
          <div className="mt-4 rounded-lg border border-[#e5e2dc] bg-[#faf9f6] p-4 text-sm">
            <p className="text-[#111827]">{answer.answer}</p>
            <p className="mt-2 text-[11px] text-[#6b7280]">{answer.note}</p>
          </div>
        )}
      </section>

      {/* Immutable Correction History */}
      {article.corrections.length > 0 && (
        <section className="mt-6 rounded-xl border border-[#e5e2dc] bg-white p-6">
          <h2 className="editorial-headline text-xl font-semibold text-[#111827] flex items-center gap-2">
            <History className="h-5 w-5 text-[#1e3a5f]" />
            Correction &amp; Update History
          </h2>
          <div className="mt-3 space-y-3">
            {article.corrections.map((cor) => (
              <div key={cor.id} className="rounded-md border border-[#efede8] bg-[#faf9f6] p-3 text-xs">
                <p className="font-semibold text-[#111827] capitalize">Updated: {cor.field_changed}</p>
                <p className="mt-1 text-[#4b5563]">Reason: {cor.reason}</p>
                {cor.previous_value && (
                  <p className="mt-1 text-[#6b7280] italic">Previous: {cor.previous_value}</p>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Related Regional News (Inline non-intrusive card) */}
      {article.related_regional_articles.length > 0 && (
        <section className="mt-8">
          <h2 className="editorial-headline text-xl font-semibold text-[#111827]">
            Related development in another district
          </h2>
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
            {article.related_regional_articles.map((rel) => (
              <NewsCard key={rel.id} article={rel} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
