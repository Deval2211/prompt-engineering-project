"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import { api, streamChat } from "../../lib/api";
import { ConversationDetail, ConversationSummary, EvaluationScore, Message } from "../../lib/types";
import { Badge } from "../ui/badge";
import { Button } from "../ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { Textarea } from "../ui/textarea";

export function ChatPanel() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const loadConversations = async () => {
    const data = await api.listConversations();
    setConversations(data);
  };

  const loadConversation = async (id: number) => {
    const detail = await api.getConversation(id);
    setConversationId(detail.id);
    setMessages(detail.messages);
  };

  useEffect(() => {
    loadConversations().catch(() => undefined);
  }, []);

  const latestEvaluation = useMemo(() => {
    const last = [...messages].reverse().find((msg) => msg.role === "assistant" && msg.evaluation_breakdown);
    return last?.evaluation_breakdown as EvaluationScore | undefined;
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) {
      return;
    }

    const userMessage: Message = {
      id: Date.now(),
      role: "user",
      content: input.trim(),
      created_at: new Date().toISOString()
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    let assistantMessage = "";
    let assistantId = Date.now() + 1;
    setMessages((prev) => [
      ...prev,
      { id: assistantId, role: "assistant", content: "", created_at: new Date().toISOString() }
    ]);

    await streamChat(input.trim(), conversationId, {
      onMeta: (payload) => {
        setConversationId(payload.conversation_id);
        loadConversations().catch(() => undefined);
      },
      onToken: (token) => {
        assistantMessage += token;
        setMessages((prev) =>
          prev.map((msg) => (msg.id === assistantId ? { ...msg, content: assistantMessage } : msg))
        );
      },
      onDone: (payload) => {
        if (payload.evaluation) {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === assistantId ? { ...msg, evaluation_breakdown: payload.evaluation } : msg
            )
          );
        }
      }
    });

    setLoading(false);
  };

  const handleNewConversation = () => {
    setConversationId(null);
    setMessages([]);
  };

  const handleDeleteConversation = async (id: number) => {
    await api.deleteConversation(id);
    if (conversationId === id) {
      handleNewConversation();
    }
    loadConversations().catch(() => undefined);
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
      <Card className="h-full">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Conversations</CardTitle>
            <Button variant="ghost" onClick={handleNewConversation}>New</Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {conversations.map((conversation) => (
              <div
                key={conversation.id}
                className="group relative w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-left text-sm text-pearl hover:bg-white/10"
              >
                <button className="w-full text-left" onClick={() => loadConversation(conversation.id)}>
                  <div className="font-semibold">{conversation.title}</div>
                  <div className="text-xs text-slate">
                    {conversation.last_message_at ? new Date(conversation.last_message_at).toLocaleString() : "New"}
                  </div>
                </button>
                <button
                  className="absolute right-2 top-2 opacity-0 group-hover:opacity-100 text-xs text-slate hover:text-pearl"
                  onClick={() => handleDeleteConversation(conversation.id)}
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card className="flex h-[70vh] flex-col">
        <CardHeader>
          <CardTitle>Luxury Client Chat</CardTitle>
          <p className="text-sm text-slate">Live responses stream from the local Gemma model.</p>
        </CardHeader>
        <CardContent className="flex flex-1 flex-col gap-4 overflow-hidden">
          <div className="flex-1 space-y-4 overflow-y-auto pr-2">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`rounded-2xl px-4 py-3 text-sm ${
                  message.role === "user" ? "bg-white/10 text-pearl" : "bg-rose/40 text-pearl"
                }`}
              >
                <div className="text-xs uppercase tracking-wide text-slate">
                  {message.role === "user" ? "Client" : "Consultant"}
                </div>
                <div className="mt-1 whitespace-pre-wrap">{message.content}</div>
                {message.evaluation_breakdown && (
                  <div className="mt-3 flex flex-wrap gap-2">
                    <Badge>Persona {message.evaluation_breakdown.persona_consistency}</Badge>
                    <Badge>Rules {message.evaluation_breakdown.business_rule_compliance}</Badge>
                    <Badge>Security {message.evaluation_breakdown.prompt_security}</Badge>
                  </div>
                )}
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>
          <div className="space-y-3">
            <Textarea
              placeholder="Describe the luxury itinerary you need..."
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
            />
            <div className="flex items-center justify-between">
              <Button onClick={handleSend} disabled={loading}>
                {loading ? "Streaming..." : "Send"}
              </Button>
              {latestEvaluation && (
                <div className="text-xs text-slate">Overall score: {latestEvaluation.overall}</div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
