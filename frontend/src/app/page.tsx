import Link from "next/link";
import {
  Activity,
  ArrowRight,
  Bot,
  Code2,
  Lightbulb,
  MessageSquareCode,
  Sparkles,
  Terminal,
} from "lucide-react";

const features = [
  {
    icon: Lightbulb,
    title: "Progressive 5-Level Hints",
    description:
      "Get nudged from conceptual direction to strategy, pseudocode, skeleton, and full walkthrough without premature spoilers.",
    accent: "text-amber-400 bg-amber-500/10 ring-amber-500/20",
  },
  {
    icon: Terminal,
    title: "Sandboxed Execution & Trace",
    description:
      "Run Python, C++, and Java directly against public & hidden test cases with step-by-step execution visualization.",
    accent: "text-emerald-400 bg-emerald-500/10 ring-emerald-500/20",
  },
  {
    icon: Bot,
    title: "LangGraph AI Tutor",
    description:
      "Explain problem constraints, review your code, analyze Big-O complexity, and uncover missed edge cases.",
    accent: "text-indigo-400 bg-indigo-500/10 ring-indigo-500/20",
  },
  {
    icon: MessageSquareCode,
    title: "Mock Technical Interviews",
    description:
      "Practice realistic back-and-forth DSA interviews with live code review and 5-dimension hiring scorecards.",
    accent: "text-violet-400 bg-violet-500/10 ring-violet-500/20",
  },
  {
    icon: Activity,
    title: "Adaptive Skill Analytics",
    description:
      "Track topic mastery, streaks, hint dependency, and get personalized problem recommendations tailored to weak spots.",
    accent: "text-cyan-400 bg-cyan-500/10 ring-cyan-500/20",
  },
  {
    icon: Code2,
    title: "24 Curated DSA Problems",
    description:
      "Arrays, hashing, DP, sliding window, graphs, trees, and intervals — seeded with starter code and edge-case tests.",
    accent: "text-rose-400 bg-rose-500/10 ring-rose-500/20",
  },
];

export default function HomePage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24">
      <div className="mx-auto max-w-3xl text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
          <Sparkles className="h-3.5 w-3.5" />
          FastAPI · Next.js · LangGraph · PostgreSQL · Redis
        </div>

        <h1 className="text-4xl font-bold tracking-tight text-white sm:text-6xl">
          Master DSA with an{" "}
          <span className="bg-gradient-to-r from-indigo-400 via-violet-400 to-cyan-400 bg-clip-text text-transparent">
            AI Coach
          </span>{" "}
          that teaches, not spoils.
        </h1>

        <p className="mt-6 text-base leading-7 text-zinc-400 sm:text-lg">
          AlgoFlow pairs a full coding workspace and step-by-step execution visualizer with progressive
          hints, LangGraph-orchestrated code reviews, and realistic mock interviews.
        </p>

        <div className="mt-9 flex flex-wrap items-center justify-center gap-3">
          <Link
            href="/problems"
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white shadow-lg shadow-indigo-500/20 transition hover:bg-indigo-500"
          >
            Start Practicing
            <ArrowRight className="h-4 w-4" />
          </Link>
          <Link
            href="/interviews"
            className="inline-flex items-center gap-2 rounded-lg border border-zinc-800 bg-zinc-900 px-5 py-2.5 text-sm font-medium text-zinc-200 transition hover:border-zinc-700 hover:bg-zinc-800"
          >
            Try Mock Interview
          </Link>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium text-zinc-400 transition hover:text-zinc-100"
          >
            View Analytics
          </Link>
        </div>
      </div>

      <div className="mt-20 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {features.map(({ icon: Icon, title, description, accent }) => (
          <div
            key={title}
            className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-5 transition hover:border-zinc-700 hover:bg-zinc-900/70"
          >
            <div className={`mb-4 flex h-9 w-9 items-center justify-center rounded-lg ring-1 ${accent}`}>
              <Icon className="h-4 w-4" />
            </div>
            <h3 className="text-sm font-semibold text-zinc-100">{title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-zinc-400">{description}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
