import type {
  AnalyticsDashboard,
  ExecuteResponse,
  InsightsData,
  InterviewDetail,
  InterviewFeedback,
  InterviewSummary,
  ProblemDetail,
  ProblemListItem,
  Submission,
  TestCase,
  TokenResponse,
  User,
} from "@/types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

const TOKEN_KEY = "algoflow_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      detail = body.detail || body.message || detail;
    } catch {
      // ignore json parse failure
    }
    throw new ApiError(detail, res.status);
  }

  return res.json() as Promise<T>;
}

export const api = {
  // Auth
  register: (body: { email: string; username: string; password: string; full_name?: string }) =>
    request<TokenResponse>("/api/v1/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body: { email: string; password: string }) =>
    request<TokenResponse>("/api/v1/auth/login", { method: "POST", body: JSON.stringify(body) }),
  me: () => request<User>("/api/v1/auth/me"),

  // Problems
  listProblems: (params?: { difficulty?: string; topic?: string; search?: string }) => {
    const sp = new URLSearchParams();
    if (params?.difficulty) sp.set("difficulty", params.difficulty);
    if (params?.topic) sp.set("topic", params.topic);
    if (params?.search) sp.set("search", params.search);
    const qs = sp.toString();
    return request<ProblemListItem[]>(`/api/v1/problems${qs ? `?${qs}` : ""}`);
  },
  listTopics: () => request<{ topics: string[] }>("/api/v1/problems/topics/all"),
  getProblem: (slug: string) => request<ProblemDetail>(`/api/v1/problems/${slug}`),
  getTestCases: (slug: string) => request<TestCase[]>(`/api/v1/problems/${slug}/test-cases`),

  // Execution & Submissions
  runCode: (body: {
    code: string;
    language: string;
    input_data: string;
    problem_id?: string;
    generate_trace?: boolean;
  }) => request<ExecuteResponse>("/api/v1/execution/run", { method: "POST", body: JSON.stringify(body) }),
  startAttempt: (problemId: string) =>
    request<{ attempt_id: string }>(`/api/v1/submissions/attempts?problem_id=${encodeURIComponent(problemId)}`, {
      method: "POST",
    }),
  submit: (body: { problem_id: string; code: string; language: string; attempt_id?: string }) =>
    request<Submission>("/api/v1/submissions", { method: "POST", body: JSON.stringify(body) }),
  listSubmissions: (problemId?: string) =>
    request<Submission[]>(`/api/v1/submissions${problemId ? `?problem_id=${encodeURIComponent(problemId)}` : ""}`),

  // Hints
  requestHint: (body: { attempt_id: string; problem_id: string; current_code?: string }) =>
    request<{ level: number; hint: string; is_final: boolean; next_level_available: boolean }>(
      "/api/v1/hints/request",
      { method: "POST", body: JSON.stringify(body) }
    ),
  hintHistory: (attemptId: string) =>
    request<{ hints: Array<{ level: number; text: string; requested_at: string }>; current_level: number; max_level: number }>(
      `/api/v1/hints/${attemptId}/history`
    ),

  // AI
  aiStatus: () => request<{ provider: string; configured: boolean; mode: string }>("/api/v1/ai/status"),
  aiChat: (body: { message: string; problem_id?: string; code?: string; language?: string; session_id?: string }) =>
    request<{ response: string; agent: string; session_id: string; metadata?: Record<string, unknown> }>(
      "/api/v1/ai/chat",
      { method: "POST", body: JSON.stringify(body) }
    ),
  explainProblem: (body: { problem_id: string; level?: string }) =>
    request<Record<string, unknown>>("/api/v1/ai/explain-problem", { method: "POST", body: JSON.stringify(body) }),
  reviewCode: (body: { code: string; language: string; problem_id?: string }) =>
    request<Record<string, unknown>>("/api/v1/ai/review-code", { method: "POST", body: JSON.stringify(body) }),
  analyzeComplexity: (body: { code: string; language: string }) =>
    request<Record<string, unknown>>("/api/v1/ai/analyze-complexity", { method: "POST", body: JSON.stringify(body) }),
  generateEdgeCases: (body: { code: string; language: string; problem_id?: string }) =>
    request<{ edge_cases: Array<{ label: string; input: string; expected_output: string; why: string }> }>(
      "/api/v1/ai/generate-edge-cases",
      { method: "POST", body: JSON.stringify(body) }
    ),

  // Interviews
  listInterviews: () => request<InterviewSummary[]>("/api/v1/interviews"),
  startInterview: (body: { problem_id: string; language: string }) =>
    request<{ interview_id: string; opening_message: string; problem_title: string; problem_slug: string }>(
      "/api/v1/interviews",
      { method: "POST", body: JSON.stringify(body) }
    ),
  getInterview: (id: string) => request<InterviewDetail>(`/api/v1/interviews/${id}`),
  sendInterviewMessage: (id: string, body: { message: string; code?: string }) =>
    request<{ response: string }>(`/api/v1/interviews/${id}/message`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  endInterview: (id: string, finalCode?: string) =>
    request<{ feedback_id: string; evaluation: InterviewFeedback }>(`/api/v1/interviews/${id}/end`, {
      method: "POST",
      body: JSON.stringify({ final_code: finalCode }),
    }),

  // Analytics
  dashboard: () => request<AnalyticsDashboard>("/api/v1/analytics/dashboard"),
  insights: () => request<InsightsData>("/api/v1/analytics/insights"),
  refreshRecommendations: () =>
    request<{ generated: number; recommendations: unknown[] }>("/api/v1/analytics/refresh-recommendations", {
      method: "POST",
    }),
  dismissRecommendation: (recId: string) =>
    request<{ status: string }>(`/api/v1/analytics/recommendations/${recId}/dismiss`, { method: "POST" }),
};
