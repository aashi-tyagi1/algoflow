"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { useParams } from "next/navigation";
import { ArrowLeft, Flag, Loader2, Send } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { api, ApiError } from "@/lib/api";
import { Markdown } from "@/components/Markdown";
import type { InterviewDetail, InterviewFeedback } from "@/types";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center bg-zinc-950 text-xs text-zinc-500">
      Loading editor...
    </div>
  ),
});

export default function InterviewRoomPage() {
  const { id } = useParams<{ id: string }>();
  const { user, loading: authLoading } = useAuth();
  const [interview, setInterview] = useState<InterviewDetail | null>(null);
  const [code, setCode] = useState("");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [ending, setEnding] = useState(false);
  const [feedback, setFeedback] = useState<InterviewFeedback | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (authLoading || !user) return;
    api
      .getInterview(id)
      .then((iv) => {
        setInterview(iv);
        setCode(iv.final_code || iv.starter_code?.[iv.language] || "");
        setFeedback(iv.feedback);
      })
      .catch(() => setError("Interview session not found."))
      .finally(() => setLoading(false));
  }, [id, user, authLoading]);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !interview || interview.status !== "in_progress") return;
    const message = input.trim();
    setInput("");
    setSending(true);
    setInterview((prev) =>
      prev
        ? {
            ...prev,
            transcript: [...prev.transcript, { role: "candidate", content: message, code }],
          }
        : prev
    );
    try {
      const res = await api.sendInterviewMessage(interview.id, { message, code });
      setInterview((prev) =>
        prev
          ? {
              ...prev,
              transcript: [...prev.transcript, { role: "interviewer", content: res.response }],
            }
          : prev
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to send message.");
    } finally {
      setSending(false);
    }
  };

  const handleEnd = async () => {
    if (!interview) return;
    setEnding(true);
    setError(null);
    try {
      const res = await api.endInterview(interview.id, code);
      setFeedback(res.evaluation);
      setInterview((prev) => (prev ? { ...prev, status: "completed", feedback: res.evaluation } : prev));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to end interview.");
    } finally {
      setEnding(false);
    }
  };

  if (loading || authLoading) {
    return (
      <div className="flex min-h-[70vh] items-center justify-center text-zinc-500">
        <Loader2 className="h-5 w-5 animate-spin" />
      </div>
    );
  }

  if (!interview) {
    return (
      <div className="mx-auto max-w-lg px-4 py-24 text-center">
        <p className="text-zinc-300">{error || "Interview not found."}</p>
        <Link href="/interviews" className="mt-4 inline-block text-sm text-indigo-400 hover:underline">
          Back to Interviews
        </Link>
      </div>
    );
  }

  const metrics: Array<[string, number]> = feedback
    ? [
        ["Problem Solving", feedback.problem_solving],
        ["DSA Knowledge", feedback.dsa_knowledge],
        ["Communication", feedback.communication],
        ["Complexity Analysis", feedback.complexity_analysis],
        ["Debugging", feedback.debugging],
      ]
    : [];

  return (
    <div className="flex h-[calc(100vh-3.5rem)] flex-col overflow-hidden">
      <div className="flex items-center justify-between border-b border-zinc-800 bg-zinc-950 px-4 py-2">
        <div className="flex items-center gap-3">
          <Link href="/interviews" className="rounded p-1 text-zinc-400 hover:bg-zinc-900 hover:text-white">
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <h1 className="text-sm font-semibold text-white">{interview.problem_title}</h1>
          <span className="rounded bg-zinc-800 px-2 py-0.5 text-[11px] capitalize text-zinc-300">
            {interview.status.replaceAll("_", " ")}
          </span>
        </div>

        {interview.status === "in_progress" && (
          <button
            onClick={handleEnd}
            disabled={ending}
            className="inline-flex items-center gap-1.5 rounded-md bg-rose-600/90 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-rose-500 disabled:opacity-50"
          >
            {ending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Flag className="h-3.5 w-3.5" />}
            End & Evaluate
          </button>
        )}
      </div>

      <div className="grid flex-1 grid-cols-1 overflow-hidden lg:grid-cols-2">
        {/* Chat / Feedback pane */}
        <div className="flex flex-col overflow-hidden border-r border-zinc-800 bg-zinc-950/60">
          <div className="flex-1 space-y-3 overflow-y-auto p-4">
            {feedback && (
              <div className="mb-4 space-y-4 rounded-xl border border-indigo-500/30 bg-indigo-950/20 p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xs font-semibold uppercase tracking-wider text-indigo-300">
                      Interview Scorecard
                    </div>
                    {feedback.verdict && (
                      <div className="text-sm font-semibold text-white">{feedback.verdict}</div>
                    )}
                  </div>
                  <div className="text-3xl font-bold text-emerald-400">
                    {Math.round(feedback.overall_score)}
                    <span className="text-xs font-normal text-zinc-400">/100</span>
                  </div>
                </div>

                <div className="space-y-2">
                  {metrics.map(([label, score]) => (
                    <div key={label}>
                      <div className="mb-1 flex justify-between text-xs">
                        <span className="text-zinc-300">{label}</span>
                        <span className="font-mono text-zinc-400">{Math.round(score)}</span>
                      </div>
                      <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
                        <div
                          className="h-full rounded-full bg-indigo-500"
                          style={{ width: `${Math.min(100, Math.max(4, score))}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="grid grid-cols-1 gap-2 text-xs text-zinc-300">
                  {feedback.strengths && (
                    <p>
                      <strong className="text-emerald-400">Strengths:</strong> {feedback.strengths}
                    </p>
                  )}
                  {feedback.weaknesses && (
                    <p>
                      <strong className="text-amber-400">Areas to improve:</strong> {feedback.weaknesses}
                    </p>
                  )}
                  {feedback.recommendation && (
                    <p>
                      <strong className="text-indigo-300">Next steps:</strong> {feedback.recommendation}
                    </p>
                  )}
                </div>
              </div>
            )}

            {interview.transcript.map((m, idx) => (
              <div
                key={idx}
                className={`rounded-lg p-3 text-sm ${
                  m.role === "candidate"
                    ? "ml-8 bg-indigo-600/20 text-zinc-100 ring-1 ring-indigo-500/30"
                    : "mr-6 border border-zinc-800 bg-zinc-900/70 text-zinc-200"
                }`}
              >
                <div className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-zinc-500">
                  {m.role === "interviewer" ? "AI Interviewer" : "You"}
                </div>
                <Markdown content={m.content} />
              </div>
            ))}

            {sending && (
              <div className="flex items-center gap-2 text-xs text-zinc-400">
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                Interviewer is responding...
              </div>
            )}
          </div>

          {error && <div className="px-4 py-1 text-xs text-rose-400">{error}</div>}

          {interview.status === "in_progress" && (
            <form onSubmit={handleSend} className="flex gap-2 border-t border-zinc-800 bg-zinc-950 p-3">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Explain your approach, complexity, or ask a clarifying question..."
                className="flex-1 rounded-lg border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 placeholder:text-zinc-500 focus:border-indigo-500 focus:outline-none"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-500 disabled:opacity-40"
              >
                <Send className="h-4 w-4" />
              </button>
            </form>
          )}
        </div>

        {/* Code editor pane */}
        <div className="flex flex-col overflow-hidden bg-zinc-950">
          <div className="border-b border-zinc-800 bg-zinc-900/40 px-4 py-2 text-xs text-zinc-400">
            Interview Scratchpad ({interview.language === "cpp" ? "C++ 17" : interview.language}) — included automatically with your messages
          </div>
          <div className="flex-1 min-h-0">
            <MonacoEditor
              height="100%"
              language={interview.language === "cpp" ? "cpp" : interview.language}
              theme="vs-dark"
              value={code}
              onChange={(val) => setCode(val ?? "")}
              options={{
                fontSize: 13,
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                automaticLayout: true,
                readOnly: interview.status !== "in_progress",
              }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
