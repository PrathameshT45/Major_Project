import { useEffect, useRef, useState, useCallback } from "react";
import { ArrowDown, Bot, Loader2 } from "lucide-react";
import type { ChatMessage as ChatMessageType } from "../../types/chatMessage";
import ChatMessage from "./ChatMessage";
import { shouldAutoScroll } from "../../lib/chatHistory";
import { useLanguage } from "../../contexts/LanguageContext";

interface ChatWindowProps {
  messages: ChatMessageType[];
  isTyping?: boolean;
}

export default function ChatWindow({ messages, isTyping = false }: ChatWindowProps) {
  const { t } = useLanguage();
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const bottomAnchorRef = useRef<HTMLDivElement>(null);
  const isNearBottomRef = useRef(true);
  const [showScrollBottomBtn, setShowScrollBottomBtn] = useState(false);
  const prevMessagesLengthRef = useRef(messages.length);

  /**
   * Monitor user scroll to detect if they are reading older messages or near bottom.
   */
  const handleScroll = useCallback(() => {
    const el = scrollContainerRef.current;
    if (!el) return;

    const near = shouldAutoScroll(el.scrollTop, el.clientHeight, el.scrollHeight, 150, false);
    isNearBottomRef.current = near;
    setShowScrollBottomBtn(!near && messages.length > 2);
  }, [messages.length]);

  /**
   * Smoothly or instantly scrolls the container to the very bottom.
   */
  const scrollToBottom = useCallback((smooth = true) => {
    const el = scrollContainerRef.current;
    if (!el) return;

    el.scrollTo({
      top: el.scrollHeight,
      behavior: smooth ? "smooth" : "auto",
    });
    isNearBottomRef.current = true;
    setShowScrollBottomBtn(false);
  }, []);

  /**
   * Auto-scroll on new message:
   * - If user sent the message, always scroll down to see it.
   * - If AI responded, only scroll down if user was already near the bottom.
   * - If user is reading older messages, do NOT force-scroll away.
   */
  useEffect(() => {
    const countChanged = messages.length > prevMessagesLengthRef.current;
    prevMessagesLengthRef.current = messages.length;

    if (!countChanged) return;

    const latest = messages[messages.length - 1];
    const isUserMsg = latest?.sender === "farmer";

    if (isUserMsg || isNearBottomRef.current) {
      // Allow DOM to paint new message before measuring scrollHeight
      requestAnimationFrame(() => {
        scrollToBottom(true);
      });
    } else {
      setShowScrollBottomBtn(true);
    }
  }, [messages, scrollToBottom]);

  /**
   * When typing begins, scroll down if already near bottom.
   */
  useEffect(() => {
    if (isTyping && isNearBottomRef.current) {
      requestAnimationFrame(() => {
        scrollToBottom(true);
      });
    }
  }, [isTyping, scrollToBottom]);

  /**
   * On initial mount with existing conversation history, instantly position at bottom.
   */
  const initialScrollDone = useRef(false);
  useEffect(() => {
    if (!initialScrollDone.current && messages.length > 0) {
      initialScrollDone.current = true;
      requestAnimationFrame(() => {
        scrollToBottom(false);
      });
    }
  }, [messages.length, scrollToBottom]);

  return (
    <div className="relative flex-1 min-h-0 flex flex-col h-full bg-surface-50 dark:bg-surface-900">
      {/* Scrollable message viewport */}
      <div
        ref={scrollContainerRef}
        onScroll={handleScroll}
        className="flex-1 min-h-0 overflow-y-auto overscroll-contain touch-pan-y p-4 md:p-6 focus:outline-hidden"
        style={{ WebkitOverflowScrolling: "touch" }}
        tabIndex={0}
        role="log"
        aria-live="polite"
        aria-label={t.conversationMessages}
      >
        <div className="space-y-4 max-w-4xl mx-auto">
          {messages.map((msg) => (
            <ChatMessage key={msg.id} message={msg} />
          ))}

          {/* Typing indicator inside the message stream */}
          {isTyping && (
            <div className="flex items-center gap-2 pt-1 animate-fade-in-up">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary-100 text-primary-600 dark:bg-primary-900/40 dark:text-primary-300">
                <Bot className="h-4 w-4" />
              </div>
              <div className="flex items-center gap-2 rounded-2xl border border-surface-100 bg-white px-4 py-2.5 shadow-xs dark:border-surface-700 dark:bg-surface-800">
                <Loader2 className="h-4 w-4 animate-spin text-primary-500" />
                <span className="text-xs font-medium text-surface-500 dark:text-surface-400">{t.generatingResponse}</span>
              </div>
            </div>
          )}

          {/* Invisible anchor at bottom */}
          <div ref={bottomAnchorRef} className="h-px w-full" aria-hidden="true" />
        </div>
      </div>

      {/* Floating jump-to-bottom button when reading older messages */}
      {showScrollBottomBtn && (
        <div className="absolute bottom-4 right-6 z-10 animate-fade-in-up">
          <button
            type="button"
            onClick={() => scrollToBottom(true)}
            className="flex min-h-11 items-center gap-1.5 rounded-full border border-surface-200 bg-white/95 px-3 text-xs font-medium text-surface-700 shadow-md backdrop-blur-xs transition-all hover:bg-white hover:text-primary-600 hover:shadow-lg dark:border-surface-700 dark:bg-surface-800/95 dark:text-surface-200 dark:hover:bg-surface-700"
            aria-label={t.scrollToNewest}
          >
            <ArrowDown className="h-3.5 w-3.5 text-primary-600 animate-bounce" />
            <span>{t.newMessagesBelow}</span>
          </button>
        </div>
      )}
    </div>
  );
}
