"""
Sandboxed Code Execution Engine — Subprocess Backend

Supports C++, Python, Java.
Compiles once for multi-test-case submissions, enforces timeouts and output
size limits, and produces structured execution results + optional traces.

NOTE: For untrusted multi-tenant production traffic, switch EXECUTOR_BACKEND
to "docker" or "judge0" for kernel-level isolation.
"""

import asyncio
import json
import os
import tempfile
import time
import uuid
from typing import AsyncGenerator

from app.core.config import settings
from app.core.redis import exec_state_key, get_redis


LANGUAGE_CONFIG = {
    "cpp": {
        "filename": "solution.cpp",
        "compile_cmd": ["g++", "-O2", "-std=c++17", "-o", "solution", "solution.cpp"],
        "run_cmd": ["./solution"],
        "compiled": True,
    },
    "python": {
        "filename": "solution.py",
        "compile_cmd": None,
        "run_cmd": ["python3", "solution.py"],
        "compiled": False,
    },
    "java": {
        "filename": "Solution.java",
        "compile_cmd": ["javac", "Solution.java"],
        "run_cmd": ["java", "-Xmx256m", "Solution"],
        "compiled": True,
    },
}

MAX_OUTPUT_BYTES = 1024 * 64  # 64 KB


async def execute_code(
    code: str,
    language: str,
    input_data: str = "",
    generate_trace: bool = False,
    problem_id: str | None = None,
) -> dict:
    """Execute code safely and return structured result."""
    run_id = str(uuid.uuid4())
    lang_cfg = LANGUAGE_CONFIG.get(language)
    if not lang_cfg:
        return _error_result(run_id, f"Unsupported language: {language}")

    with tempfile.TemporaryDirectory(prefix="algoflow_") as tmpdir:
        src_path = os.path.join(tmpdir, lang_cfg["filename"])
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(code)

        # ── Compile ────────────────────────────────────────────────
        if lang_cfg["compiled"] and lang_cfg["compile_cmd"]:
            compile_result = await _run_subprocess(
                cmd=lang_cfg["compile_cmd"],
                cwd=tmpdir,
                input_data="",
                timeout=15,
            )
            if compile_result["exit_code"] != 0:
                return {
                    "run_id": run_id,
                    "stdout": "",
                    "stderr": compile_result["stderr"][:MAX_OUTPUT_BYTES],
                    "exit_code": compile_result["exit_code"],
                    "exec_time_ms": 0.0,
                    "memory_kb": 0.0,
                    "status": "compilation_error",
                    "trace": None,
                }

        # ── Execute ────────────────────────────────────────────────
        exec_result = await _run_subprocess(
            cmd=lang_cfg["run_cmd"],
            cwd=tmpdir,
            input_data=input_data,
            timeout=settings.EXECUTION_TIMEOUT_SECONDS,
        )

        status = _determine_status(exec_result)

        result = {
            "run_id": run_id,
            "stdout": exec_result["stdout"][:MAX_OUTPUT_BYTES],
            "stderr": exec_result["stderr"][:MAX_OUTPUT_BYTES],
            "exit_code": exec_result["exit_code"],
            "exec_time_ms": exec_result["exec_time_ms"],
            "memory_kb": exec_result.get("memory_kb", 0.0),
            "status": status,
            "trace": None,
        }

        # ── Trace generation ───────────────────────────────────────
        if generate_trace and status == "success":
            from app.execution.trace_engine import generate_execution_trace
            result["trace"] = await generate_execution_trace(
                code=code,
                language=language,
                input_data=input_data,
                stdout=result["stdout"],
                problem_id=problem_id,
            )

        # Best-effort cache for WebSocket / trace retrieval
        await _cache_run_result(run_id, result)
        return result


