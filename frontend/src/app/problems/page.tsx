"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpRight, Loader2, Search } from "lucide-react";
import { api } from "@/lib/api";
import type { ProblemListItem } from "@/types";

const difficultyBadge: Record<string, string> = {
  easy: "bg-emerald-500/10 text-emerald-400 ring-emerald-500/20",
  medium: "bg-amber-500/10 text-amber-400 ring-amber-500/20",
  hard: "bg-rose-500/10 text-rose-400 ring-rose-500/20",
};

export default function ProblemsPage() {
  const [problems, setProblems] = useState<ProblemListItem[]>([]);
  const [topics, setTopics] = useState<string[]>([]);
  const [difficulty, setDifficulty] = useState<string>("");
  const [topic, setTopic] = useState<string>("");
  const [search, setSearch] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listTopics()
      .then((res) => setTopics(res.topics))
      .catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    setError(null);
    const timer = setTimeout(() => {
      api
        .listProblems({
          difficulty: difficulty || undefined,
          topic: topic || undefined,
          search: search.trim() || undefined,
        })
        .then(setProblems)
        .catch(() => setError("Could not reach the backend API. Make sure FastAPI is running on port 8000."))
        .finally(() => setLoading(false));
    }, 150);
    return () => clearTimeout(timer);
  }, [difficulty, topic, search]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Problem Bank</h1>
          <p className="mt-1 text-sm text-zinc-400">
            Curated algorithmic problems with progressive hints, code execution, and tracing.
          </p>
        </div>
        <div className="text-xs text-zinc-500">
          {!loading && `${problems.length} problem${problems.length === 1 ? "" : "s"}`}
        </div>
      </div>

      {/* Filters */}
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search problems..."
            className="w-full rounded-lg border border-zinc-800 bg-zinc-900/70 py-2 pl-9 pr-3 text-sm text-zinc-100 placeholder:text-zinc-500 focus:border-indigo-500 focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {["", "easy", "medium", "hard"].map((lvl) => (
            <button
              key={lvl || "all"}
              onClick={() => setDifficulty(lvl)}
              className={`rounded-lg border px-3 py-1.5 text-xs font-medium capitalize transition ${
                difficulty === lvl
                  ? "border-indigo-500/50 bg-indigo-500/15 text-indigo-300"
                  : "border-zinc-800 bg-zinc-900/60 text-zinc-400 hover:border-zinc-700 hover:text-zinc-200"
              }`}
            >
              {lvl || "All"}
            </button>
          ))}

          <select
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            className="rounded-lg border border-zinc-800 bg-zinc-900/70 px-3 py-1.5 text-xs text-zinc-300 focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Topics</option>
            {topics.map((t) => (
              <option key={t} value={t}>
                {t.replaceAll("_", " ")}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div className="mb-6 rounded-lg border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center py-20 text-zinc-500">
          <Loader2 className="h-5 w-5 animate-spin" />
        </div>
      ) : problems.length === 0 ? (
        <div className="rounded-xl border border-dashed border-zinc-800 bg-zinc-900/30 py-16 text-center text-sm text-zinc-400">
          No problems match your filters.
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border border-zinc-800 bg-zinc-900/40">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-zinc-800 bg-zinc-900/80 text-xs uppercase tracking-wider text-zinc-500">
              <tr>
                <th className="px-4 py-3 font-medium">Title</th>
                <th className="px-4 py-3 font-medium">Difficulty</th>
                <th className="hidden px-4 py-3 font-medium md:table-cell">Topics</th>
                <th className="px-4 py-3 text-right font-medium">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/70">
              {problems.map((p) => (
                <tr key={p.id} className="transition-colors hover:bg-zinc-900/70">
                  <td className="px-4 py-3.5">
                    <Link
                      href={`/problems/${p.slug}`}
                      className="font-medium text-zinc-100 hover:text-indigo-300"
                    >
                      {p.title}
                    </Link>
                  </td>
                  <td className="px-4 py-3.5">
                    <span
                      className={`inline-flex rounded-md px-2 py-0.5 text-xs font-medium capitalize ring-1 ${
                        difficultyBadge[p.difficulty.toLowerCase()] ||
                        "bg-zinc-800 text-zinc-300 ring-zinc-700"
                      }`}
                    >
                      {p.difficulty}
                    </span>
                  </td>
                  <td className="hidden px-4 py-3.5 md:table-cell">
                    <div className="flex flex-wrap gap-1.5">
                      {p.topic_tags.map((tag) => (
                        <span
                          key={tag}
                          className="rounded bg-zinc-800/80 px-2 py-0.5 text-[11px] text-zinc-400"
                        >
                          {tag.replaceAll("_", " ")}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="px-4 py-3.5 text-right">
                    <Link
                      href={`/problems/${p.slug}`}
                      className="inline-flex items-center gap-1 rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 text-xs font-medium text-zinc-200 transition hover:border-indigo-500/50 hover:text-indigo-300"
                    >
                      Solve
                      <ArrowUpRight className="h-3.5 w-3.5" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
