import React from "react";
import { Bot, User } from "lucide-react";
import type { ChatMessage as ChatMessageType } from "../../types/chatMessage";

interface ChatMessageProps {
  message: ChatMessageType;
}

/**
 * Format inline text (bold, links, code) safely into React nodes without raw markdown syntax.
 */
function renderInlineFormatting(text: string, isAi: boolean): React.ReactNode {
  // Split on bold markdown **...**
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length >= 4) {
      const boldContent = part.slice(2, -2);
      return (
        <strong
          key={index}
          className={`font-semibold ${isAi ? "text-surface-900 dark:text-surface-100" : "text-white"}`}
        >
          {boldContent}
        </strong>
      );
    }
    return part;
  });
}

/**
 * Formats multi-line text with headings, bullet points, numbered lists and paragraphs.
 */
function FormattedMessageContent({ text, isAi }: { text: string; isAi: boolean }) {
  const lines = text.split("\n");
  const elements: React.ReactNode[] = [];
  let currentList: { type: "bullet" | "number"; items: string[] } | null = null;

  const flushList = () => {
    if (!currentList) return;
    if (currentList.type === "bullet") {
      elements.push(
        <ul
          key={`ul-${elements.length}`}
          className="my-1.5 space-y-1 pl-4 list-disc marker:text-primary-600 text-sm"
        >
          {currentList.items.map((item, i) => (
            <li key={i} className="leading-relaxed">
              {renderInlineFormatting(item, isAi)}
            </li>
          ))}
        </ul>
      );
    } else {
      elements.push(
        <ol
          key={`ol-${elements.length}`}
          className="my-1.5 space-y-1 pl-4 list-decimal marker:text-primary-600 text-sm"
        >
          {currentList.items.map((item, i) => (
            <li key={i} className="leading-relaxed">
              {renderInlineFormatting(item, isAi)}
            </li>
          ))}
        </ol>
      );
    }
    currentList = null;
  };

  for (let i = 0; i < lines.length; i++) {
    const rawLine = lines[i];
    const line = rawLine.trim();

    if (!line) {
      flushList();
      continue;
    }

    // Headings (###, ##, #)
    if (line.startsWith("### ")) {
      flushList();
      elements.push(
        <h4
          key={`h4-${elements.length}`}
          className={`mt-2.5 mb-1 text-sm font-bold ${isAi ? "text-surface-900 dark:text-surface-100" : "text-white"}`}
        >
          {renderInlineFormatting(line.slice(4), isAi)}
        </h4>
      );
      continue;
    }
    if (line.startsWith("## ")) {
      flushList();
      elements.push(
        <h3
          key={`h3-${elements.length}`}
          className={`mt-2.5 mb-1 text-base font-bold ${isAi ? "text-surface-900 dark:text-surface-100" : "text-white"}`}
        >
          {renderInlineFormatting(line.slice(3), isAi)}
        </h3>
      );
      continue;
    }
    if (line.startsWith("# ")) {
      flushList();
      elements.push(
        <h2
          key={`h2-${elements.length}`}
          className={`mt-3 mb-1.5 text-lg font-bold ${isAi ? "text-surface-900 dark:text-surface-100" : "text-white"}`}
        >
          {renderInlineFormatting(line.slice(2), isAi)}
        </h2>
      );
      continue;
    }

    // Bullet list items (•, -, *)
    const bulletMatch = line.match(/^[•\-*]\s+(.*)$/);
    if (bulletMatch) {
      if (!currentList || currentList.type !== "bullet") {
        flushList();
        currentList = { type: "bullet", items: [] };
      }
      currentList.items.push(bulletMatch[1]);
      continue;
    }

    // Numbered list items (1., 2., etc.)
    const numberMatch = line.match(/^\d+[.)]\s+(.*)$/);
    if (numberMatch) {
      if (!currentList || currentList.type !== "number") {
        flushList();
        currentList = { type: "number", items: [] };
      }
      currentList.items.push(numberMatch[1]);
      continue;
    }

    // Regular paragraph line
    flushList();
    elements.push(
      <p
        key={`p-${elements.length}`}
        className="my-1 text-sm leading-relaxed"
      >
        {renderInlineFormatting(line, isAi)}
      </p>
    );
  }

  flushList();

  return <div className="space-y-1">{elements}</div>;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isAi = message.sender === "ai";

  return (
    <div
      className={`flex gap-3 animate-fade-in-up ${
        isAi ? "" : "flex-row-reverse"
      }`}
    >
      {/* Avatar */}
      <div
        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
          isAi
            ? "bg-primary-100 text-primary-600 dark:bg-primary-900/40 dark:text-primary-300"
            : "bg-surface-200 text-surface-600 dark:bg-surface-700 dark:text-surface-300"
        }`}
      >
        {isAi ? <Bot className="h-4 w-4" /> : <User className="h-4 w-4" />}
      </div>

      {/* Bubble */}
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${
          isAi
            ? "bg-white border border-surface-100 text-surface-800 shadow-xs dark:bg-surface-800 dark:border-surface-700 dark:text-surface-100"
            : "bg-primary-600 text-white"
        }`}
      >
        {isAi ? (
          <FormattedMessageContent text={message.text} isAi={true} />
        ) : (
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.text}</p>
        )}
        <p
          className={`mt-1.5 text-xs ${
            isAi ? "text-surface-500 dark:text-surface-400" : "text-primary-200"
          }`}
        >
          {message.timestamp}
        </p>
      </div>
    </div>
  );
}
