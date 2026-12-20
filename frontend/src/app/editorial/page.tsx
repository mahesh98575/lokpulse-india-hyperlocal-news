"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Shield, RefreshCw, CheckCircle, XCircle } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { ArticleCard, LocalIssue, NewsSource } from "@/lib/types";

interface AuditEntry {
  id: number;
  article_id: number;
  decision: string;
  rationale: string;
  previous_status: string | null;
  new_status: string;
  created_at: string;
}

export default function EditorialDashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const [queue, setQueue] = useState<ArticleCard[]>([]);
  const [pendingIssues, setPendingIssues] = useState<LocalIssue[]>([]);
  const [auditLog, setAuditLog] = useState<AuditEntry[]>([]);
  const [sources, setSources] = useState<NewsSource[]>([]);
  const [providers, setProviders] = useState<Record<string, { provider: string; configured: boolean; detail: string }>>({});
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [busySource, setBusySource] = useState<number | null>(null);

  const isEditor = user && (user.role === "editor" || user.role === "admin");

  const loadData = () => {
    if (!isEditor) return;
    apiFetch<ArticleCard[]>("/editorial/queue", { auth: true }).then(setQueue).catch(() => {});
    apiFetch<LocalIssue[]>("/issues/pending", { auth: true }).then(setPendingIssues).catch(() => {});
    apiFetch<AuditEntry[]>("/editorial/audit-log", { auth: true }).then(setAuditLog).catch(() => {});
    apiFetch<NewsSource[]>("/sources").then(setSources).catch(() => {});
    apiFetch<Record<string, { provider: string; configured: boolean; detail: string }>>("/editorial/providers", { auth: true })
      .then(setProviders)
      .catch(() => {});
  };

  useEffect(() => {
    loadData();
  }, [user]);

  const decide = async (articleId: number, decision: "publish" | "reject") => {
    await apiFetch(`/editorial/articles/${articleId}/decision`, {
      method: "POST",
      auth: true,
      body: JSON.stringify({
        decision,
        rationale: decision === "publish" ? "Reviewed and cleared by editor." : "Rejected after editorial review.",
      }),
    });
    setStatusMsg(`Decision '${decision}' recorded for article #${articleId}.`);
    loadData();
  };

  const moderateIssue = async (issueId: number, newStatus: "open" | "rejected") => {
    await apiFetch(`/issues/${issueId}/moderate?new_status=${newStatus}`, {
      method: "POST",
      auth: true,
    });
    setStatusMsg(`Civic issue #${issueId} marked as '${newStatus}'.`);
    loadData();
  };

  const triggerIngest = async (src: NewsSource) => {
    setBusySource(src.id);
    setStatusMsg(null);
    try {
      const res = await apiFetch<{ status: string; message: string }>(`/sources/${src.id}/ingest`, {
        method: "POST",
        auth: true,
      });
      setStatusMsg(`${src.name}: ${res.status} — ${res.message}`);
      loadData();
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Ingestion failed.");
    } finally {
      setBusySource(null);
    }
  };

  if (!authLoading && !isEditor) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center">
        <Shield className="mx-auto h-8 w-8 text-[#1e3a5f]" />
        <h1 className="mt-4 editorial-headline text-2xl font-semibold">Editorial access required</h1>
        <p className="mt-2 text-sm text-[#4b5563]">Sign in with an editor or admin account to review held stories and manage RSS ingestion.</p>
        <Link href="/login" className="mt-4 inline-block rounded-md bg-[#1e3a5f] px-5 py-2 text-sm text-white">Sign in</Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">Human-in-the-Loop Governance</p>
      <h1 className="mt-1 editorial-headline text-3xl sm:text-4xl font-semibold text-[#111827]">Editorial Dashboard</h1>

      {statusMsg && (
        <div className="mt-4 rounded-lg border border-[#1e3a5f]/20 bg-[#1e3a5f]/5 px-4 py-3 text-sm text-[#1e3a5f]">
          {statusMsg}
        </div>
      )}

      {/* Hold Queue */}
      <section className="mt-8">
        <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">Review Queue ({queue.length})</h2>
        <p className="text-xs text-[#6b7280] mt-1">Sensitive or ambiguously located stories held by deterministic backend rules.</p>
        {queue.length === 0 ? (
          <p className="mt-4 rounded-lg border border-[#e5e2dc] bg-white p-6 text-sm text-[#4b5563]">Queue is clear.</p>
        ) : (
          <div className="mt-4 space-y-4">
            {queue.map((art) => (
              <div key={art.id} className="rounded-lg border border-orange-200 bg-white p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                  <span className="text-[11px] font-semibold uppercase text-orange-800">
                    {art.editorial_status.replace(/_/g, " ")} • {art.category}
                  </span>
                  <h3 className="mt-1 editorial-headline text-lg font-semibold text-[#111827]">{art.headline}</h3>
                  <p className="mt-1 text-xs text-[#4b5563]">{art.summary}</p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <button
                    type="button"
                    onClick={() => decide(art.id, "publish")}
                    className="inline-flex items-center gap-1 rounded-md bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800"
                  >
                    <CheckCircle className="h-3.5 w-3.5" /> Approve &amp; Publish
                  </button>
                  <button
                    type="button"
                    onClick={() => decide(art.id, "reject")}
                    className="inline-flex items-center gap-1 rounded-md border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100"
                  >
                    <XCircle className="h-3.5 w-3.5" /> Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Source Registry & Ingestion Trigger */}
      <section className="mt-10">
        <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">Registered News Sources</h2>
        <div className="mt-4 overflow-x-auto rounded-lg border border-[#e5e2dc] bg-white">
          <table className="min-w-full divide-y divide-[#efede8] text-sm">
            <thead className="bg-[#f8f7f3] text-xs uppercase text-[#6b7280]">
              <tr>
                <th className="px-4 py-3 text-left">Source</th>
                <th className="px-4 py-3 text-left">Type / Rights</th>
                <th className="px-4 py-3 text-left">Schedule</th>
                <th className="px-4 py-3 text-left">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#efede8]">
              {sources.map((src) => (
                <tr key={src.id}>
                  <td className="px-4 py-3">
                    <p className="font-medium text-[#111827]">{src.name}</p>
                    <p className="text-xs text-[#6b7280]">{src.domain} • {src.language.toUpperCase()}</p>
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <span className="capitalize font-medium text-[#1e3a5f]">{src.source_type.replace("_", " ")}</span>
                    <p className="text-[#6b7280]">{src.reuse_permission.replace(/_/g, " ")}</p>
                  </td>
                  <td className="px-4 py-3 text-xs text-[#4b5563]">Every {src.fetch_interval_minutes} min</td>
                  <td className="px-4 py-3">
                    {src.feed_url ? (
                      <button
                        type="button"
                        disabled={busySource === src.id}
                        onClick={() => triggerIngest(src)}
                        className="inline-flex items-center gap-1 rounded-md border border-[#d6d2c9] px-3 py-1 text-xs font-medium text-[#1e3a5f] hover:bg-[#f3f1ec] disabled:opacity-50"
                      >
                        <RefreshCw className={`h-3 w-3 ${busySource === src.id ? "animate-spin" : ""}`} />
                        Fetch RSS
                      </button>
                    ) : (
                      <span className="text-xs text-[#9ca3af]">No RSS URL</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Pending Civic Issues Moderation Queue */}
      <section className="mt-10">
        <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">
          Pending Civic Issues ({pendingIssues.length})
        </h2>
        <p className="text-xs text-[#6b7280] mt-1">Resident submissions awaiting moderation before public visibility.</p>
        {pendingIssues.length === 0 ? (
          <p className="mt-4 rounded-lg border border-[#e5e2dc] bg-white p-5 text-sm text-[#4b5563]">No pending civic reports.</p>
        ) : (
          <div className="mt-4 space-y-3">
            {pendingIssues.map((iss) => (
              <div key={iss.id} className="rounded-lg border border-[#e5e2dc] bg-white p-4 flex flex-col md:flex-row md:items-center justify-between gap-3">
                <div>
                  <span className="text-[11px] font-semibold uppercase text-[#b45309]">{iss.category} • {iss.location_name}</span>
                  <h3 className="text-sm font-semibold text-[#111827]">{iss.title}</h3>
                  <p className="text-xs text-[#4b5563]">{iss.description}</p>
                </div>
                <div className="flex shrink-0 gap-2">
                  <button type="button" onClick={() => moderateIssue(iss.id, "open")} className="rounded-md bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800">
                    Approve
                  </button>
                  <button type="button" onClick={() => moderateIssue(iss.id, "rejected")} className="rounded-md border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100">
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Editorial Audit Log */}
      <section className="mt-10">
        <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">Editorial Audit Log ({auditLog.length})</h2>
        {auditLog.length === 0 ? (
          <p className="mt-4 text-sm text-[#4b5563]">No audit events recorded yet.</p>
        ) : (
          <div className="mt-4 overflow-x-auto rounded-lg border border-[#e5e2dc] bg-white">
            <table className="min-w-full divide-y divide-[#efede8] text-xs">
              <thead className="bg-[#f8f7f3] uppercase text-[#6b7280]">
                <tr>
                  <th className="px-4 py-2.5 text-left">Article</th>
                  <th className="px-4 py-2.5 text-left">Transition</th>
                  <th className="px-4 py-2.5 text-left">Rationale</th>
                  <th className="px-4 py-2.5 text-left">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#efede8]">
                {auditLog.map((entry) => (
                  <tr key={entry.id}>
                    <td className="px-4 py-2.5 font-medium">#{entry.article_id}</td>
                    <td className="px-4 py-2.5">{entry.previous_status || "—"} → <strong>{entry.new_status}</strong></td>
                    <td className="px-4 py-2.5 text-[#4b5563]">{entry.rationale}</td>
                    <td className="px-4 py-2.5 text-[#6b7280]">{new Date(entry.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* AI Provider Statuses */}
      <section className="mt-10">
        <h2 className="editorial-headline text-2xl font-semibold text-[#111827]">Configured AI &amp; Infrastructure Providers</h2>
        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.entries(providers).map(([key, info]) => (
            <div key={key} className="rounded-lg border border-[#e5e2dc] bg-white p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wide text-[#4b5563]">{key}</span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                    info.configured ? "bg-emerald-50 text-emerald-800" : "bg-stone-100 text-stone-700"
                  }`}
                >
                  {info.configured ? "Configured" : "Not configured"}
                </span>
              </div>
              <p className="mt-1.5 text-sm font-semibold text-[#111827]">{info.provider}</p>
              <p className="mt-1 text-xs text-[#6b7280] leading-relaxed">{info.detail}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
