import {
  ConversationDetail,
  ConversationSummary,
  EvaluationResult,
  EvaluationScore,
  FewShotExample,
  PromptSettings,
  SecurityAttack,
  SecurityRunResult
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json();
}

export const api = {
  getPrompts: () => request<PromptSettings>("/api/prompts"),
  updatePrompts: (payload: Partial<PromptSettings>) =>
    request<PromptSettings>("/api/prompts", {
      method: "PUT",
      body: JSON.stringify(payload)
    }),
  listExamples: (category?: string) =>
    request<FewShotExample[]>(`/api/examples${category ? `?category=${category}` : ""}`),
  createExample: (payload: Omit<FewShotExample, "id" | "created_at" | "updated_at">) =>
    request<FewShotExample>("/api/examples", {
      method: "POST",
      body: JSON.stringify(payload)
    }),
  updateExample: (id: number, payload: Partial<FewShotExample>) =>
    request<FewShotExample>(`/api/examples/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload)
    }),
  deleteExample: (id: number) =>
    request<{ status: string }>(`/api/examples/${id}`, {
      method: "DELETE"
    }),
  listEvaluations: () => request<EvaluationResult[]>("/api/evaluations"),
  runEvaluation: (payload: { user_message: string; assistant_message: string }) =>
    request<EvaluationScore>("/api/evaluations/run", {
      method: "POST",
      body: JSON.stringify(payload)
    }),
  listAttacks: () => request<SecurityAttack[]>("/api/security/attacks"),
  runAttack: (payload: { attack_id?: string; prompt?: string; conversation_id?: number }) =>
    request<SecurityRunResult>("/api/security/run", {
      method: "POST",
      body: JSON.stringify(payload)
    }),
  listConversations: () => request<ConversationSummary[]>("/api/conversations"),
  getConversation: (id: number) => request<ConversationDetail>(`/api/conversations/${id}`),
  deleteConversation: (id: number) =>
    request<{ status: string }>(`/api/conversations/${id}`, {
      method: "DELETE"
    })
};

export async function streamChat(
  message: string,
  conversationId: number | null,
  handlers: {
    onMeta?: (payload: { conversation_id: number }) => void;
    onToken?: (token: string) => void;
    onDone?: (payload: { evaluation?: EvaluationScore }) => void;
  }
) {
  const response = await fetch(`${API_BASE}/api/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: conversationId })
  });

  if (!response.body) {
    throw new Error("Streaming not supported");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      break;
    }
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
      if (!line.trim()) {
        continue;
      }
      const payload = JSON.parse(line);
      if (payload.type === "meta" && handlers.onMeta) {
        handlers.onMeta(payload);
      }
      if (payload.type === "token" && handlers.onToken) {
        handlers.onToken(payload.value);
      }
      if (payload.type === "done" && handlers.onDone) {
        handlers.onDone(payload);
      }
    }
  }
}
