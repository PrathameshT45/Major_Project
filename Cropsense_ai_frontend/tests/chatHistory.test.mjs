import assert from "node:assert/strict";
import { test, beforeEach } from "node:test";
import {
  CHAT_STORAGE_KEY,
  CHAT_HISTORY_EVENT,
  isValidChatMessage,
  getChatHistory,
  saveChatHistory,
  addChatMessage,
  clearChatHistory,
  toNlpHistory,
  shouldAutoScroll,
} from "../src/lib/chatHistory.ts";

// In-memory localStorage mock for Node.js test environment
let store = {};
const mockLocalStorage = {
  getItem: (key) => (key in store ? store[key] : null),
  setItem: (key, value) => {
    store[key] = String(value);
  },
  removeItem: (key) => {
    delete store[key];
  },
  clear: () => {
    store = {};
  },
};

// Simple window mock for event dispatching
let dispatchedEvents = [];
const mockWindow = {
  dispatchEvent: (event) => {
    dispatchedEvents.push(event);
    return true;
  },
  addEventListener: () => {},
  removeEventListener: () => {},
};

// Set up globals for testing
globalThis.localStorage = mockLocalStorage;
globalThis.window = mockWindow;

beforeEach(() => {
  store = {};
  dispatchedEvents = [];
});

test("isValidChatMessage validates message shape correctly", () => {
  assert.equal(
    isValidChatMessage({
      id: "m1",
      sender: "farmer",
      text: "How to grow wheat?",
      timestamp: "10:00 AM",
    }),
    true
  );

  assert.equal(
    isValidChatMessage({
      id: "m2",
      sender: "ai",
      text: "Wheat needs cool weather.",
      timestamp: "10:01 AM",
    }),
    true
  );

  // Invalid sender
  assert.equal(
    isValidChatMessage({
      id: "m3",
      sender: "unknown",
      text: "test",
      timestamp: "10:02 AM",
    }),
    false
  );

  // Missing fields or wrong types
  assert.equal(isValidChatMessage(null), false);
  assert.equal(isValidChatMessage(undefined), false);
  assert.equal(isValidChatMessage("not an object"), false);
  assert.equal(isValidChatMessage({ id: "", sender: "farmer", text: "t", timestamp: "1" }), false);
  assert.equal(isValidChatMessage({ id: "1", sender: "farmer", text: 123, timestamp: "1" }), false);
});

test("saveChatHistory persists messages and getChatHistory retrieves them", () => {
  const messages = [
    { id: "1", sender: "farmer", text: "Hello", timestamp: "09:00 AM" },
    { id: "2", sender: "ai", text: "Hello farmer! How can I help?", timestamp: "09:01 AM" },
  ];

  const saved = saveChatHistory(messages);
  assert.equal(saved.length, 2);

  const retrieved = getChatHistory();
  assert.deepEqual(retrieved, messages);
  assert.equal(dispatchedEvents.length, 1);
  assert.equal(dispatchedEvents[0].type, CHAT_HISTORY_EVENT);
});

test("saveChatHistory deduplicates messages with the same ID", () => {
  const duplicates = [
    { id: "same-id", sender: "farmer", text: "First copy", timestamp: "09:00 AM" },
    { id: "same-id", sender: "farmer", text: "Duplicate copy", timestamp: "09:00 AM" },
    { id: "unique-id", sender: "ai", text: "Response", timestamp: "09:01 AM" },
  ];

  const result = saveChatHistory(duplicates);
  assert.equal(result.length, 2);
  assert.equal(result[0].id, "same-id");
  assert.equal(result[0].text, "First copy");
  assert.equal(result[1].id, "unique-id");
});

test("addChatMessage appends new message and ignores duplicate ID", (t) => {
  t.mock.method(console, "warn", () => {});
  const msg1 = { id: "msg-1", sender: "farmer", text: "Question 1", timestamp: "10:00 AM" };
  const msg2 = { id: "msg-2", sender: "ai", text: "Answer 1", timestamp: "10:01 AM" };

  addChatMessage(msg1);
  const afterFirst = getChatHistory();
  assert.equal(afterFirst.length, 1);
  assert.equal(afterFirst[0].id, "msg-1");

  addChatMessage(msg2);
  const afterSecond = getChatHistory();
  assert.equal(afterSecond.length, 2);
  assert.equal(afterSecond[1].id, "msg-2");

  // Attempting to add msg1 again should not create duplicate
  addChatMessage(msg1);
  const afterDuplicate = getChatHistory();
  assert.equal(afterDuplicate.length, 2);
});

