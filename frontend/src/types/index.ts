export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  current_streak: number;
  longest_streak: number;
  problems_solved: number;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  username: string;
  email: string;
}

export interface ProblemListItem {
  id: string;
  title: string;
  slug: string;
  difficulty: "easy" | "medium" | "hard" | string;
  topic_tags: string[];
  acceptance_rate: number | null;
}

export interface ProblemDetail extends ProblemListItem {
  statement: string;
  constraints: string;
  examples: Array<{ input: string; output: string; explanation?: string }>;
  expected_time_complexity: string | null;
  expected_space_complexity: string | null;
  supported_languages: string[];
  starter_code: Record<string, string>;
  created_at: string;
}

export interface TestCase {
  id: string;
  input_data: string;
  expected_output: string;
  is_hidden: boolean;
  label: string | null;
}

export interface TraceStep {
  step: number;
  line?: number;
  description: string;
  variables: Record<string, unknown>;
  data_structure?: {
    type?: string;
    state?: { name?: string; values?: unknown[] } & Record<string, unknown>;
  };
  highlight_indices?: number[];
  event?: string;
}

export interface ExecutionTrace {
  algorithm_type: string;
  input?: Record<string, unknown>;
  steps: TraceStep[];
  final_result?: string;
  source?: string;
}

export interface ExecuteResponse {
  run_id: string;
  stdout: string;
  stderr: string;
  exit_code: number;
  exec_time_ms: number;
  memory_kb: number;
  status: string;
  trace: ExecutionTrace | null;
}

export interface Submission {
  id: string;
  problem_id: string;
  language: string;
  status: string;
  exec_time_ms: number | null;
  memory_kb: number | null;
  passed_test_cases: number;
  total_test_cases: number;
  error_message: string | null;
  created_at: string;
}

export interface HintItem {
  level: number;
  text: string;
  requested_at?: string;
}

export interface InterviewSummary {
  id: string;
  problem_id: string;
  problem_title: string;
  problem_difficulty: string;
  language: string;
  status: string;
  overall_score: number | null;
  started_at: string;
  ended_at: string | null;
}

export interface InterviewMessageItem {
  role: "interviewer" | "candidate";
  content: string;
  code?: string | null;
  ts?: string;
}

export interface InterviewFeedback {
  overall_score: number;
  problem_solving: number;
  dsa_knowledge: number;
  communication: number;
  complexity_analysis: number;
  debugging: number;
  strengths: string | null;
  weaknesses: string | null;
  recommendation: string | null;
  verdict?: string;
}

export interface InterviewDetail {
  id: string;
  problem_id: string;
  problem_title: string;
  problem_slug: string;
  problem_difficulty: string;
  problem_statement: string;
  starter_code: Record<string, string>;
  language: string;
  status: string;
  transcript: InterviewMessageItem[];
  final_code: string | null;
  started_at: string;
  ended_at: string | null;
  feedback: InterviewFeedback | null;
}

export interface SkillProfile {
  topic: string;
  problems_attempted: number;
  problems_solved: number;
  success_rate: number;
  avg_hints_requested: number;
}

export interface RecommendationItem {
  id?: string;
  problem_id: string;
  title: string;
  slug: string;
  difficulty: string;
  reason: string;
  weak_topic: string | null;
}

export interface AnalyticsDashboard {
  total_solved: number;
  current_streak: number;
  longest_streak: number;
  topic_breakdown: SkillProfile[];
  recent_submissions: Submission[];
  recommendations: RecommendationItem[];
}

export interface InsightsData {
  summary: string;
  strongest_areas: string[];
  weakest_areas: string[];
  patterns: string[];
  encouragement: string;
  next_milestone: string;
}
