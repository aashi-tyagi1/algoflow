"use client";

import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from "lucide-react";
import type { ExecutionTrace } from "@/types";

export function TraceVisualizer({ trace }: { trace: ExecutionTrace | null }) {
  const [stepIndex, setStepIndex] = useState(0);
  const [playing, setPlaying] = useState(false);

  const steps = trace?.steps || [];

  useEffect(() => {
    setStepIndex(0);
    setPlaying(false);
  }, [trace]);

  useEffect(() => {
    if (!playing || steps.length <= 1) return;
    const timer = setInterval(() => {
      setStepIndex((prev) => {
        if (prev >= steps.length - 1) {
          setPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 900);
    return () => clearInterval(timer);
  }, [playing, steps.length]);

  if (!trace || steps.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-zinc-800 bg-zinc-900/40 p-8 text-center">
        <p className="text-sm font-medium text-zinc-300">No execution trace yet</p>
        <p className="mt-1 max-w-xs text-xs text-zinc-500">
          Click <span className="font-medium text-zinc-300">Run + Trace</span> in the editor to step through
          variables, loops, and data structures visually.
        </p>
      </div>
    );
  }

  const current = steps[Math.min(stepIndex, steps.length - 1)];
  const arrayValues = current.data_structure?.state?.values;
  const arrayName = current.data_structure?.state?.name || "array";
  const highlights = new Set(current.highlight_indices || []);
  const variables = Object.entries(current.variables || {});

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="rounded-md bg-indigo-500/15 px-2 py-0.5 text-xs font-medium text-indigo-300 ring-1 ring-indigo-500/30">
            {trace.algorithm_type.replaceAll("_", " ")}
          </span>
          {trace.source && (
            <span className="text-[11px] text-zinc-500">source: {trace.source}</span>
          )}
        </div>
        <span className="font-mono text-xs text-zinc-400">
          Step {stepIndex + 1} / {steps.length}
        </span>
      </div>

      {/* Step description */}
      <div className="rounded-lg border border-zinc-800 bg-zinc-900/80 p-3">
        <p className="font-mono text-xs text-zinc-200">{current.description}</p>
      </div>

      {/* Array visualization */}
      {Array.isArray(arrayValues) && arrayValues.length > 0 && (
        <div className="space-y-2 rounded-lg border border-zinc-800 bg-zinc-900/40 p-3">
          <div className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">{arrayName}</div>
          <div className="flex flex-wrap gap-1.5">
            {arrayValues.map((val, idx) => {
              const active = highlights.has(idx);
              return (
                <div key={idx} className="flex flex-col items-center gap-1">
                  <div
                    className={`flex h-10 min-w-[2.5rem] items-center justify-center rounded-md border px-2 font-mono text-xs font-medium transition-colors ${
                      active
                        ? "border-indigo-400 bg-indigo-500/20 text-indigo-200"
                        : "border-zinc-700 bg-zinc-900 text-zinc-200"
                    }`}
                  >
                    {typeof val === "object" ? JSON.stringify(val) : String(val)}
                  </div>
                  <span className={`font-mono text-[10px] ${active ? "text-indigo-400" : "text-zinc-500"}`}>
                    {idx}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Variables snapshot */}
      <div className="rounded-lg border border-zinc-800 bg-zinc-900/40 p-3">
        <div className="mb-2 text-[11px] font-medium uppercase tracking-wider text-zinc-500">Variables</div>
        {variables.length === 0 ? (
          <p className="text-xs text-zinc-500">No local variables captured on this step.</p>
        ) : (
          <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
            {variables.map(([k, v]) => (
              <div
                key={k}
                className="flex items-center justify-between rounded border border-zinc-800/80 bg-zinc-950/60 px-2.5 py-1.5 font-mono text-xs"
              >
                <span className="text-zinc-400">{k}</span>
                <span className="max-w-[160px] truncate text-emerald-300">
                  {typeof v === "object" ? JSON.stringify(v) : String(v)}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Controls */}
      <div className="space-y-2">
        <input
          type="range"
          min={0}
          max={Math.max(0, steps.length - 1)}
          value={stepIndex}
          onChange={(e) => {
            setPlaying(false);
            setStepIndex(Number(e.target.value));
          }}
          className="w-full accent-indigo-500"
        />
        <div className="flex items-center justify-center gap-2">
          <button
            onClick={() => {
              setPlaying(false);
              setStepIndex(0);
            }}
            className="rounded-md border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-300 hover:bg-zinc-800"
            title="Reset"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
          <button
            onClick={() => {
              setPlaying(false);
              setStepIndex((i) => Math.max(0, i - 1));
            }}
            disabled={stepIndex === 0}
            className="rounded-md border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-300 hover:bg-zinc-800 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <button
            onClick={() => {
              if (stepIndex >= steps.length - 1) setStepIndex(0);
              setPlaying((p) => !p);
            }}
            className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-500"
          >
            {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
            {playing ? "Pause" : "Play"}
          </button>
          <button
            onClick={() => {
              setPlaying(false);
              setStepIndex((i) => Math.min(steps.length - 1, i + 1));
            }}
            disabled={stepIndex >= steps.length - 1}
            className="rounded-md border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-300 hover:bg-zinc-800 disabled:opacity-40"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      {trace.final_result !== undefined && trace.final_result !== "" && (
        <div className="rounded-lg border border-emerald-500/20 bg-emerald-500/5 px-3 py-2 text-xs">
          <span className="text-zinc-400">Final output: </span>
          <span className="font-mono text-emerald-300">{trace.final_result}</span>
        </div>
      )}
    </div>
  );
}
