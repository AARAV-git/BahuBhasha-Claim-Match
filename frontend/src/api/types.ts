export interface ApiErrorBody {
  error: {
    code: "bad_input" | "rate_limited" | "model_unavailable" | string;
    message: string;
  };
}

export interface LanguageInfo {
  code: string;
  name: string;
  native_name: string;
  script: string;
  script_name: string;
}

export interface HealthStatus {
  ok: boolean;
  db_loaded: boolean;
  indexed_vectors: number;
  model_reachable: boolean;
  mode: "live" | "demo";
}

export interface MatchItem {
  sentence_id: number;
  lang_code: string;
  lang_name: string;
  native_name: string;
  script: string;
  domain: string;
  text: string;
  score: number;
  threshold_used: number;
  threshold_source: string;
  passed: boolean;
  flags: string[];
}

export interface SearchResponse {
  query: string;
  detected_script: string;
  query_lang: string;
  guessed_lang: string;
  model_calls_made: number;
  matches: MatchItem[];
}

export interface UserItem {
  id: number;
  text: string;
  lang: string;
  script: string;
  cluster_id: number;
  ts: string;
}

export interface StoryAddResponse {
  cluster_id: number;
  is_new_story: boolean;
  similarity: number;
  languages: string[];
  items: UserItem[];
}

export interface StoryGroup {
  cluster_id: number;
  language_count: number;
  languages: string[];
  item_count: number;
  items: UserItem[];
}

export interface CallLogRow {
  ts: string;
  purpose: string;
  n_texts: number;
  latency_ms: number;
  status: number;
  retries: number;
  cache_hit: number;
}

export interface CallsSummary {
  total_calls: number;
  network_calls: number;
  cache_hits: number;
  total_texts: number;
  avg_latency_ms: number;
  cached_vectors: number;
}

export interface EvalSummary {
  run_id: string;
  headline: Record<string, number>;
  per_language: Array<{ lang_code: string; [metric: string]: string | number }>;
}

export interface EvalMatrix {
  metric: string;
  languages: string[];
  cells: Record<string, number>;
}

export interface HardNegativeCategory {
  type: string;
  count: number;
  model_only_accuracy: number;
  with_checks_accuracy: number;
}

export interface FailureCase {
  category: string;
  lang_a: string;
  lang_b: string;
  text_a: string;
  text_b: string;
  score: number;
  threshold: number;
  flags: string[];
  explanation: string;
}

export interface DemoExample {
  id: string;
  label: string;
  lang: string;
  script: string;
  note: string;
  query: string;
  response: SearchResponse;
}
