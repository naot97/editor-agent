export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export type UploadResponse = {
  session_id: string;
  filename: string;
  size: number;
};
