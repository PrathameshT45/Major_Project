import assert from "node:assert/strict";
import { test } from "node:test";
import {
  getSpeechRecognitionLang,
  getSpeechRecognitionConstructor,
  mapSpeechErrorToKey,
  extractTranscriptFromEvent,
  appendTranscript,
} from "../src/lib/speechRecognition.ts";

test("getSpeechRecognitionLang maps all 4 supported UI languages to BCP-47 Indian locales", () => {
  assert.equal(getSpeechRecognitionLang("en"), "en-IN");
  assert.equal(getSpeechRecognitionLang("hi"), "hi-IN");
  assert.equal(getSpeechRecognitionLang("kn"), "kn-IN");
  assert.equal(getSpeechRecognitionLang("mr"), "mr-IN");
});

test("getSpeechRecognitionConstructor detects SpeechRecognition, webkitSpeechRecognition, or null", () => {
  class MockSpeechRecognition {}
  class MockWebkitSpeechRecognition {}

  assert.equal(
    getSpeechRecognitionConstructor({ SpeechRecognition: MockSpeechRecognition }),
    MockSpeechRecognition,
  );
  assert.equal(
    getSpeechRecognitionConstructor({ webkitSpeechRecognition: MockWebkitSpeechRecognition }),
    MockWebkitSpeechRecognition,
  );
  assert.equal(getSpeechRecognitionConstructor({}), null);
  assert.equal(getSpeechRecognitionConstructor(null), null);
});

test("mapSpeechErrorToKey maps Web Speech API errors to localized translation keys", () => {
  assert.equal(mapSpeechErrorToKey("not-allowed"), "speechPermissionDenied");
  assert.equal(mapSpeechErrorToKey("service-not-allowed"), "speechServiceNotAllowed");
  assert.equal(mapSpeechErrorToKey("no-speech"), "speechNoSpeech");
  assert.equal(mapSpeechErrorToKey("network"), "speechNetworkError");
  assert.equal(mapSpeechErrorToKey("audio-capture"), "speechAudioCapture");
  assert.equal(mapSpeechErrorToKey("language-not-supported"), "speechError");
});

test("extractTranscriptFromEvent extracts and trims recognized speech", () => {
  const event = {
    resultIndex: 0,
    results: {
      length: 2,
      0: { isFinal: true, length: 1, 0: { transcript: "  Why are my tomato  " } },
      1: { isFinal: true, length: 1, 0: { transcript: "leaves turning yellow? " } },
    },
  };
  assert.equal(extractTranscriptFromEvent(event), "Why are my tomato leaves turning yellow?");
});

test("appendTranscript inserts recognized text cleanly without erasing existing draft", () => {
  assert.equal(appendTranscript("", "  टमाटर की पत्तियां पीली क्यों हैं? "), "टमाटर की पत्तियां पीली क्यों हैं?");
  assert.equal(appendTranscript("My crop:", "leaves turning yellow"), "My crop: leaves turning yellow");
  assert.equal(appendTranscript("Existing text", "   "), "Existing text");
});
