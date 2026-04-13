"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage } from "@/lib/types";

type Props = {
  sessionId: string;
  backendUrl: string;
};

export function Chat({ sessionId, backendUrl }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [toolStatus, setToolStatus] = useState<string | null>(null);

  const send = async () => {
    const text = input.trim();
    if (!text || streaming) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: text }, { role: "assistant", content: "" }]);
    setStreaming(true);

    try {
      const res = await fetch(`${backendUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: text }),
      });
      if (!res.body) throw new Error("no stream body");

      const reader = res.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      let currentEvent: string | null = null;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });

        const lines = buf.split("\n");
        buf = lines.pop() ?? "";
        for (const line of lines) {
          if (line.startsWith("event:")) {
            currentEvent = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            const payload = line.slice(5).trim();
            if (!payload) continue;
            try {
              const json = JSON.parse(payload);
              if (currentEvent === "message" && typeof json.delta === "string") {
                setMessages((m) => {
                  const next = [...m];
                  next[next.length - 1] = { role: "assistant", content: json.delta };
                  return next;
                });
              } else if (currentEvent === "tool" && typeof json.tool === "string") {
                setToolStatus(
                  json.status === "start" ? `⚙ ${json.tool}...` : null
                );
              } else if (currentEvent === "done" && typeof json.full === "string") {
                setToolStatus(null);
                setMessages((m) => {
                  const next = [...m];
                  next[next.length - 1] = { role: "assistant", content: json.full };
                  return next;
                });
              } else if (currentEvent === "error") {
                setMessages((m) => {
                  const next = [...m];
                  next[next.length - 1] = { role: "assistant", content: `Error: ${json.error}` };
                  return next;
                });
              }
            } catch {
              /* ignore malformed */
            }
          } else if (line.trim() === "") {
            currentEvent = null;
          }
        }
      }
    } catch (e) {
      setMessages((m) => {
        const next = [...m];
        next[next.length - 1] = {
          role: "assistant",
          content: `Error: ${e instanceof Error ? e.message : String(e)}`,
        };
        return next;
      });
    } finally {
      setStreaming(false);
      setToolStatus(null);
    }
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto space-y-4 p-4">
        {messages.length === 0 && (
          <p className="text-neutral-500 text-sm">Bảo agent giúp mày style/edit clip này.</p>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            className={`rounded-lg p-3 text-sm leading-relaxed ${
              m.role === "user"
                ? "bg-blue-950/40 border border-blue-900/50 ml-6"
                : "bg-neutral-900 border border-neutral-800 mr-6"
            }`}
          >
            <div className="text-xs uppercase tracking-wide text-neutral-500 mb-1">
              {m.role}
            </div>
            <div className="prose prose-invert prose-sm max-w-none">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content || "…"}</ReactMarkdown>
            </div>
          </div>
        ))}
      </div>
      {toolStatus && (
        <div className="px-4 py-1 text-xs text-amber-400 border-t border-neutral-800">
          {toolStatus}
        </div>
      )}
      <div className="border-t border-neutral-800 p-3 flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && (e.preventDefault(), send())}
          placeholder="Nói với agent..."
          disabled={streaming}
          className="flex-1 bg-neutral-900 border border-neutral-800 rounded-lg px-3 py-2 outline-none focus:border-neutral-600"
        />
        <button
          onClick={send}
          disabled={streaming || !input.trim()}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-40 rounded-lg"
        >
          {streaming ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
}
