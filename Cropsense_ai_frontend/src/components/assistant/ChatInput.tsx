import { useState, useRef, useCallback } from "react";
import { Send, AlertCircle, X } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";
import { appendTranscript } from "../../lib/speechRecognition";
import VoiceButton from "./VoiceButton";

interface ChatInputProps {
  onSend: (message: string) => void;
}

export default function ChatInput({ onSend }: ChatInputProps) {
  const { t } = useLanguage();
  const [text, setText] = useState("");
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    onSend(text.trim());
    setText("");
    setVoiceError(null);
  };

  const handleTranscript = useCallback((transcript: string) => {
    setText((prev) => appendTranscript(prev, transcript));
    setVoiceError(null);
    inputRef.current?.focus();
  }, []);

  return (
    <div className="border-t border-surface-200 bg-white dark:border-surface-700 dark:bg-surface-800">
      {voiceError && (
        <div
          role="alert"
          className="flex items-center justify-between gap-2 border-b border-red-100 bg-red-50 px-4 py-2 text-xs text-red-700"
        >
          <div className="flex items-center gap-2 min-w-0">
            <AlertCircle className="h-3.5 w-3.5 shrink-0 text-red-500" />
            <span>{voiceError}</span>
          </div>
          <button
            type="button"
            onClick={() => setVoiceError(null)}
            className="shrink-0 rounded p-0.5 text-red-500 hover:bg-red-100 cursor-pointer"
            aria-label={t.cancel}
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex items-end gap-2 p-4 pb-[max(1rem,env(safe-area-inset-bottom))]">
        {/* Voice */}
        <VoiceButton onTranscript={handleTranscript} onError={setVoiceError} />

        {/* Text input */}
        <label htmlFor="assistant-message" className="sr-only">{t.askCropSensePlaceholder}</label>
        <input
          id="assistant-message"
          ref={inputRef}
          type="text"
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (voiceError) setVoiceError(null);
          }}
          placeholder={t.askCropSensePlaceholder}
          className="min-h-11 min-w-0 flex-1 rounded-xl border border-surface-200 bg-surface-50 px-4 py-2.5 text-sm text-surface-900 placeholder:text-surface-400 transition-colors focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-100"
        />

        {/* Send */}
        <button
          type="submit"
          disabled={!text.trim()}
          className="shrink-0 rounded-xl bg-primary-600 p-2.5 text-white shadow-sm transition-all hover:bg-primary-700 disabled:opacity-40 disabled:hover:bg-primary-600 cursor-pointer"
          aria-label={t.send}
        >
          <Send className="h-5 w-5" />
        </button>
      </form>
    </div>
  );
}
