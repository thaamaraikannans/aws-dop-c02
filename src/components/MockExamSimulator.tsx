import { useEffect, useState } from "react";
import { Flag, Play, RotateCcw } from "lucide-react";
import type { Question, SourceFilter } from "../types/question";
import { isAnswerCorrect, parseExplanation, shuffleArray } from "../utils/questionUtils";

interface MockExamSimulatorProps {
  questions: Question[];
  autoStartCount?: number | null;
  onExit: () => void;
}

export function MockExamSimulator({
  questions,
  autoStartCount,
  onExit,
}: MockExamSimulatorProps) {
  const [source, setSource] = useState<SourceFilter>("all");
  const [count, setCount] = useState<number>(autoStartCount ?? 25);
  const [examQuestions, setExamQuestions] = useState<Question[]>([]);
  const [answers, setAnswers] = useState<Record<string, string[]>>({});
  const [flagged, setFlagged] = useState<Set<string>>(new Set());
  const [idx, setIdx] = useState(0);
  const [submitted, setSubmitted] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [active, setActive] = useState(false);

  const startExam = (src: SourceFilter, qCount: number) => {
    const pool = questions.filter(
      (q) => q.correct_answers.length > 0 && (src === "all" || q.source === src)
    );
    const chosen = shuffleArray(pool).slice(0, qCount);
    setExamQuestions(chosen);
    setAnswers({});
    setFlagged(new Set());
    setIdx(0);
    setSubmitted(false);
    setSecondsLeft(Math.round(chosen.length * 144));
    setActive(true);
  };

  useEffect(() => {
    if (autoStartCount) {
      startExam("all", autoStartCount);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoStartCount]);

  useEffect(() => {
    if (!active || submitted) return;
    const id = window.setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          setSubmitted(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
  }, [active, submitted]);

  if (!active || examQuestions.length === 0) {
    return (
      <section className="mx-auto my-8 max-w-2xl px-4">
        <div className="hard-shadow rounded-3xl border border-[#07121c] bg-[#07121c] p-8 text-[#ecf9ff]">
          <div className="mb-2 inline-block border-t border-white/25 pt-2 text-[10px] font-black tracking-[0.13em] text-[#f4511e] uppercase">
            TIMED SIMULATION ENGINE
          </div>
          <h2 className="font-display text-4xl font-black tracking-tight uppercase sm:text-5xl">
            MOCK <span className="text-[#f4511e]">EXAM</span> SIMULATOR
          </h2>
          <p className="mt-2 text-sm text-[#abc2ce]">
            Simulate AWS DOP-C02 exam pacing with a countdown timer, question navigator palette, flag-for-review, and domain-level score report.
          </p>

          <div className="my-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-[10px] font-black tracking-[0.1em] text-[#87a3b0] uppercase">
                Question Bank
              </label>
              <select
                value={source}
                onChange={(e) => setSource(e.target.value as SourceFilter)}
                className="w-full rounded-xl border border-white/20 bg-white/10 px-3 py-2.5 text-sm font-semibold text-white"
              >
                <option value="all" className="text-[#07121c]">All Banks (839 Qs)</option>
                <option value="bank_a" className="text-[#07121c]">Core Question Bank (410 Qs)</option>
                <option value="bank_b" className="text-[#07121c]">Practice Sets 1–23 (429 Qs)</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-[10px] font-black tracking-[0.1em] text-[#87a3b0] uppercase">
                Length &amp; Time Limit
              </label>
              <select
                value={count}
                onChange={(e) => setCount(Number(e.target.value))}
                className="w-full rounded-xl border border-white/20 bg-white/10 px-3 py-2.5 text-sm font-semibold text-white"
              >
                <option value={10} className="text-[#07121c]">10 Questions (24 mins)</option>
                <option value={25} className="text-[#07121c]">25 Questions (60 mins)</option>
                <option value={50} className="text-[#07121c]">50 Questions (120 mins)</option>
                <option value={75} className="text-[#07121c]">75 Questions (Full 180 mins)</option>
              </select>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              onClick={() => startExam(source, count)}
              className="inline-flex items-center gap-2 rounded-full bg-[#f4511e] px-6 py-2.5 text-xs font-black tracking-[0.09em] text-white uppercase transition hover:brightness-110"
            >
              <Play className="h-4 w-4 fill-current" /> Start Mock Exam
            </button>
            <button
              onClick={onExit}
              className="rounded-full border border-white/25 px-5 py-2.5 text-xs font-extrabold tracking-[0.08em] text-white uppercase hover:bg-white/10"
            >
              Back to Study Bank
            </button>
          </div>
        </div>
      </section>
    );
  }

  const currentQ = examQuestions[idx];
  const picked = answers[currentQ.id] ?? [];
  const isMulti = currentQ.required_choices_count > 1;
  const mins = Math.floor(secondsLeft / 60);
  const secs = secondsLeft % 60;

  const toggleOption = (key: string) => {
    if (submitted) return;
    setAnswers((prev) => {
      if (!isMulti) return { ...prev, [currentQ.id]: [key] };
      const curr = prev[currentQ.id] ?? [];
      const next = curr.includes(key)
        ? curr.filter((k) => k !== key)
        : curr.length < currentQ.required_choices_count
        ? [...curr, key]
        : curr;
      return { ...prev, [currentQ.id]: next };
    });
  };

  const toggleFlag = () => {
    setFlagged((prev) => {
      const next = new Set(prev);
      if (next.has(currentQ.id)) next.delete(currentQ.id);
      else next.add(currentQ.id);
      return next;
    });
  };

  let correctCount = 0;
  const domainMap = new Map<string, { ok: number; total: number }>();
  if (submitted) {
    for (const q of examQuestions) {
      const ok = isAnswerCorrect(q, answers[q.id]);
      if (ok) correctCount++;
      const d = domainMap.get(q.domain) ?? { ok: 0, total: 0 };
      d.total++;
      if (ok) d.ok++;
      domainMap.set(q.domain, d);
    }
  }
  const pct = examQuestions.length ? Math.round((correctCount / examQuestions.length) * 100) : 0;
  const parsedExp = submitted ? parseExplanation(currentQ.explanation) : null;

  return (
    <section className="mx-auto my-6 max-w-[1140px] px-4 sm:px-6">
      {submitted && (
        <div className="mb-5 rounded-3xl border border-[#07121c] bg-[#07121c] p-6 text-white shadow-xl">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-[10px] font-black tracking-[0.12em] text-[#f4511e] uppercase">
                Mock Exam Complete
              </div>
              <h2 className="mt-1 font-display text-4xl font-black uppercase">
                SCORE: {correctCount} / {examQuestions.length} ({pct}%) &mdash;{" "}
                <span className={pct >= 75 ? "text-emerald-400" : "text-[#f4511e]"}>
                  {pct >= 75 ? "PASS (75%+)" : "KEEP PRACTICING (<75%)"}
                </span>
              </h2>
            </div>
            <button
              onClick={() => setActive(false)}
              className="inline-flex items-center gap-1.5 rounded-full bg-[#f4511e] px-5 py-2.5 text-xs font-black tracking-[0.08em] text-white uppercase hover:brightness-110"
            >
              <RotateCcw className="h-4 w-4" /> New Mock Exam
            </button>
          </div>
          <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from(domainMap.entries()).map(([dom, st]) => (
              <div
                key={dom}
                className="rounded-2xl border border-white/15 bg-white/5 p-3 text-xs"
              >
                <div className="font-bold text-white">{dom}</div>
                <div className="mt-1 text-[#abc2ce]">
                  {st.ok} / {st.total} ({Math.round((st.ok / st.total) * 100)}%)
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div>
          <article className="rounded-3xl border border-[#07121c]/20 bg-[#f6fbfd]/95 p-6 shadow-sm dark:border-white/15 dark:bg-[#0c1c2a]/90">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-[#07121c]/10 pb-3 dark:border-white/10">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-full bg-[#07121c] px-3 py-1 text-[10px] font-black tracking-[0.08em] text-white uppercase dark:bg-[#f4511e]">
                  Q {idx + 1} / {examQuestions.length}
                </span>
                <span className="rounded-full border border-[#f4511e]/40 bg-[#f4511e]/10 px-2.5 py-0.5 text-[10px] font-black text-[#f4511e] uppercase">
                  {isMulti ? `CHOOSE ${currentQ.required_choices_count}` : "SINGLE CHOICE"}
                </span>
                <span className="rounded-full border border-[#07121c]/15 bg-white px-2.5 py-0.5 text-[10px] font-bold text-[#07121c]/75 uppercase dark:border-white/15 dark:bg-white/5 dark:text-[#abc2ce]">
                  {currentQ.domain}
                </span>
              </div>
              <span className="font-mono text-xs font-bold text-[#07121c]/60 dark:text-[#87a3b0]">
                {currentQ.id}
              </span>
            </div>

            <p className="mb-5 text-[15px] leading-[1.68] font-medium text-[#07121c] dark:text-[#ecf9ff]">
              {currentQ.question}
            </p>

            <div className="space-y-2.5">
              {currentQ.options_list.map((opt) => {
                const isSel = picked.includes(opt.key);
                const isCorr = currentQ.correct_answers.includes(opt.key);
                let style =
                  "border-[#07121c]/15 bg-white text-[#07121c]/90 hover:border-[#f4511e] dark:border-white/10 dark:bg-[#07121c]/70 dark:text-[#cbd5e1]";
                if (submitted) {
                  if (isCorr) style = "border-emerald-600 bg-emerald-500/15 text-[#07121c] dark:text-white";
                  else if (isSel) style = "border-red-600 bg-red-500/15 text-[#07121c] dark:text-white";
                } else if (isSel) {
                  style = "border-[#f4511e] bg-[#f4511e]/12 text-[#07121c] ring-1 ring-[#f4511e] dark:text-white";
                }
                return (
                  <div
                    key={opt.key}
                    onClick={() => toggleOption(opt.key)}
                    className={`flex cursor-pointer items-start gap-3 rounded-2xl border px-3.5 py-2.5 text-sm leading-relaxed transition ${style}`}
                  >
                    <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full border border-[#07121c]/25 bg-[#ddf3ff] text-xs font-black text-[#07121c] dark:border-white/20 dark:bg-white/10 dark:text-white">
                      {opt.key}
                    </span>
                    <span>{opt.text}</span>
                  </div>
                );
              })}
            </div>

            {submitted && parsedExp && (
              <div className="mt-5 rounded-2xl bg-[#07121c] p-5 text-sm text-[#ecf9ff]">
                <div className="font-display text-xl font-black uppercase">
                  CORRECT ANSWER:{" "}
                  <span className="text-[#f4511e]">{currentQ.correct_answers.join(", ")}</span>{" "}
                  <span className="text-xs font-semibold text-[#87a3b0]">
                    {picked.length ? `(Picked: ${picked.join(", ")})` : "(Unanswered)"}
                  </span>
                </div>
                {parsedExp.reasoning && (
                  <p className="mt-2 text-[#cbd5e1]">{parsedExp.reasoning}</p>
                )}
                {parsedExp.distractors && (
                  <p className="mt-2 text-[#cbd5e1]">{parsedExp.distractors}</p>
                )}
                {parsedExp.examTip && (
                  <p className="mt-2 font-semibold text-[#f4511e]">Exam Tip: {parsedExp.examTip}</p>
                )}
              </div>
            )}
          </article>

          <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
            <div className="flex gap-2">
              <button
                disabled={idx === 0}
                onClick={() => setIdx((i) => Math.max(0, i - 1))}
                className="rounded-full border border-[#07121c]/20 bg-white px-4 py-2 text-xs font-extrabold tracking-[0.06em] text-[#07121c] uppercase disabled:opacity-40 dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
              >
                &larr; Prev
              </button>
              <button
                disabled={idx === examQuestions.length - 1}
                onClick={() => setIdx((i) => Math.min(examQuestions.length - 1, i + 1))}
                className="rounded-full border border-[#07121c]/20 bg-white px-4 py-2 text-xs font-extrabold tracking-[0.06em] text-[#07121c] uppercase disabled:opacity-40 dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
              >
                Next &rarr;
              </button>
            </div>
            {!submitted && (
              <div className="flex gap-2">
                <button
                  onClick={toggleFlag}
                  className={`inline-flex items-center gap-1.5 rounded-full border px-4 py-2 text-xs font-extrabold uppercase ${
                    flagged.has(currentQ.id)
                      ? "border-[#f4511e] bg-[#f4511e] text-white"
                      : "border-[#07121c]/20 bg-white text-[#07121c] dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
                  }`}
                >
                  <Flag className="h-3.5 w-3.5" />
                  {flagged.has(currentQ.id) ? "Flagged" : "Flag"}
                </button>
                <button
                  onClick={() => setSubmitted(true)}
                  className="rounded-full bg-[#07121c] px-5 py-2 text-xs font-black tracking-[0.08em] text-white uppercase hover:bg-[#f4511e] dark:bg-[#f4511e]"
                >
                  Submit Exam
                </button>
              </div>
            )}
          </div>
        </div>

        <aside className="rounded-3xl border border-[#07121c]/20 bg-[#07121c] p-5 text-white shadow-lg lg:sticky lg:top-24">
          <div className="rounded-2xl border border-white/15 bg-white/5 py-3 text-center font-display text-4xl font-black tracking-tight text-[#f4511e]">
            {String(mins).padStart(2, "0")}:{String(secs).padStart(2, "0")}
          </div>
          <div className="mt-3 flex justify-between text-[11px] font-bold tracking-[0.06em] text-[#87a3b0] uppercase">
            <span>
              {examQuestions.filter((q) => (answers[q.id]?.length ?? 0) > 0).length} /{" "}
              {examQuestions.length} done
            </span>
            <span>{flagged.size} flagged</span>
          </div>

          <div className="my-4 grid max-h-72 grid-cols-5 gap-1.5 overflow-y-auto">
            {examQuestions.map((item, i) => {
              const isCurr = i === idx;
              const isAns = (answers[item.id]?.length ?? 0) > 0;
              const isFlg = flagged.has(item.id);
              let dotClass = "border-white/15 bg-white/5 text-[#abc2ce]";
              if (submitted) {
                dotClass = isAnswerCorrect(item, answers[item.id])
                  ? "border-emerald-400/50 bg-emerald-500/20 text-emerald-300"
                  : "border-red-400/50 bg-red-500/20 text-red-300";
              } else if (isAns) {
                dotClass = "border-[#63afe5]/50 bg-[#63afe5]/25 text-white";
              }
              if (isFlg && !submitted) {
                dotClass += " ring-1 ring-[#f4511e]";
              }
              return (
                <button
                  key={item.id}
                  onClick={() => setIdx(i)}
                  className={`rounded-xl border py-1.5 text-xs font-extrabold transition ${dotClass} ${
                    isCurr ? "ring-2 ring-white" : ""
                  }`}
                >
                  {i + 1}
                </button>
              );
            })}
          </div>

          <button
            onClick={() => setActive(false)}
            className="w-full rounded-full border border-white/25 py-2 text-[11px] font-extrabold tracking-[0.08em] text-white uppercase hover:bg-white/10"
          >
            Configure New Exam
          </button>
        </aside>
      </div>
    </section>
  );
}