test("clearChatHistory removes all messages and dispatches event", (t) => {
  t.mock.method(console, "warn", () => {});
  addChatMessage({ id: "msg-1", sender: "farmer", text: "Q", timestamp: "10:00 AM" });
  assert.equal(getChatHistory().length, 1);

  clearChatHistory();
  assert.equal(getChatHistory().length, 0);
  assert.equal(mockLocalStorage.getItem(CHAT_STORAGE_KEY), null);

  const clearEvent = dispatchedEvents.find((e) => e.type === CHAT_HISTORY_EVENT && e.detail.length === 0);
  assert.ok(clearEvent);
});

test("getChatHistory safely handles corrupt localStorage content", () => {
  // Invalid JSON
  mockLocalStorage.setItem(CHAT_STORAGE_KEY, "invalid-json{{[");
  assert.deepEqual(getChatHistory(), []);

  // Non-array JSON
  mockLocalStorage.setItem(CHAT_STORAGE_KEY, JSON.stringify({ not: "an array" }));
  assert.deepEqual(getChatHistory(), []);

  // Array with malformed messages mixed with valid ones
  mockLocalStorage.setItem(
    CHAT_STORAGE_KEY,
    JSON.stringify([
      { id: "valid-1", sender: "farmer", text: "Valid question", timestamp: "10:00 AM" },
      { id: "", sender: "invalid" },
      null,
      42,
      { id: "valid-2", sender: "ai", text: "Valid answer", timestamp: "10:01 AM" },
    ])
  );
  const sanitized = getChatHistory();
  assert.equal(sanitized.length, 2);
  assert.equal(sanitized[0].id, "valid-1");
  assert.equal(sanitized[1].id, "valid-2");
});

test("toNlpHistory formats messages for multi-turn NLP backend and limits turns", () => {
  const conversation = [
    { id: "1", sender: "farmer", text: "Turn 1", timestamp: "1" },
    { id: "2", sender: "ai", text: "Response 1", timestamp: "2" },
    { id: "3", sender: "farmer", text: "Turn 2", timestamp: "3" },
    { id: "4", sender: "ai", text: "Response 2", timestamp: "4" },
    { id: "5", sender: "farmer", text: "Turn 3", timestamp: "5" },
    { id: "6", sender: "ai", text: "Response 3", timestamp: "6" },
    { id: "7", sender: "farmer", text: "Turn 4", timestamp: "7" },
  ];

  // Default maxTurns is 6
  const nlpContext = toNlpHistory(conversation, 4);
  assert.equal(nlpContext.length, 4);
  assert.deepEqual(nlpContext, [
    { role: "assistant", text: "Response 2" },
    { role: "user", text: "Turn 3" },
    { role: "assistant", text: "Response 3" },
    { role: "user", text: "Turn 4" },
  ]);

  // Graceful with empty/invalid inputs
  assert.deepEqual(toNlpHistory([]), []);
  assert.deepEqual(toNlpHistory(null), []);
});

test("shouldAutoScroll logic respects user intent and scroll position", () => {
  // Case 1: When user sends a message, always auto-scroll
  assert.equal(
    shouldAutoScroll(0, 500, 2000, 150, true),
    true,
    "Should auto-scroll when isUserMessage is true"
  );

  // Case 2: When user is already near bottom (distance <= 150px)
  // scrollHeight = 1000, clientHeight = 500, scrollTop = 400 => distance = 1000 - (400 + 500) = 100 <= 150
  assert.equal(
    shouldAutoScroll(400, 500, 1000, 150, false),
    true,
    "Should auto-scroll when within threshold distance"
  );

  // Case 3: When user scrolled up to read older messages (distance > 150px)
  // scrollHeight = 2000, clientHeight = 500, scrollTop = 200 => distance = 2000 - 700 = 1300 > 150
  assert.equal(
    shouldAutoScroll(200, 500, 2000, 150, false),
    false,
    "Should NOT force auto-scroll when user is scrolled up reading older messages"
  );
});
