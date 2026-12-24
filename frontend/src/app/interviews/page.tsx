"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowUpRight, Loader2, MessageSquareCode, Play } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { api, ApiError } from "@/lib/api";
import type { InterviewSummary, ProblemListItem } from "@/types";

export default function InterviewsPage() {
  const router = useRouter();
  const { user, loading: authLoading } = useAuth();
  const [problems, setProblems] = useState<ProblemListItem[]>([]);
  const [interviews, setInterviews] = useState<InterviewSummary[]>([]);
  const [selectedProblem, setSelectedProblem] = useState("");
  const [language, setLanguage] = useState("python");
  const [starting, setStarting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      setLoading(false);
      return;
    }
    Promise.all([api.listProblems(), api.listInterviews()])
      .then(([probs, ivs]) => {
        setProblems(probs);
        setInterviews(ivs);
        if (probs.length > 0) setSelectedProblem(probs[0].id);
      })
      .catch(() => setError("Failed to load interviews."))
      .finally(() => setLoading(false));
  }, [authLoading, user]);

  const handleStart = async () => {
    if (!selectedProblem) return;
    setStarting(true);
    setError(null);
    try {
      const res = await api.startInterview({ problem_id: selectedProblem, language });
      router.push(`/interviews/${res.interview_id}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not start interview.");
    } finally {
      setStarting(false);
    }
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
        <h1 className="text-xl font-semibold text-white">Sign in for mock interviews</h1>
        <p className="mt-2 text-sm text-zinc-400">
          Practice realistic DSA interviews with an AI engineer and get a 5-dimension scorecard.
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
    <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Mock Technical Interviews</h1>
        <p className="mt-1 text-sm text-zinc-400">
          Simulate a real coding interview, discuss trade-offs, submit code, and receive structured feedback.
        </p>
      </div>

      {/* Start card */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
        <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
          <MessageSquareCode className="h-4 w-4 text-indigo-400" />
          Start a New Interview
        </h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-4">
          <select
            value={selectedProblem}
            onChange={(e) => setSelectedProblem(e.target.value)}
            className="rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2 text-sm text-zinc-100 sm:col-span-2 focus:border-indigo-500 focus:outline-none"
          >
            {problems.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title} ({p.difficulty})
              </option>
            ))}
          </select>

          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2 text-sm text-zinc-100 focus:border-indigo-500 focus:outline-none"
          >
            <option value="python">Python</option>
            <option value="cpp">C++ 17</option>
            <option value="java">Java</option>
          </select>

          <button
            onClick={handleStart}
            disabled={starting || !selectedProblem}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-500 disabled:opacity-50"
          >
            {starting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            Start Session
          </button>
        </div>
        {error && <p className="mt-3 text-xs text-rose-400">{error}</p>}
      </div>

      {/* History */}
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <h2 className="mb-4 text-sm font-semibold text-white">Past & Active Sessions</h2>
        {interviews.length === 0 ? (
          <p className="text-sm text-zinc-500">No interview sessions yet. Start one above!</p>
        ) : (
          <div className="divide-y divide-zinc-800/70">
            {interviews.map((iv) => (
              <div key={iv.id} className="flex items-center justify-between gap-4 py-3">
                <div>
                  <Link
                    href={`/interviews/${iv.id}`}
                    className="text-sm font-medium text-zinc-100 hover:text-indigo-300"
                  >
                    {iv.problem_title}
                  </Link>
                  <div className="mt-0.5 flex items-center gap-3 text-xs text-zinc-500">
                    <span className="capitalize">{iv.problem_difficulty}</span>
                    <span className="font-mono">{iv.language}</span>
                    <span className="capitalize">{iv.status.replaceAll("_", " ")}</span>
                    <span>{new Date(iv.started_at).toLocaleDateString()}</span>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {iv.overall_score != null && (
                    <span className="rounded-md bg-emerald-500/10 px-2 py-0.5 font-mono text-xs font-medium text-emerald-400 ring-1 ring-emerald-500/20">
                      {Math.round(iv.overall_score)}/100
                    </span>
                  )}
                  <Link
                    href={`/interviews/${iv.id}`}
                    className="inline-flex items-center gap-1 rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 text-xs text-zinc-200 hover:border-indigo-500/40"
                  >
                    {iv.status === "completed" ? "View Report" : "Resume"}
                    <ArrowUpRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
