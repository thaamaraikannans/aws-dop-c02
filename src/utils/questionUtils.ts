import type { DomainStat, Question } from "../types/question";

export function isAnswerCorrect(question: Question, picked: string[] | undefined): boolean {
  if (!picked || picked.length === 0 || question.correct_answers.length === 0) {
    return false;
  }
  const a = [...picked].sort().join(",");
  const b = [...question.correct_answers].sort().join(",");
  return a === b;
}

export interface ParsedExplanation {
  reasoning: string;
  distractors: string;
  examTip: string;
}

export function parseExplanation(text: string): ParsedExplanation {
  if (!text) {
    return { reasoning: "", distractors: "", examTip: "" };
  }
  const tipRegex =
    /(?=Exam tip\.|Here's a useful exam tip\.|Keep this point in mind|The main takeaway is|A helpful shortcut is this\.)/i;
  const tipParts = text.split(tipRegex);
  const mainPart = tipParts[0] || "";
  const examTip = tipParts.slice(1).join(" ").trim();

  const distRegex =
    /(?=Now let's rule out|Here's why the alternatives|The other choices do not work|The remaining options can be eliminated|Let's quickly check the incorrect)/i;
  const mainParts = mainPart.split(distRegex);

  return {
    reasoning: (mainParts[0] || "").trim(),
    distractors: mainParts.slice(1).join(" ").trim(),
    examTip,
  };
}

export function computeDomainStats(
  questions: Question[],
  userAnswers: Record<string, string[]>
): DomainStat[] {
  const map = new Map<string, DomainStat>();
  for (const q of questions) {
    const curr = map.get(q.domain) ?? {
      domain: q.domain,
      total: 0,
      answered: 0,
      correct: 0,
    };
    curr.total += 1;
    const picked = userAnswers[q.id];
    if (picked && picked.length > 0) {
      curr.answered += 1;
      if (isAnswerCorrect(q, picked)) {
        curr.correct += 1;
      }
    }
    map.set(q.domain, curr);
  }
  return Array.from(map.values()).sort((a, b) => b.total - a.total);
}

export function shuffleArray<T>(items: T[]): T[] {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export function buildGitHubIssueUrl(q: Question): string {
  const title = encodeURIComponent(`[Question Feedback] ${q.id}: Issue or clarification`);
  const body = encodeURIComponent(
    `### Question Reference\n- **ID:** ${q.id}\n- **Source:** ${q.source_label}\n- **Domain:** ${q.domain}\n\n### Suggested Improvement / Issue\n<!-- Describe any typo, answer correction, or AWS doc link to add -->\n`
  );
  return `https://github.com/thaamaraikannans/aws-dop-c02/issues/new?title=${title}&body=${body}`;
}
