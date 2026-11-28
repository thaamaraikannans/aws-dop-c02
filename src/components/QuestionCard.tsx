import { useState, type ReactNode } from "react";
import { ArrowUpRight, Bookmark, CheckCircle2, ChevronDown, MessageSquarePlus, XCircle } from "lucide-react";
import type { Question } from "../types/question";
import { buildGitHubIssueUrl, isAnswerCorrect, parseExplanation } from "../utils/questionUtils";

interface QuestionCardProps {
  question: Question;
  searchTerm: string;
  interactive: boolean;
  isBookmarked: boolean;
  submittedAnswer?: string[];
  forceExpanded: boolean;
  onToggleBookmark: (id: string) => void;
  onSubmitAnswer: (id: string, picked: string[]) => void;
  onResetAnswer: (id: string) => void;
}

function HighlightText({ text, term }: { text: string; term: string }) {
  const cleanTerm = term.trim();
  if (!cleanTerm || cleanTerm.length < 2) return <>{text}</>;
  const escaped = cleanTerm.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const parts = text.split(new RegExp(`(${escaped})`, "gi"));
  return (
    <>
      {parts.map((part, idx) =>
        idx % 2 === 1 ? <mark key={idx}>{part}</mark> : <span key={idx}>{part}</span>
      )}
    </>
  ) as ReactNode;
}

