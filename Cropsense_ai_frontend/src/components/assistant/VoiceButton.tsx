import { useState, useRef, useEffect, useCallback } from "react";
import { Mic, MicOff } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";
import {
  getSpeechRecognitionLang,
  getSpeechRecognitionConstructor,
  mapSpeechErrorToKey,
  extractTranscriptFromEvent,
  type SpeechRecognitionInstance,
} from "../../lib/speechRecognition";

interface VoiceButtonProps {
  onTranscript?: (text: string) => void;
  onError?: (message: string | null) => void;
}

export default function VoiceButton({ onTranscript, onError }: VoiceButtonProps) {
  const { t, language } = useLanguage();
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);
  const manualStopRef = useRef(false);

  const cleanupRecognition = useCallback((abortActive: boolean) => {
    const active = recognitionRef.current;
    if (!active) return;

    active.onstart = null;
    active.onresult = null;
    active.onerror = null;
    active.onend = null;
    recognitionRef.current = null;

    if (abortActive) {
      try {
        active.abort();
      } catch {
        // Ignore abort errors during teardown
      }
    }
  }, []);

  // Clean up any active recognition session when the component unmounts
  useEffect(() => {
    return () => {
      cleanupRecognition(true);
    };
  }, [cleanupRecognition]);

  // Stop active session if the user switches UI language mid-session
  useEffect(() => {
    if (recognitionRef.current) {
      manualStopRef.current = true;
      cleanupRecognition(true);
      setIsListening(false);
    }
  }, [language, cleanupRecognition]);

  const stopListening = useCallback(() => {
    const active = recognitionRef.current;
    if (!active) {
      setIsListening(false);
      return;
    }
    manualStopRef.current = true;
    try {
      active.stop();
    } catch (err) {
      console.warn("[CropSense Voice] Error stopping SpeechRecognition:", err);
      cleanupRecognition(true);
      setIsListening(false);
    }
  }, [cleanupRecognition]);

  const startListening = useCallback(() => {
    // Prevent duplicate recognition sessions
    if (isListening || recognitionRef.current) {
      return;
    }

    const SpeechRecognitionCtor = getSpeechRecognitionConstructor();
    if (!SpeechRecognitionCtor) {
      console.warn("[CropSense Voice] Web Speech API (SpeechRecognition / webkitSpeechRecognition) is not supported in this browser.");
      onError?.(t.speechNotSupported);
      return;
    }

    if (typeof window !== "undefined" && window.isSecureContext === false) {
      console.warn("[CropSense Voice] SpeechRecognition requires a secure context (HTTPS or localhost).");
      onError?.(t.speechServiceNotAllowed);
      return;
    }

    if (typeof navigator !== "undefined" && navigator.onLine === false) {
      console.warn("[CropSense Voice] Browser reports offline status; Web Speech API cloud recognition unavailable.");
      onError?.(t.speechNetworkError);
      return;
    }

    onError?.(null);
    manualStopRef.current = false;

    const lang = getSpeechRecognitionLang(language);
    const recognition = new SpeechRecognitionCtor();
    recognition.lang = lang;
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      console.debug("[CropSense Voice] SpeechRecognition started", { lang });
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      const transcript = extractTranscriptFromEvent(event);
      if (transcript) {
        onTranscript?.(transcript);
      }
    };

    recognition.onerror = (event) => {
      const isUserAborted = event.error === "aborted" && manualStopRef.current;
      if (!isUserAborted) {
        console.warn("[CropSense Voice] SpeechRecognition error", {
          error: event.error,
          message: event.message ?? "",
          lang,
          isSecureContext: typeof window !== "undefined" ? window.isSecureContext : undefined,
          onLine: typeof navigator !== "undefined" ? navigator.onLine : undefined,
        });
        const errorKey = mapSpeechErrorToKey(event.error);
        onError?.(t[errorKey]);
      }
      cleanupRecognition(true);
      setIsListening(false);
    };

    recognition.onend = () => {
      cleanupRecognition(false);
      setIsListening(false);
      manualStopRef.current = false;
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch (err) {
      console.warn("[CropSense Voice] Failed to start SpeechRecognition:", err);
      cleanupRecognition(true);
      setIsListening(false);
      onError?.(t.speechError);
    }
  }, [cleanupRecognition, isListening, language, onError, onTranscript, t]);

  const handleToggle = () => {
    if (isListening || recognitionRef.current) {
      stopListening();
    } else {
      startListening();
    }
  };

  return (
    <div className="relative">
      <button
        type="button"
        onClick={handleToggle}
        className={`rounded-xl p-2.5 transition-all cursor-pointer ${
          isListening
            ? "bg-danger-500 text-white shadow-lg shadow-danger-500/30 animate-pulse-gentle"
            : "bg-surface-100 text-surface-600 hover:bg-surface-200"
        }`}
        aria-label={isListening ? t.tapToStop : t.voice}
        aria-pressed={isListening}
        title={isListening ? t.tapToStop : t.voice}
      >
        {isListening ? (
          <MicOff className="h-5 w-5" />
        ) : (
          <Mic className="h-5 w-5" />
        )}
      </button>
      {isListening && (
        <div
          role="status"
          aria-live="polite"
          className="absolute bottom-full left-1/2 mb-2 -translate-x-1/2 whitespace-nowrap rounded-lg bg-surface-900 px-3 py-1.5 text-xs text-white shadow-lg flex items-center gap-2"
        >
          <span className="h-2 w-2 rounded-full bg-red-400 animate-ping" />
          <span>{t.listening}</span>
          <span className="text-surface-300">· {t.tapToStop}</span>
          <div className="absolute -bottom-1 left-1/2 h-2 w-2 -translate-x-1/2 rotate-45 bg-surface-900" />
        </div>
      )}
    </div>
  );
}
