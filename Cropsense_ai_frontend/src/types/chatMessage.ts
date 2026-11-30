export interface ChatMessage {
  id: string;
  sender: "farmer" | "ai";
  text: string;
  timestamp: string;
}
