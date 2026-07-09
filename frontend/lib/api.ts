import { HistoryItem } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function sendMessage(
  message: string,
  history: HistoryItem[]
): Promise<{ reply: string; history: HistoryItem[] }> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Chat request failed");
  return res.json();
}
