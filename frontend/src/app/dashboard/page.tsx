"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Award, CheckCircle2, Flame, Loader2, RefreshCw, Sparkles, X } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { api } from "@/lib/api";
import type { AnalyticsDashboard, InsightsData } from "@/types";

const statusStyle: Record<string, string> = {
  accepted: "text-emerald-400 bg-emerald-500/10 ring-emerald-500/20",
  wrong_answer: "text-rose-400 bg-rose-500/10 ring-rose-500/20",
  time_limit_exceeded: "text-amber-400 bg-amber-500/10 ring-amber-500/20",
  compilation_error: "text-orange-400 bg-orange-500/10 ring-orange-500/20",
  runtime_error: "text-rose-400 bg-rose-500/10 ring-rose-500/20",
};

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const [data, setData] = useState<AnalyticsDashboard | null>(null);
  const [insights, setInsights] = useState<InsightsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [dash, ins] = await Promise.all([api.dashboard(), api.insights()]);
      setData(dash);
      setInsights(ins);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!authLoading && user) {
      void load();
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [authLoading, user, load]);

  const handleRefreshRecs = async () => {
    setRefreshing(true);
    try {
      await api.refreshRecommendations();
      await load();
    } finally {
      setRefreshing(false);
    }
  };

  const handleDismiss = async (recId?: string) => {
    if (!recId) return;
    await api.dismissRecommendation(recId);
    setData((prev) =>
      prev ? { ...prev, recommendations: prev.recommendations.filter((r) => r.id !== recId) } : prev
    );
  };

  if (authLoading || loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-zinc-500">
        <Loader2 className="h-5 w-5 animate-spin" />
      </div>
    );
  }

  if (!user) {
    return (
      <div className="mx-auto max-w-lg px-4 py-24 text-center">
        <h1 className="text-xl font-semibold text-white">Sign in to view your analytics</h1>
        <p className="mt-2 text-sm text-zinc-400">
          Track solved problems, topic mastery, streaks, and personalized AI recommendations.
        </p>
        <Link
          href="/login"
          className="mt-6 inline-block rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-500"
        >
          Sign in
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8 px-4 py-8 sm:px-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Analytics Dashboard</h1>
          <p className="mt-1 text-sm text-zinc-400">Welcome back, {user.full_name || user.username}.</p>
        </div>
        <button
          onClick={handleRefreshRecs}
          disabled={refreshing}
          className="inline-flex items-center gap-2 rounded-lg border border-zinc-800 bg-zinc-900 px-3.5 py-2 text-xs font-medium text-zinc-200 transition hover:border-indigo-500/40 hover:text-indigo-300 disabled:opacity-50"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`} />
          Refresh Recommendations
        </button>
      </div>

      {/* KPI cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-zinc-500">Problems Solved</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-3 text-3xl font-bold text-white">{data?.total_solved ?? 0}</div>
        </div>

        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-zinc-500">Current Streak</span>
            <Flame className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-3 text-3xl font-bold text-white">
            {data?.current_streak ?? 0} <span className="text-sm font-normal text-zinc-500">days</span>
          </div>
        </div>

        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-zinc-500">Longest Streak</span>
            <Award className="h-4 w-4 text-indigo-400" />
          </div>
          <div className="mt-3 text-3xl font-bold text-white">
            {data?.longest_streak ?? 0} <span className="text-sm font-normal text-zinc-500">days</span>
          </div>
        </div>
      </div>

      {/* AI insights */}
      {insights && (
        <div className="rounded-xl border border-indigo-500/20 bg-gradient-to-br from-indigo-950/30 to-zinc-900/60 p-5">
          <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-300">
            <Sparkles className="h-3.5 w-3.5" />
            AI Performance Insights
          </div>
          <p className="text-sm leading-relaxed text-zinc-200">{insights.summary}</p>
          <div className="mt-4 flex flex-wrap gap-4 text-xs text-zinc-400">
            <span>
              <strong className="text-zinc-200">Next milestone:</strong> {insights.next_milestone}
            </span>
          </div>
          <p className="mt-2 text-xs italic text-indigo-300/90">{insights.encouragement}</p>
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Topic mastery */}
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
          <h2 className="mb-4 text-sm font-semibold text-white">Topic Mastery</h2>
          {!data || data.topic_breakdown.length === 0 ? (
            <p className="text-sm text-zinc-500">Submit solutions to populate topic mastery stats.</p>
          ) : (
            <div className="space-y-3.5">
              {data.topic_breakdown.map((t) => {
                const pct = Math.round(t.success_rate * 100);
                return (
                  <div key={t.topic}>
                    <div className="mb-1 flex items-center justify-between text-xs">
                      <span className="capitalize text-zinc-200">{t.topic.replaceAll("_", " ")}</span>
                      <span className="font-mono text-zinc-400">
                        {t.problems_solved}/{t.problems_attempted} ({pct}%)
                      </span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-zinc-800">
                      <div
                        className={`h-full rounded-full ${
                          pct >= 70 ? "bg-emerald-500" : pct >= 40 ? "bg-amber-500" : "bg-rose-500"
                        }`}
                        style={{ width: `${Math.max(4, pct)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        {/* Recommendations */}
        <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
          <h2 className="mb-4 text-sm font-semibold text-white">Recommended Next</h2>
          {!data || data.recommendations.length === 0 ? (
            <p className="text-sm text-zinc-500">
              No recommendations yet. Click <span className="text-zinc-300">Refresh Recommendations</span> to generate them.
            </p>
          ) : (
            <div className="space-y-3">
              {data.recommendations.map((rec) => (
                <div
                  key={rec.id || rec.problem_id}
                  className="flex items-start justify-between gap-3 rounded-lg border border-zinc-800 bg-zinc-950/60 p-3"
                >
                  <div className="min-w-0">
                    <Link
                      href={rec.slug ? `/problems/${rec.slug}` : "/problems"}
                      className="text-sm font-medium text-zinc-100 hover:text-indigo-300"
                    >
                      {rec.title}
                    </Link>
                    <p className="mt-1 text-xs text-zinc-400">{rec.reason}</p>
                  </div>
                  {rec.id && (
                    <button
                      onClick={() => handleDismiss(rec.id)}
                      className="rounded p-1 text-zinc-500 hover:bg-zinc-800 hover:text-zinc-200"
                      title="Dismiss"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      {/* Recent submissions */}
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <h2 className="mb-4 text-sm font-semibold text-white">Recent Submissions</h2>
        {!data || data.recent_submissions.length === 0 ? (
          <p className="text-sm text-zinc-500">
            No submissions yet.{" "}
            <Link href="/problems" className="text-indigo-400 hover:underline">
              Solve your first problem
            </Link>
            .
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-zinc-800 uppercase tracking-wider text-zinc-500">
                <tr>
                  <th className="py-2 pr-4 font-medium">Status</th>
                  <th className="py-2 pr-4 font-medium">Language</th>
                  <th className="py-2 pr-4 font-medium">Passed</th>
                  <th className="py-2 pr-4 font-medium">Runtime</th>
                  <th className="py-2 font-medium">Submitted</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/60">
                {data.recent_submissions.map((s) => (
                  <tr key={s.id}>
                    <td className="py-2.5 pr-4">
                      <span
                        className={`inline-flex rounded px-2 py-0.5 font-medium capitalize ring-1 ${
                          statusStyle[s.status] || "text-zinc-300 bg-zinc-800 ring-zinc-700"
                        }`}
                      >
                        {s.status.replaceAll("_", " ")}
                      </span>
                    </td>
                    <td className="py-2.5 pr-4 font-mono text-zinc-300">{s.language}</td>
                    <td className="py-2.5 pr-4 font-mono text-zinc-300">
                      {s.passed_test_cases}/{s.total_test_cases}
                    </td>
                    <td className="py-2.5 pr-4 font-mono text-zinc-400">
                      {s.exec_time_ms != null ? `${s.exec_time_ms} ms` : "—"}
                    </td>
                    <td className="py-2.5 text-zinc-500">
                      {new Date(s.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
