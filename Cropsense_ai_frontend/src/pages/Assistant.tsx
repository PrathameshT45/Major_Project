import { useState, useCallback, useEffect, useRef } from "react";
import { Bot, AlertCircle, Trash2, Loader2 } from "lucide-react";
import { useLanguage, type Language } from "../contexts/LanguageContext";
import type { ChatMessage } from "../types/chatMessage";
import ChatWindow from "../components/assistant/ChatWindow";
import ChatInput from "../components/assistant/ChatInput";
import SuggestedQuestions from "../components/assistant/SuggestedQuestions";
import { queryNlp } from "../lib/api/nlpApi";
import {
  getChatHistory,
  loadChatHistory,
  addChatMessage,
  clearChatHistory,
  subscribeToChatHistory,
  toNlpHistory,
} from "../lib/chatHistory";

// NLP-compatible languages (hi maps to en backend template)
function toNlpLang(lang: Language): "en" | "kn" | "mr" | "hi" {
  if (lang === "kn" || lang === "mr" || lang === "hi") return lang;
  return "en";
}

export default function Assistant() {
  const { t, language } = useLanguage();
  const [messages, setMessages] = useState<ChatMessage[]>(() => getChatHistory());
  const [isTyping, setIsTyping] = useState(false);
  const [nlpError, setNlpError] = useState<string | null>(null);
  const sendInFlightRef = useRef(false);

  // Initial load from backend with fallback, plus subscribe to storage updates
  useEffect(() => {
    let isMounted = true;
    loadChatHistory().then((history) => {
      if (isMounted && history.length > 0) {
        setMessages(history);
      }
    });

    const unsubscribe = subscribeToChatHistory((updatedMessages) => {
      if (isMounted) setMessages(updatedMessages);
    });
    return () => {
      isMounted = false;
      unsubscribe();
    };
  }, []);

  const handleClearChat = useCallback(() => {
    if (window.confirm(t.confirmClearChat)) {
      clearChatHistory();
      setMessages([]);
      setNlpError(null);
    }
  }, [t.confirmClearChat]);

  const addMessage = useCallback(
    async (text: string) => {
      const trimmedText = text.trim();
      if (!trimmedText || sendInFlightRef.current) return;
      sendInFlightRef.current = true;

      const now = new Date();
      const time = now.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      });

      const farmerMsg: ChatMessage = {
        id: `f-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
        sender: "farmer",
        text: trimmedText,
        timestamp: time,
      };

      // Extract recent turns for backend multi-turn NLP context
      const currentHistory = getChatHistory();
      const recentHistory = toNlpHistory(currentHistory, 6);

      // Persist farmer message
      const withFarmer = addChatMessage(farmerMsg, {
        language: toNlpLang(language),
      });
      setMessages(withFarmer);
      setIsTyping(true);
      setNlpError(null);

      try {
        const result = await queryNlp({
          message: trimmedText,
          language: toNlpLang(language),
          history: recentHistory,
        });

        const aiMsg: ChatMessage = {
          id: `a-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
          sender: "ai",
          text: result.response,
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };
        const withAi = addChatMessage(aiMsg, {
          language: result.language || toNlpLang(language),
          intent: result.intent,
          source: result.source,
        });
        setMessages(withAi);
      } catch (err: unknown) {
        const errMsg =
          err instanceof Error
            ? err.message
            : t.assistantUnavailable;
        setNlpError(errMsg);

        // Add error message in chat
        const errChatMsg: ChatMessage = {
          id: `e-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
          sender: "ai",
          text: errMsg,
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };
        const withErr = addChatMessage(errChatMsg);
        setMessages(withErr);
      } finally {
        sendInFlightRef.current = false;
        setIsTyping(false);
      }
    },
    [language, t.assistantUnavailable]
  );

  return (
    <div className="flex h-[calc(100dvh-7rem)] min-h-0 max-h-[100dvh] flex-col overflow-hidden rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 shadow-xs sm:h-[calc(100dvh-7.5rem)] md:h-[calc(100dvh-8rem)]">
      {/* Header */}
      <div className="shrink-0 border-b border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 px-4 py-3 md:px-6">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <div className="rounded-xl bg-primary-100 p-2.5 shrink-0">
              <Bot className="h-5 w-5 text-primary-600" />
            </div>
            <div className="min-w-0">
              <h1 className="text-base sm:text-lg font-semibold text-surface-900 dark:text-surface-50 truncate">
                {t.assistantTitle}
              </h1>
              <p className="truncate text-xs text-surface-500 dark:text-surface-400 sm:text-sm">
                {t.assistantSubtitle}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {messages.length > 0 && (
              <button
                type="button"
                onClick={handleClearChat}
                className="flex items-center gap-1.5 rounded-lg border border-surface-200 bg-surface-50 px-2.5 py-1.5 text-xs font-medium text-surface-600 transition-colors hover:border-red-200 hover:bg-red-50 hover:text-red-600 dark:border-surface-600 dark:bg-surface-700 dark:text-surface-100 dark:hover:border-red-900 dark:hover:bg-red-950/40 dark:hover:text-red-300"
                title={t.clearChat}
                aria-label={t.clearChat}
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">{t.clearChat}</span>
              </button>
            )}

            {/* Language badge */}
            <span className="rounded-full bg-primary-50 px-3 py-1 text-xs font-medium text-primary-700">
              {language === "kn"
                ? "ಕನ್ನಡ"
                : language === "mr"
                ? "मराठी"
                : language === "hi"
                ? "हिंदी"
                : "English"}
            </span>
          </div>
        </div>

        {nlpError && (
          <div className="mt-2 flex items-center gap-2 rounded-lg border border-red-300 bg-surface-100 dark:bg-surface-800 p-2 text-xs text-surface-700 dark:text-surface-200">
            <AlertCircle className="h-3.5 w-3.5 shrink-0 text-red-500" />
            <span>{t.assistantLimited}</span>
          </div>
        )}
      </div>

      {/* Body: Welcome & Suggested Questions or Scrollable Chat Thread */}
      <div className="flex-1 min-h-0 flex flex-col bg-surface-50 dark:bg-surface-900 relative overflow-hidden">
        {messages.length === 0 ? (
          <div className="flex-1 min-h-0 overflow-y-auto p-4 md:p-6 flex flex-col justify-center">
            <div className="max-w-2xl mx-auto w-full space-y-4">
              <div className="text-center space-y-1">
                <div className="inline-flex rounded-2xl bg-primary-100 p-3 text-primary-600 mb-2">
                  <Bot className="h-8 w-8" />
                </div>
                <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-50">
                  {t.assistantTitle}
                </h2>
                <p className="text-sm text-surface-500 dark:text-surface-400 max-w-md mx-auto">
                  {t.assistantSubtitle}
                </p>
              </div>
              <div className="rounded-2xl border border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 p-4 shadow-xs">
                <SuggestedQuestions onSelect={addMessage} />
              </div>
            </div>
          </div>
        ) : (
          <ChatWindow messages={messages} />
        )}

        {isTyping && (
          <div
            role="status"
            aria-live="polite"
            className="shrink-0 border-t border-surface-200 dark:border-surface-700 bg-surface-100 dark:bg-surface-800 px-4 py-2 text-xs font-medium text-surface-500 dark:text-surface-400"
          >
            <span className="inline-flex items-center gap-2">
              <Loader2 className="h-3.5 w-3.5 animate-spin text-primary-500" />
              {t.loading}
            </span>
          </div>
        )}
      </div>

      {/* Input. The shared input's legacy upload label has no handler, so hide it here. */}
      <div className="shrink-0 bg-surface-100 dark:bg-surface-800 pb-[env(safe-area-inset-bottom)] [&_label:has(input[type=file])]:hidden">
        <ChatInput onSend={addMessage} />
      </div>
    </div>
  );
}
