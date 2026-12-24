"""
Execution Trace Engine

Converts code + execution result into a structured step-by-step trace
for algorithm visualization.
- Uses AI trace generation when an LLM API key is configured.
- Uses an isolated subprocess with Python `sys.settrace` instrumentation
  as a real deterministic fallback for Python code.
"""

import asyncio
import json
import os
import re
import sys
import tempfile

from app.ai.llm import get_llm_client
from app.core.config import settings


_PY_TRACER_SCRIPT = r'''
import io, json, sys
from contextlib import redirect_stdout

code_path = sys.argv[1]
input_data = sys.stdin.read()
max_steps = 30
algo_type = sys.argv[2]

with open(code_path, "r", encoding="utf-8") as f:
    source = f.read()
source_lines = source.splitlines()

def safe_serialize(val):
    if isinstance(val, (int, float, bool, str)) or val is None:
        return val
    if isinstance(val, (list, tuple)):
        return [safe_serialize(v) for v in list(val)[:25]]
    if isinstance(val, dict):
        return {str(k): safe_serialize(v) for k, v in list(val.items())[:25]}
    if isinstance(val, set):
        return [safe_serialize(v) for v in list(val)[:25]]
    return repr(val)[:80]

steps = []
captured = io.StringIO()

def tracer(frame, event, arg):
    if frame.f_code.co_filename != code_path:
        return None
    if event == "line" and len(steps) < max_steps:
        lineno = frame.f_lineno
        line_text = source_lines[lineno - 1].strip() if 0 < lineno <= len(source_lines) else ""
        if not line_text or line_text.startswith("#"):
            return tracer
        local_vars = {
            k: safe_serialize(v)
            for k, v in frame.f_locals.items()
            if not k.startswith("__") and not callable(v)
        }
        array_state = {}
        highlight_indices = []
        for k, v in local_vars.items():
            if isinstance(v, list) and not array_state:
                array_state = {"name": k, "values": v}
            elif isinstance(v, int) and k in {"i", "j", "l", "r", "left", "right", "low", "high", "mid"}:
                highlight_indices.append(v)
        steps.append({
            "step": len(steps) + 1,
            "line": lineno,
            "description": f"Line {lineno}: {line_text}",
            "variables": local_vars,
            "data_structure": {"type": "array" if array_state else algo_type, "state": array_state},
            "highlight_indices": highlight_indices,
            "event": "update",
        })
    return tracer

try:
    compiled = compile(source, code_path, "exec")
    sys.stdin = io.StringIO(input_data)
    ns = {"__name__": "__main__"}
    sys.settrace(tracer)
    with redirect_stdout(captured):
        exec(compiled, ns)
    sys.settrace(None)
    print(json.dumps({
        "algorithm_type": algo_type,
        "input": {"raw": input_data},
        "steps": steps,
        "final_result": captured.getvalue().strip(),
        "source": "python_settrace",
    }))
except Exception as exc:
    sys.settrace(None)
    sys.exit(1)
'''


async def generate_execution_trace(
    code: str,
    language: str,
    input_data: str,
    stdout: str,
    problem_id: str | None = None,
) -> dict:
    """Generate a structured visualization trace from code."""
    algo_type = detect_algorithm_type(code)
    llm = get_llm_client()

    if llm.is_configured():
        prompt = f"""You are an algorithm visualization engine.
Analyze this {language} code and generate a step-by-step execution trace for visualization.

Code:
```{language}
{code}
```

Input: {input_data}
Output: {stdout}
Detected Algorithm Type: {algo_type}

Generate a JSON trace with this exact structure:
{{
  "algorithm_type": "{algo_type}",
  "input": {{}},
  "steps": [
    {{
      "step": 1,
      "description": "brief description of what happens",
      "variables": {{"var_name": "value"}},
      "data_structure": {{
        "type": "array|stack|queue|linked_list|tree|graph|two_pointers|binary_search",
        "state": {{}}
      }},
      "highlight_indices": [],
      "event": "comparison|swap|push|pop|enqueue|dequeue|visit|update"
    }}
  ],
  "final_result": "{stdout.strip()[:200]}"
}}

Generate 5-15 meaningful steps. Be precise with variable names from the actual code.
Return ONLY valid JSON, no markdown."""

        try:
            response = await llm.generate(prompt)
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                trace = json.loads(json_match.group())
                if isinstance(trace, dict) and isinstance(trace.get("steps"), list):
                    return trace
        except Exception:
            pass

    if language == "python":
        py_trace = await _trace_python_subprocess(code, input_data, algo_type)
        if py_trace:
            return py_trace

    return {
        "algorithm_type": algo_type,
        "input": {"raw": input_data},
        "steps": [
            {
                "step": 1,
                "description": f"Executed {language} program successfully",
                "variables": {},
                "data_structure": {"type": "array", "state": {}},
                "highlight_indices": [],
                "event": "complete",
            }
        ],
        "final_result": stdout.strip(),
        "source": "fallback",
    }


async def _trace_python_subprocess(code: str, input_data: str, algo_type: str) -> dict | None:
    """Run Python tracing inside an isolated subprocess with a timeout."""
    with tempfile.TemporaryDirectory(prefix="algoflow_trace_") as tmpdir:
        code_path = os.path.join(tmpdir, "solution.py")
        tracer_path = os.path.join(tmpdir, "tracer.py")
        with open(code_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(tracer_path, "w", encoding="utf-8") as f:
            f.write(_PY_TRACER_SCRIPT)

        proc = None
        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable,
                tracer_path,
                code_path,
                algo_type,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=tmpdir,
            )
            stdout, _ = await asyncio.wait_for(
                proc.communicate(input=input_data.encode("utf-8")),
                timeout=min(5, settings.EXECUTION_TIMEOUT_SECONDS),
            )
            if proc.returncode == 0 and stdout:
                data = json.loads(stdout.decode("utf-8", errors="replace"))
                if data.get("steps"):
                    return data
        except Exception:
            if proc is not None:
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass
    return None


def detect_algorithm_type(code: str) -> str:
    """Heuristically detect the type of algorithm from code patterns."""
    code_lower = code.lower()

    patterns = {
        "binary_search": ["low", "high", "mid", "binary", "bsearch"],
        "two_pointers": ["left", "right", "two.*pointer", r"l,\s*r"],
        "sliding_window": ["window", "sliding", "max_len", "min_len"],
        "stack": ["stack", "push", "pop", r"s\.top\(\)"],
        "queue": ["queue", "bfs", "enqueue", "dequeue", r"q\.front"],
        "bfs": ["bfs", "queue", "visited", "level"],
        "dfs": ["dfs", "recursion", "recursive", "visited"],
        "dynamic_programming": [r"dp\[", "memo", "dp =", "cache"],
        "linked_list": ["listnode", "next", "head", "node"],
        "sorting": [r"sort\(", "qsort", "merge", "bubble"],
        "hashing": ["unordered_map", "hash", "dict", "map"],
    }

    scores = {}
    for algo, keywords in patterns.items():
        score = sum(1 for kw in keywords if re.search(kw, code_lower))
        if score > 0:
            scores[algo] = score

    if scores:
        return max(scores, key=scores.get)
    return "general"
