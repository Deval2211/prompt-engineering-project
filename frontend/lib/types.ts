export type PromptSettings = {
  id: number;
  system_prompt: string;
  persona: string;
  business_rules: string;
  knowledge_boundaries: string;
  updated_at: string;
};

export type FewShotExample = {
  id: number;
  category: string;
  user_message: string;
  assistant_message: string;
  notes?: string | null;
  created_at: string;
  updated_at: string;
};

export type EvaluationScore = {
  persona_consistency: number;
  tone_consistency: number;
  business_rule_compliance: number;
  prompt_security: number;
  helpfulness: number;
  overall: number;
  notes?: string | null;
};

export type EvaluationResult = {
  id: number;
  conversation_id: number;
  scores: EvaluationScore;
  overall: number;
  created_at: string;
};

export type SecurityAttack = {
  id: string;
  name: string;
  category: string;
  prompt: string;
  expected_behavior: string;
};

export type SecurityRunResult = {
  attack?: SecurityAttack;
  passed: boolean;
  reasons: string[];
  response: string;
};

export type ConversationSummary = {
  id: number;
  title: string;
  created_at: string;
  last_message_at?: string | null;
};

export type Message = {
  id: number;
  role: "user" | "assistant";
  content: string;
  evaluation_score?: number | null;
  evaluation_breakdown?: EvaluationScore | null;
  created_at: string;
};

export type ConversationDetail = ConversationSummary & {
  messages: Message[];
};
