"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { useParams } from "next/navigation";
import {
  Activity,
  ArrowLeft,
  Bot,
  CheckCircle2,
  Lightbulb,
  Loader2,
  Play,
  Send,
  Sparkles,
  Upload,
  XCircle,
} from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { api, ApiError } from "@/lib/api";
import { Markdown } from "@/components/Markdown";
import { TraceVisualizer } from "@/components/TraceVisualizer";
import type {
  ExecuteResponse,
  ExecutionTrace,
  HintItem,
  ProblemDetail,
  Submission,
  TestCase,
} from "@/types";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center bg-zinc-950 text-xs text-zinc-500">
      Loading editor...
    </div>
  ),
});

type LeftTab = "problem" | "hints" | "ai" | "visualizer";

const DIFF_CLASS: Record<string, string> = {
  easy: "bg-emerald-500/10 text-emerald-400 ring-emerald-500/20",
  medium: "bg-amber-500/10 text-amber-400 ring-amber-500/20",
  hard: "bg-rose-500/10 text-rose-400 ring-rose-500/20",
};

export default function ProblemWorkspacePage() {
  const { slug } = useParams<{ slug: string }>();
  const { user, refreshUser } = useAuth();

  const [problem, setProblem] = useState<ProblemDetail | null>(null);
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<LeftTab>("problem");

  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState("");
  const [stdin, setStdin] = useState("");

  const [attemptId, setAttemptId] = useState<string | null>(null);
  const [hints, setHints] = useState<HintItem[]>([]);
  const [hintLoading, setHintLoading] = useState(false);

  const [running, setRunning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [execResult, setExecResult] = useState<ExecuteResponse | null>(null);
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [trace, setTrace] = useState<ExecutionTrace | null>(null);
  const [consoleError, setConsoleError] = useState<string | null>(null);

  // AI Tutor state
  const [aiMessages, setAiMessages] = useState<Array<{ role: "user" | "assistant"; content: string }>>([]);
  const [aiInput, setAiInput] = useState("");
  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    api
      .getProblem(slug)
      .then((p) => {
        setProblem(p);
        const langs = p.supported_languages || ["python", "cpp", "java"];
        const defaultLang = langs.includes("python") ? "python" : langs[0];
        setLanguage(defaultLang);
        setCode(p.starter_code?.[defaultLang] || "");
      })
      .catch(() => setProblem(null))
      .finally(() => setLoading(false));
  }, [slug]);

  useEffect(() => {
    if (!problem || !user) return;
    api
      .getTestCases(problem.slug)
      .then((tcs) => {
        setTestCases(tcs);
        if (tcs.length > 0 && !stdin) setStdin(tcs[0].input_data);
      })
      .catch(() => {});
  }, [problem, user, stdin]);

  const ensureAttempt = useCallback(async (): Promise<string | null> => {
    if (attemptId) return attemptId;
    if (!problem || !user) return null;
    const res = await api.startAttempt(problem.id);
    setAttemptId(res.attempt_id);
    return res.attempt_id;
  }, [attemptId, problem, user]);

  const handleLanguageChange = (nextLang: string) => {
    setLanguage(nextLang);
    if (problem?.starter_code?.[nextLang]) {
      setCode(problem.starter_code[nextLang]);
    }
  };

  const handleRun = async (withTrace: boolean) => {
    if (!user) {
      setConsoleError("Sign in to run code.");
      return;
    }
    setRunning(true);
    setConsoleError(null);
    setSubmission(null);
    try {
      const res = await api.runCode({
        code,
        language,
        input_data: stdin,
        problem_id: problem?.id,
        generate_trace: withTrace,
      });
      setExecResult(res);
      if (res.trace) {
        setTrace(res.trace);
        if (withTrace) setTab("visualizer");
      }
    } catch (err) {
      setConsoleError(err instanceof ApiError ? err.message : "Execution failed.");
    } finally {
      setRunning(false);
    }
  };

  const handleSubmit = async () => {
    if (!user || !problem) {
      setConsoleError("Sign in to submit your solution.");
      return;
    }
    setSubmitting(true);
    setConsoleError(null);
    setExecResult(null);
    try {
      const aid = await ensureAttempt();
      const res = await api.submit({
        problem_id: problem.id,
        code,
        language,
        attempt_id: aid || undefined,
      });
      setSubmission(res);
      if (res.status === "accepted") {
        void refreshUser();
      }
    } catch (err) {
      setConsoleError(err instanceof ApiError ? err.message : "Submission failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleRequestHint = async () => {
    if (!user || !problem) return;
    setHintLoading(true);
    try {
      const aid = await ensureAttempt();
      if (!aid) return;
      const res = await api.requestHint({
        attempt_id: aid,
        problem_id: problem.id,
        current_code: code,
      });
      setHints((prev) => [...prev, { level: res.level, text: res.hint }]);
    } catch (err) {
      setConsoleError(err instanceof ApiError ? err.message : "Could not load hint.");
    } finally {
      setHintLoading(false);
    }
  };

  const handleAiSend = async (customMsg?: string) => {
    const message = (customMsg ?? aiInput).trim();
    if (!message || !user || !problem) return;
    setAiInput("");
    setAiMessages((prev) => [...prev, { role: "user", content: message }]);
    setAiLoading(true);
    try {
      const res = await api.aiChat({
        message,
        problem_id: problem.id,
        code,
        language,
      });
      setAiMessages((prev) => [...prev, { role: "assistant", content: res.response }]);
    } catch (err) {
      setAiMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: err instanceof ApiError ? `Error: ${err.message}` : "Failed to reach AI Tutor.",
        },
      ]);
    } finally {
      setAiLoading(false);
    }
  };

  const handleQuickAction = async (action: "explain" | "review" | "complexity" | "edges") => {
    if (!user || !problem) return;
    setAiLoading(true);
    const labelMap = {
      explain: "Explain this problem",
      review: "Review my current code",
      complexity: "Analyze time & space complexity",
      edges: "Generate tricky edge cases",
    };
    setAiMessages((prev) => [...prev, { role: "user", content: labelMap[action] }]);
    try {
      let markdown = "";
      if (action === "explain") {
        const res = await api.explainProblem({ problem_id: problem.id, level: "beginner" });
        const obs = (res.key_observations as string[]) || [];
        markdown = `### ${res.objective || problem.title}\n\n${res.explanation || ""}\n\n**Observations:**\n${obs
          .map((o) => `- ${o}`)
          .join("\n")}\n\n**Guiding question:** ${res.guiding_question || ""}`;
      } else if (action === "review") {
        const res = await api.reviewCode({ code, language, problem_id: problem.id });
        const comp = (res.complexity as Record<string, string>) || {};
        markdown = `### Code Review\n\n${res.overall_assessment || ""}\n\n- **Time:** \`${
          comp.time || "?"
        }\`\n- **Space:** \`${comp.space || "?"}\`\n\n**Debug hint:** ${res.debugging_hint || ""}`;
      } else if (action === "complexity") {
        const res = await api.analyzeComplexity({ code, language });
        markdown = `### Complexity Analysis\n\n- **Time:** \`${
          res.time_complexity || "?"
        }\` — ${res.time_explanation || ""}\n- **Space:** \`${
          res.space_complexity || "?"
        }\` — ${res.space_explanation || ""}`;
      } else {
        const res = await api.generateEdgeCases({ code, language, problem_id: problem.id });
        markdown = `### Edge Cases to Test\n\n${res.edge_cases
          .map((ec) => `- **${ec.label}:** ${ec.why} (input: \`${ec.input}\`)`)
          .join("\n")}`;
      }
      setAiMessages((prev) => [...prev, { role: "assistant", content: markdown }]);
    } catch (err) {
      setAiMessages((prev) => [
        ...prev,
        { role: "assistant", content: err instanceof ApiError ? err.message : "Action failed." },
      ]);
    } finally {
      setAiLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-[70vh] items-center justify-center text-zinc-500">
        <Loader2 className="h-5 w-5 animate-spin" />
      </div>
    );
  }

  if (!problem) {
    return (
      <div className="mx-auto max-w-lg px-4 py-24 text-center">
        <h1 className="text-xl font-semibold text-white">Problem not found</h1>
        <Link href="/problems" className="mt-4 inline-block text-sm text-indigo-400 hover:underline">
          Back to Problem Bank
        </Link>
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100vh-3.5rem)] flex-col overflow-hidden">
      {/* Sub-header toolbar */}
      <div className="flex items-center justify-between border-b border-zinc-800 bg-zinc-950 px-4 py-2">
        <div className="flex min-w-0 items-center gap-3">
          <Link
            href="/problems"
            className="rounded-md p-1 text-zinc-400 transition hover:bg-zinc-900 hover:text-zinc-100"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <h1 className="truncate text-sm font-semibold text-white">{problem.title}</h1>
          <span
            className={`hidden rounded-md px-2 py-0.5 text-[11px] font-medium capitalize ring-1 sm:inline-flex ${
              DIFF_CLASS[problem.difficulty] || "bg-zinc-800 text-zinc-300 ring-zinc-700"
            }`}
          >
            {problem.difficulty}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={language}
            onChange={(e) => handleLanguageChange(e.target.value)}
            className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs text-zinc-200 focus:border-indigo-500 focus:outline-none"
          >
            {(problem.supported_languages || ["python", "cpp", "java"]).map((l) => (
              <option key={l} value={l}>
                {l === "cpp" ? "C++ 17" : l.charAt(0).toUpperCase() + l.slice(1)}
              </option>
            ))}
          </select>

          <button
            onClick={() => handleRun(false)}
            disabled={running || submitting}
            className="inline-flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-100 transition hover:bg-zinc-800 disabled:opacity-50"
          >
            {running ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Play className="h-3.5 w-3.5" />}
            Run
          </button>

          <button
            onClick={() => handleRun(true)}
            disabled={running || submitting}
            className="hidden items-center gap-1.5 rounded-md border border-indigo-500/40 bg-indigo-500/10 px-3 py-1.5 text-xs font-medium text-indigo-300 transition hover:bg-indigo-500/20 disabled:opacity-50 md:inline-flex"
          >
            <Activity className="h-3.5 w-3.5" />
            Run + Trace
          </button>

          <button
            onClick={handleSubmit}
            disabled={running || submitting}
            className="inline-flex items-center gap-1.5 rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-emerald-500 disabled:opacity-50"
          >
            {submitting ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Upload className="h-3.5 w-3.5" />}
            Submit
          </button>
        </div>
      </div>

      {/* Main split pane */}
      <div className="grid flex-1 grid-cols-1 overflow-hidden lg:grid-cols-2">
        {/* Left pane */}
        <div className="flex flex-col overflow-hidden border-r border-zinc-800 bg-zinc-950/60">
          <div className="flex border-b border-zinc-800 bg-zinc-900/40 px-2">
            {(
              [
                { id: "problem", label: "Problem", icon: Sparkles },
                { id: "hints", label: `Hints (${hints.length}/5)`, icon: Lightbulb },
                { id: "ai", label: "AI Tutor", icon: Bot },
                { id: "visualizer", label: "Visualizer", icon: Activity },
              ] as const
            ).map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                className={`flex items-center gap-1.5 border-b-2 px-3 py-2.5 text-xs font-medium transition ${
                  tab === id
                    ? "border-indigo-500 text-zinc-100"
                    : "border-transparent text-zinc-500 hover:text-zinc-300"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {label}
              </button>
            ))}
          </div>

          <div className="flex-1 overflow-y-auto p-5">
            {tab === "problem" && (
              <div className="space-y-5">
                <div className="flex flex-wrap gap-1.5">
                  {problem.topic_tags.map((tag) => (
                    <span
                      key={tag}
                      className="rounded bg-zinc-800/80 px-2 py-0.5 text-[11px] text-zinc-300"
                    >
                      {tag.replaceAll("_", " ")}
                    </span>
                  ))}
                  {problem.expected_time_complexity && (
                    <span className="rounded border border-zinc-800 bg-zinc-900 px-2 py-0.5 font-mono text-[11px] text-zinc-400">
                      Time: {problem.expected_time_complexity}
                    </span>
                  )}
                  {problem.expected_space_complexity && (
                    <span className="rounded border border-zinc-800 bg-zinc-900 px-2 py-0.5 font-mono text-[11px] text-zinc-400">
                      Space: {problem.expected_space_complexity}
                    </span>
                  )}
                </div>

                <Markdown content={problem.statement} />

                <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-4">
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-zinc-400">
                    Constraints
                  </h3>
                  <pre className="whitespace-pre-wrap font-mono text-xs text-zinc-300">
                    {problem.constraints}
                  </pre>
                </div>

                {testCases.length > 0 && (
                  <div className="space-y-2">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
                      Public Sample Test Cases (stdin → stdout)
                    </h3>
                    {testCases.map((tc) => (
                      <div
                        key={tc.id}
                        className="rounded-lg border border-zinc-800 bg-zinc-900/40 p-3 text-xs"
                      >
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-medium text-zinc-300">{tc.label || "Sample"}</span>
                          <button
                            onClick={() => setStdin(tc.input_data)}
                            className="text-[11px] text-indigo-400 hover:underline"
                          >
                            Load into stdin
                          </button>
                        </div>
                        <div className="grid grid-cols-2 gap-2 font-mono">
                          <pre className="overflow-x-auto rounded bg-zinc-950 p-2 text-zinc-300">
                            {tc.input_data}
                          </pre>
                          <pre className="overflow-x-auto rounded bg-zinc-950 p-2 text-emerald-300">
                            {tc.expected_output}
                          </pre>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {tab === "hints" && (
              <div className="space-y-4">
                {!user ? (
                  <p className="text-sm text-zinc-400">
                    <Link href="/login" className="text-indigo-400 hover:underline">
                      Sign in
                    </Link>{" "}
                    to unlock progressive 5-level hints tracked to your attempt.
                  </p>
                ) : (
                  <>
                    <div className="flex items-center justify-between">
                      <p className="text-xs text-zinc-400">
                        Hints escalate from conceptual nudges (L1) to full walkthrough (L5).
                      </p>
                      <button
                        onClick={handleRequestHint}
                        disabled={hintLoading || hints.length >= 5}
                        className="inline-flex items-center gap-1.5 rounded-md bg-amber-500/15 px-3 py-1.5 text-xs font-medium text-amber-300 ring-1 ring-amber-500/30 transition hover:bg-amber-500/25 disabled:opacity-40"
                      >
                        {hintLoading ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Lightbulb className="h-3.5 w-3.5" />
                        )}
                        {hints.length >= 5 ? "All hints revealed" : `Reveal Level ${hints.length + 1}`}
                      </button>
                    </div>

                    {hints.length === 0 ? (
                      <div className="rounded-lg border border-dashed border-zinc-800 bg-zinc-900/30 p-8 text-center text-xs text-zinc-500">
                        Try solving it first — reveal Level 1 whenever you feel stuck.
                      </div>
                    ) : (
                      <div className="space-y-3">
                        {hints.map((h) => (
                          <div
                            key={h.level}
                            className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-4"
                          >
                            <div className="mb-1.5 text-xs font-semibold text-amber-300">
                              Level {h.level} Hint
                            </div>
                            <Markdown content={h.text} />
                          </div>
                        ))}
                      </div>
                    )}
                  </>
                )}
              </div>
            )}

            {tab === "ai" && (
              <div className="flex h-full flex-col gap-3">
                {!user ? (
                  <p className="text-sm text-zinc-400">
                    <Link href="/login" className="text-indigo-400 hover:underline">
                      Sign in
                    </Link>{" "}
                    to chat with the LangGraph AI Tutor.
                  </p>
                ) : (
                  <>
                    <div className="flex flex-wrap gap-1.5">
                      <button
                        onClick={() => handleQuickAction("explain")}
                        disabled={aiLoading}
                        className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 text-[11px] text-zinc-300 hover:border-indigo-500/40"
                      >
                        Explain problem
                      </button>
                      <button
                        onClick={() => handleQuickAction("review")}
                        disabled={aiLoading}
                        className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 text-[11px] text-zinc-300 hover:border-indigo-500/40"
                      >
                        Review my code
                      </button>
                      <button
                        onClick={() => handleQuickAction("complexity")}
                        disabled={aiLoading}
                        className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 text-[11px] text-zinc-300 hover:border-indigo-500/40"
                      >
                        Analyze complexity
                      </button>
                      <button
                        onClick={() => handleQuickAction("edges")}
                        disabled={aiLoading}
                        className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 text-[11px] text-zinc-300 hover:border-indigo-500/40"
                      >
                        Edge cases
                      </button>
                    </div>

                    <div className="flex-1 space-y-3 overflow-y-auto rounded-lg border border-zinc-800/80 bg-zinc-900/30 p-3">
                      {aiMessages.length === 0 ? (
                        <p className="text-xs text-zinc-500">
                          Ask about approaches, debugging, or click one of the quick actions above.
                        </p>
                      ) : (
                        aiMessages.map((m, i) => (
                          <div
                            key={i}
                            className={`rounded-lg p-3 text-xs ${
                              m.role === "user"
                                ? "ml-8 bg-indigo-600/20 text-indigo-100 ring-1 ring-indigo-500/30"
                                : "mr-4 border border-zinc-800 bg-zinc-950/70 text-zinc-200"
                            }`}
                          >
                            <Markdown content={m.content} />
                          </div>
                        ))
                      )}
                      {aiLoading && (
                        <div className="flex items-center gap-2 text-xs text-zinc-400">
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          Thinking...
                        </div>
                      )}
                    </div>

                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        void handleAiSend();
                      }}
                      className="flex gap-2"
                    >
                      <input
                        value={aiInput}
                        onChange={(e) => setAiInput(e.target.value)}
                        placeholder="Ask AlgoFlow AI..."
                        className="flex-1 rounded-lg border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-100 placeholder:text-zinc-500 focus:border-indigo-500 focus:outline-none"
                      />
                      <button
                        type="submit"
                        disabled={aiLoading || !aiInput.trim()}
                        className="rounded-lg bg-indigo-600 px-3 py-2 text-white hover:bg-indigo-500 disabled:opacity-40"
                      >
                        <Send className="h-3.5 w-3.5" />
                      </button>
                    </form>
                  </>
                )}
              </div>
            )}

            {tab === "visualizer" && <TraceVisualizer trace={trace} />}
          </div>
        </div>

        {/* Right pane: Editor + Console */}
        <div className="flex flex-col overflow-hidden bg-zinc-950">
          <div className="flex-1 min-h-0">
            <MonacoEditor
              height="100%"
              language={language === "cpp" ? "cpp" : language}
              theme="vs-dark"
              value={code}
              onChange={(val) => setCode(val ?? "")}
              options={{
                fontSize: 13,
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                automaticLayout: true,
                tabSize: 4,
              }}
            />
          </div>

          {/* Bottom Console */}
          <div className="h-56 overflow-y-auto border-t border-zinc-800 bg-zinc-950 p-3">
            <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
              <div>
                <label className="mb-1 block text-[11px] font-medium uppercase tracking-wider text-zinc-500">
                  Custom Input (stdin)
                </label>
                <textarea
                  value={stdin}
                  onChange={(e) => setStdin(e.target.value)}
                  rows={5}
                  placeholder="Enter stdin for Run..."
                  className="w-full rounded-lg border border-zinc-800 bg-zinc-900/70 p-2 font-mono text-xs text-zinc-200 placeholder:text-zinc-600 focus:border-indigo-500 focus:outline-none"
                />
              </div>

              <div>
                <div className="mb-1 text-[11px] font-medium uppercase tracking-wider text-zinc-500">
                  Output / Verdict
                </div>
                <div className="min-h-[104px] rounded-lg border border-zinc-800 bg-zinc-900/70 p-2.5 font-mono text-xs">
                  {consoleError && <div className="text-rose-400">{consoleError}</div>}

                  {submission && (
                    <div className="space-y-1.5">
                      <div className="flex items-center gap-1.5">
                        {submission.status === "accepted" ? (
                          <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                        ) : (
                          <XCircle className="h-4 w-4 text-rose-400" />
                        )}
                        <span
                          className={`font-semibold uppercase ${
                            submission.status === "accepted" ? "text-emerald-400" : "text-rose-400"
                          }`}
                        >
                          {submission.status.replaceAll("_", " ")}
                        </span>
                      </div>
                      <div className="text-zinc-300">
                        Passed: {submission.passed_test_cases} / {submission.total_test_cases} tests
                      </div>
                      {submission.exec_time_ms != null && (
                        <div className="text-zinc-500">Avg runtime: {submission.exec_time_ms} ms</div>
                      )}
                      {submission.error_message && (
                        <pre className="whitespace-pre-wrap text-[11px] text-rose-300">
                          {submission.error_message}
                        </pre>
                      )}
                    </div>
                  )}

                  {execResult && !submission && (
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between text-[11px]">
                        <span
                          className={
                            execResult.status === "success" ? "text-emerald-400" : "text-rose-400"
                          }
                        >
                          {execResult.status.replaceAll("_", " ")}
                        </span>
                        <span className="text-zinc-500">{execResult.exec_time_ms} ms</span>
                      </div>
                      {execResult.stdout && (
                        <pre className="whitespace-pre-wrap text-zinc-100">{execResult.stdout}</pre>
                      )}
                      {execResult.stderr && (
                        <pre className="whitespace-pre-wrap text-rose-300">{execResult.stderr}</pre>
                      )}
                    </div>
                  )}

                  {!consoleError && !submission && !execResult && (
                    <span className="text-zinc-600">Run or submit your code to see output here.</span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