export function QuestionCard({
  question,
  searchTerm,
  interactive,
  isBookmarked,
  submittedAnswer,
  forceExpanded,
  onToggleBookmark,
  onSubmitAnswer,
  onResetAnswer,
}: QuestionCardProps) {
  const [pendingMulti, setPendingMulti] = useState<string[]>([]);
  const [localOpen, setLocalOpen] = useState(false);

  const isMulti = question.required_choices_count > 1;
  const hasSubmitted = Boolean(submittedAnswer && submittedAnswer.length > 0);
  const isCorrect = isAnswerCorrect(question, submittedAnswer);
  const expanded = forceExpanded || localOpen || (interactive && hasSubmitted);
  const parsed = parseExplanation(question.explanation);
  const votesEntries = Object.entries(question.community_votes ?? {});

  const handleOptionClick = (key: string) => {
    if (!interactive || hasSubmitted) return;
    if (!isMulti) {
      onSubmitAnswer(question.id, [key]);
      return;
    }
    setPendingMulti((prev) => {
      if (prev.includes(key)) return prev.filter((k) => k !== key);
      if (prev.length >= question.required_choices_count) return prev;
      return [...prev, key];
    });
  };

  const handleMultiSubmit = () => {
    if (pendingMulti.length === 0) return;
    onSubmitAnswer(question.id, [...pendingMulti].sort());
    setPendingMulti([]);
  };

  return (
    <article className="rounded-3xl border border-[#07121c]/20 bg-[#f6fbfd]/95 p-5 shadow-sm transition hover:border-[#07121c]/45 dark:border-white/15 dark:bg-[#0c1c2a]/90 dark:hover:border-[#f4511e]/60 sm:p-6">
      {/* Editorial Top Meta Strip */}
      <div className="mb-3.5 flex flex-wrap items-center justify-between gap-2 border-b border-[#07121c]/12 pb-3 dark:border-white/10">
        <div className="flex flex-wrap items-center gap-1.5">
          <span
            className={`rounded-full px-2.5 py-0.5 text-[10px] font-black tracking-[0.08em] uppercase ${
              question.source === "bank_b"
                ? "bg-[#f4511e] text-white"
                : "bg-[#07121c] text-white dark:bg-[#63afe5] dark:text-[#07121c]"
            }`}
          >
            {question.source_label}
          </span>
          <span
            className={`rounded-full border px-2.5 py-0.5 text-[10px] font-black tracking-[0.08em] uppercase ${
              isMulti
                ? "border-[#f4511e]/40 bg-[#f4511e]/10 text-[#f4511e]"
                : "border-[#07121c]/20 bg-white text-[#07121c] dark:border-white/15 dark:bg-white/5 dark:text-[#ecf9ff]"
            }`}
          >
            {isMulti ? `CHOOSE ${question.required_choices_count}` : "SINGLE CHOICE"}
          </span>
          <span className="rounded-full border border-[#07121c]/15 bg-white px-2.5 py-0.5 text-[10px] font-extrabold tracking-[0.05em] text-[#07121c]/80 uppercase dark:border-white/15 dark:bg-white/5 dark:text-[#abc2ce]">
            {question.domain}
          </span>
          <span className="font-mono text-[11px] font-bold text-[#07121c]/60 dark:text-[#87a3b0]">
            {question.id}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          {question.source_url && (
            <a
              href={question.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 rounded-full border border-[#07121c]/20 bg-white px-2.5 py-1 text-[10px] font-extrabold tracking-[0.06em] text-[#07121c] uppercase transition hover:border-[#f4511e] hover:text-[#f4511e] dark:border-white/15 dark:bg-white/5 dark:text-[#ecf9ff]"
            >
              {question.source === "bank_b" ? "VIDEO" : "REF"}
              <ArrowUpRight className="h-3 w-3 text-[#f4511e]" />
            </a>
          )}
          <a
            href={buildGitHubIssueUrl(question)}
            target="_blank"
            rel="noopener noreferrer"
            title="Report typo or improve explanation on GitHub"
            className="grid h-7 w-7 place-items-center rounded-full border border-[#07121c]/15 bg-white text-[#07121c]/70 transition hover:border-[#f4511e] hover:text-[#f4511e] dark:border-white/15 dark:bg-white/5 dark:text-[#abc2ce]"
          >
            <MessageSquarePlus className="h-3.5 w-3.5" />
          </a>
          <button
            onClick={() => onToggleBookmark(question.id)}
            className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-[10px] font-extrabold tracking-[0.06em] uppercase transition ${
              isBookmarked
                ? "border-[#f4511e] bg-[#f4511e] text-white"
                : "border-[#07121c]/20 bg-white text-[#07121c] hover:border-[#f4511e] dark:border-white/15 dark:bg-white/5 dark:text-[#ecf9ff]"
            }`}
          >
            <Bookmark className={`h-3 w-3 ${isBookmarked ? "fill-current" : ""}`} />
            {isBookmarked ? "SAVED" : "SAVE"}
          </button>
        </div>
      </div>

      <p className="mb-4 text-[15px] leading-[1.68] font-medium text-[#07121c] dark:text-[#ecf9ff]">
        <HighlightText text={question.question} term={searchTerm} />
      </p>

      <div className="space-y-2">
        {question.options_list.map((opt) => {
          const isCorr = question.correct_answers.includes(opt.key);
          const wasPicked = submittedAnswer?.includes(opt.key) ?? false;
          const isPending = pendingMulti.includes(opt.key);

          let rowStyle =
            "border-[#07121c]/15 bg-white text-[#07121c]/90 dark:border-white/10 dark:bg-[#07121c]/70 dark:text-[#cbd5e1]";
          if (interactive && !hasSubmitted) {
            rowStyle += " cursor-pointer hover:border-[#f4511e] hover:bg-[#ddf3ff]/70 dark:hover:bg-[#f4511e]/10";
            if (isPending) {
              rowStyle =
                "cursor-pointer border-[#f4511e] bg-[#f4511e]/12 text-[#07121c] ring-1 ring-[#f4511e] dark:text-white";
            }
          } else if (interactive && hasSubmitted) {
            if (isCorr) {
              rowStyle = "border-emerald-600 bg-emerald-500/15 text-[#07121c] dark:text-white";
            } else if (wasPicked && !isCorr) {
              rowStyle = "border-red-600 bg-red-500/15 text-[#07121c] dark:text-white";
            }
          }

          return (
            <div
              key={opt.key}
              onClick={() => handleOptionClick(opt.key)}
              className={`flex items-start gap-3 rounded-2xl border px-3.5 py-2.5 text-sm leading-relaxed transition ${rowStyle}`}
            >
              <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full border border-[#07121c]/25 bg-[#ddf3ff] text-xs font-black text-[#07121c] dark:border-white/20 dark:bg-white/10 dark:text-white">
                {opt.key}
              </span>
              <span className="flex-1">
                <HighlightText text={opt.text} term={searchTerm} />
              </span>
            </div>
          );
        })}
      </div>

      {interactive && (
        <div className="mt-3.5 flex flex-wrap items-center gap-2.5">
          {isMulti && !hasSubmitted && (
            <button
              onClick={handleMultiSubmit}
              disabled={pendingMulti.length === 0}
              className="rounded-full bg-[#f4511e] px-4 py-1.5 text-[11px] font-black tracking-[0.08em] text-white uppercase transition hover:brightness-110 disabled:opacity-45"
            >
              Check Answer ({pendingMulti.length}/{question.required_choices_count})
            </button>
          )}
          {hasSubmitted && (
            <>
              <button
                onClick={() => {
                  setPendingMulti([]);
                  onResetAnswer(question.id);
                }}
                className="rounded-full border border-[#07121c]/25 bg-white px-3.5 py-1.5 text-[11px] font-extrabold tracking-[0.06em] text-[#07121c] uppercase hover:border-[#f4511e] dark:border-white/20 dark:bg-white/10 dark:text-white"
              >
                Try Again
              </button>
              {question.correct_answers.length === 0 ? (
                <span className="rounded-full bg-white px-3 py-1 text-xs font-bold text-[#07121c]/70">
                  Answer pending community review
                </span>
              ) : isCorrect ? (
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-extrabold text-emerald-700 dark:text-emerald-300">
                  <CheckCircle2 className="h-3.5 w-3.5" /> CORRECT
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 rounded-full bg-red-500/15 px-3 py-1 text-xs font-extrabold text-red-700 dark:text-red-300">
                  <XCircle className="h-3.5 w-3.5" /> INCORRECT (PICKED {submittedAnswer?.join(", ")})
                </span>
              )}
            </>
          )}
        </div>
      )}

      <div className="mt-4 border-t border-[#07121c]/10 pt-3 dark:border-white/10">
        <button
          onClick={() => setLocalOpen((o) => !o)}
          className="inline-flex items-center gap-1.5 text-xs font-extrabold tracking-[0.06em] text-[#f4511e] uppercase hover:underline"
        >
          <ChevronDown className={`h-4 w-4 transition-transform ${expanded ? "rotate-180" : ""}`} />
          {expanded ? "Hide Answer & Explanation" : "Reveal Answer & Explanation"}
        </button>

        {expanded && (
          <div className="mt-3 rounded-2xl border border-[#07121c]/15 bg-[#07121c] p-5 text-[#ecf9ff]">
            <div className="font-display text-2xl font-black tracking-tight text-white uppercase">
              ANSWER:{" "}
              <span className="text-[#f4511e]">
                {question.correct_answers.length > 0
                  ? question.correct_answers.join(", ")
                  : "PENDING REVIEW"}
              </span>
            </div>

            {votesEntries.length > 0 && (
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                {votesEntries.map(([k, v]) => (
                  <span
                    key={k}
                    className="rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-bold text-[#ddf3ff]"
                  >
                    {k}: {v} votes
                  </span>
                ))}
              </div>
            )}

            {parsed.reasoning && (
              <p className="mt-3 text-sm leading-relaxed text-[#cbd5e1]">
                <strong className="text-[#70d8ff]">Reasoning: </strong>
                <HighlightText text={parsed.reasoning} term={searchTerm} />
              </p>
            )}
            {parsed.distractors && (
              <p className="mt-2.5 text-sm leading-relaxed text-[#cbd5e1]">
                <strong className="text-[#70d8ff]">Distractor Analysis: </strong>
                <HighlightText text={parsed.distractors} term={searchTerm} />
              </p>
            )}
            {parsed.examTip && (
              <div className="mt-3 rounded-xl border-l-4 border-[#f4511e] bg-[#f4511e]/15 px-3.5 py-2.5 text-xs leading-relaxed text-[#ecf9ff]">
                <strong className="text-[#f4511e] uppercase">Exam Tip: </strong>
                <HighlightText text={parsed.examTip} term={searchTerm} />
              </div>
            )}

            {question.top_comments && question.top_comments.length > 0 && (
              <div className="mt-3.5 border-t border-white/15 pt-3">
                <div className="text-[10px] font-black tracking-[0.1em] text-[#87a3b0] uppercase">
                  Peer Discussion Notes
                </div>
                <div className="mt-2 space-y-2">
                  {question.top_comments.map((c, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-white/10 bg-white/5 p-3 text-xs text-[#cbd5e1]"
                    >
                      <span className="font-bold text-white">{c.author}</span>
                      {c.selected_answer && <span> &bull; Picked {c.selected_answer}</span>}
                      {c.upvotes ? <span> &bull; {c.upvotes} upvotes</span> : null}
                      <div className="mt-1">
                        <HighlightText text={c.comment} term={searchTerm} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
