export interface OptionItem {
  key: string;
  text: string;
}

export interface PeerComment {
  author: string;
  selected_answer?: string;
  upvotes?: number;
  comment: string;
}

export interface Question {
  id: string;
  source: "bank_a" | "bank_b";
  source_label: string;
  set_number: number | null;
  topic: number;
  question_number: number;
  domain: string;
  exam: string;
  type: "single_choice" | "multiple_choice";
  required_choices_count: number;
  question: string;
  options: Record<string, string>;
  options_list: OptionItem[];
  correct_answers: string[];
  explanation: string;
  source_url: string;
  community_votes?: Record<string, number>;
  top_comments?: PeerComment[];
}

export type AppMode = "study" | "quiz" | "exam" | "analytics";
export type SourceFilter = "all" | "bank_a" | "bank_b";
export type TypeFilter = "all" | "single_choice" | "multiple_choice";
export type StatusFilter = "all" | "bookmarked" | "unanswered" | "incorrect" | "correct";

export interface DomainStat {
  domain: string;
  total: number;
  answered: number;
  correct: number;
}
