import type {
  ApiErrorBody,
  CallLogRow,
  CallsSummary,
  DemoExample,
  EvalMatrix,
  EvalSummary,
  FailureCase,
  HardNegativeCategory,
  HealthStatus,
  LanguageInfo,
  SearchResponse,
  StoryAddResponse,
  StoryGroup,
} from "./types";

export class ApiClientError extends Error {
  code: string;
  status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.code = code;
    this.status = status;
  }
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), 15000);
  try {
    const res = await fetch(url, {
      ...init,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
      },
    });
    const data = await res.json();
    if (!res.ok) {
      const errBody = data as Partial<ApiErrorBody>;
      const code = errBody.error?.code ?? `http_${res.status}`;
      const message =
        errBody.error?.message ??
        (res.status === 429
          ? "Param 2 API is busy (429). Please retry in a moment."
          : "Request failed. Please check your input.");
      throw new ApiClientError(code, message, res.status);
    }
    return data as T;
  } catch (err) {
    if (err instanceof ApiClientError) throw err;
    throw new ApiClientError("network_error", "Backend unreachable; using saved demo data.", 503);
  } finally {
    window.clearTimeout(timer);
  }
}

export const api = {
  health: () => requestJson<HealthStatus>("/api/health"),
  languages: () => requestJson<{ languages: LanguageInfo[]; scripts: Record<string, string> }>("/api/languages"),
  search: (text: string, topK = 10, queryLang?: string, threshold?: number) =>
    requestJson<SearchResponse>("/api/search", {
      method: "POST",
      body: JSON.stringify({
        text,
        top_k: topK,
        query_lang: queryLang && queryLang !== "auto" ? queryLang : null,
        threshold: threshold ?? null,
      }),
    }),
  addStoryItem: (text: string, queryLang?: string) =>
    requestJson<StoryAddResponse>("/api/items", {
      method: "POST",
      body: JSON.stringify({
        text,
        query_lang: queryLang && queryLang !== "auto" ? queryLang : null,
      }),
    }),
  stories: () => requestJson<{ stories: StoryGroup[] }>("/api/stories"),
  thresholds: () =>
    requestJson<{ thresholds: Array<{ lang_a: string; lang_b: string; threshold: number; dev_metric: number }>; global_threshold: number }>("/api/thresholds"),
  evalSummary: () => requestJson<EvalSummary>("/api/eval/summary"),
  evalMatrix: (metric = "top1") => requestJson<EvalMatrix>(`/api/eval/matrix?metric=${encodeURIComponent(metric)}`),
  evalHardNegatives: () => requestJson<{ categories: HardNegativeCategory[] }>("/api/eval/hard-negatives"),
  evalFailures: () => requestJson<{ failures: FailureCase[] }>("/api/eval/failures"),
  calls: (limit = 200) => requestJson<{ calls: CallLogRow[] }>(`/api/calls?limit=${limit}`),
  callsSummary: () => requestJson<CallsSummary>("/api/calls/summary"),
  demoExamples: () => requestJson<{ examples: DemoExample[] }>("/api/demo/examples"),
};
