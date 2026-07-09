export type Role = "user" | "assistant";

export type Message = {
  id: number;
  role: Role;
  content: string;
};

export type HistoryItem = {
  role: Role;
  content: string;
};