async def run_submission(
    code: str,
    language: str,
    test_cases: list[dict],
) -> dict:
    """Compile once and run code against all test cases, returning a judge verdict."""
    lang_cfg = LANGUAGE_CONFIG.get(language)
    if not lang_cfg:
        return {
            "status": "runtime_error",
            "passed": 0,
            "total": len(test_cases),
            "error_message": f"Unsupported language: {language}",
            "exec_time_ms": 0.0,
            "memory_kb": 0.0,
        }

    total = len(test_cases)
    if total == 0:
        return {
            "status": "runtime_error",
            "passed": 0,
            "total": 0,
            "error_message": "No test cases configured for this problem.",
            "exec_time_ms": 0.0,
            "memory_kb": 0.0,
        }

    passed = 0
    errors: list[dict] = []
    exec_times: list[float] = []

    with tempfile.TemporaryDirectory(prefix="algoflow_sub_") as tmpdir:
        src_path = os.path.join(tmpdir, lang_cfg["filename"])
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(code)

        # Compile ONCE for all test cases
        if lang_cfg["compiled"] and lang_cfg["compile_cmd"]:
            compile_result = await _run_subprocess(
                cmd=lang_cfg["compile_cmd"],
                cwd=tmpdir,
                input_data="",
                timeout=15,
            )
            if compile_result["exit_code"] != 0:
                return {
                    "status": "compilation_error",
                    "passed": 0,
                    "total": total,
                    "error_message": compile_result["stderr"][:500],
                    "exec_time_ms": 0.0,
                    "memory_kb": 0.0,
                }

        for tc in test_cases:
            exec_result = await _run_subprocess(
                cmd=lang_cfg["run_cmd"],
                cwd=tmpdir,
                input_data=tc["input"],
                timeout=settings.EXECUTION_TIMEOUT_SECONDS,
            )
            exec_times.append(exec_result["exec_time_ms"])
            status = _determine_status(exec_result)

            if status == "timeout":
                return {
                    "status": "time_limit_exceeded",
                    "passed": passed,
                    "total": total,
                    "error_message": "Time limit exceeded",
                    "exec_time_ms": float(settings.EXECUTION_TIMEOUT_SECONDS * 1000),
                    "memory_kb": 0.0,
                }

            if status == "runtime_error":
                return {
                    "status": "runtime_error",
                    "passed": passed,
                    "total": total,
                    "error_message": (exec_result["stderr"] or f"Exit code {exec_result['exit_code']}")[:500],
                    "exec_time_ms": round(sum(exec_times) / len(exec_times), 2),
                    "memory_kb": 0.0,
                }

            actual = exec_result["stdout"].strip()
            expected = tc["expected"].strip()
            if actual == expected:
                passed += 1
            else:
                errors.append({
                    "input": tc["input"][:200],
                    "expected": expected[:200],
                    "actual": actual[:200],
                })

    status = "accepted" if passed == total else "wrong_answer"
    avg_time = sum(exec_times) / len(exec_times) if exec_times else 0.0

    return {
        "status": status,
        "passed": passed,
        "total": total,
        "error_message": json.dumps(errors[0]) if errors else None,
        "exec_time_ms": round(avg_time, 2),
        "memory_kb": 0.0,
    }


async def stream_execution(run_id: str) -> AsyncGenerator[dict, None]:
    """Stream cached execution result/status for a given run_id."""
    try:
        redis_client = await get_redis()
        cached = await redis_client.get(exec_state_key(run_id))
        if cached:
            data = json.loads(cached)
            yield {"type": "status", "run_id": run_id, "status": data.get("status"), "result": data}
            return
    except Exception:
        pass
    yield {"type": "status", "run_id": run_id, "message": "Execution complete"}


async def _cache_run_result(run_id: str, result: dict) -> None:
    try:
        redis_client = await get_redis()
        await redis_client.setex(exec_state_key(run_id), 600, json.dumps(result))
    except Exception:
        # Redis is optional for standalone execution
        pass


# ── Internal helpers ───────────────────────────────────────────────────────────

async def _run_subprocess(cmd: list[str], cwd: str, input_data: str, timeout: int) -> dict:
    start = time.perf_counter()
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=input_data.encode("utf-8")),
            timeout=timeout,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000

        return {
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
            "exit_code": proc.returncode if proc.returncode is not None else -1,
            "exec_time_ms": round(elapsed_ms, 2),
        }

    except asyncio.TimeoutError:
        if proc is not None:
            try:
                proc.kill()
                await proc.wait()
            except Exception:
                pass
        return {
            "stdout": "",
            "stderr": "Time limit exceeded",
            "exit_code": -1,
            "exec_time_ms": float(timeout * 1000),
            "timed_out": True,
        }

    except Exception as e:
        return {
            "stdout": "",
            "stderr": str(e),
            "exit_code": -1,
            "exec_time_ms": 0.0,
        }


def _determine_status(exec_result: dict) -> str:
    if exec_result.get("timed_out"):
        return "timeout"
    if exec_result["exit_code"] == 0:
        return "success"
    return "runtime_error"


def _error_result(run_id: str, message: str) -> dict:
    return {
        "run_id": run_id,
        "stdout": "",
        "stderr": message,
        "exit_code": -1,
        "exec_time_ms": 0.0,
        "memory_kb": 0.0,
        "status": "error",
        "trace": None,
    }
