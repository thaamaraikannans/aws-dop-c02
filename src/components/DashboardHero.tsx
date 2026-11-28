import { ArrowUpRight, Play } from "lucide-react";

interface DashboardHeroProps {
  mode: "study" | "quiz";
  total: number;
  bankACount: number;
  bankBCount: number;
  answeredCount: number;
  correctCount: number;
  savedCount: number;
  onQuickExam: () => void;
}

export function DashboardHero({
  mode,
  total,
  bankACount,
  bankBCount,
  answeredCount,
  correctCount,
  savedCount,
  onQuickExam,
}: DashboardHeroProps) {
  const accuracyPct = answeredCount ? Math.round((correctCount / answeredCount) * 100) : null;
  const isQuiz = mode === "quiz";

  return (
    <section className="mx-auto mt-4 max-w-[1140px] px-4 sm:px-6">
      <div className="relative overflow-hidden rounded-2xl border border-[#07121c]/20 bg-[#07121c] px-5 py-4 text-[#ecf9ff] shadow-[0_14px_35px_rgba(7,18,28,0.22)] dark:border-white/15">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-16 -right-12 h-44 w-44 rounded-full bg-[#f4511e]/25 blur-3xl"
        />

        <div className="relative z-10 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2.5">
              <h2 className="font-display text-2xl leading-none font-black tracking-[-0.02em] uppercase sm:text-3xl">
                DOP-C02{" "}
                <span className="text-[#f4511e]">
                  {isQuiz ? "INTERACTIVE QUIZ" : "STUDY BANK"}
                </span>
              </h2>
              <span className="rounded-full border border-white/15 bg-white/5 px-2.5 py-0.5 text-[10px] font-bold tracking-[0.06em] text-[#abc2ce] uppercase">
                {bankACount} Core + {bankBCount} Practice Sets
              </span>
            </div>
            <p className="mt-1.5 text-xs text-[#abc2ce]">
              {isQuiz
                ? "Click options A–G for instant grading, accuracy tracking, and Focus View."
                : "Browse all scenarios by AWS domain and reveal Reasoning, Distractor Analysis & Exam Tips."}
            </p>
          </div>

          <div className="flex shrink-0 flex-wrap items-center gap-4 sm:gap-5">
            <div className="flex flex-col">
              <strong className="font-display text-2xl leading-none font-black tracking-[-0.03em]">
                {total}
              </strong>
              <span className="mt-0.5 text-[9px] font-extrabold tracking-[0.1em] text-[#87a3b0] uppercase">
                TOTAL QS
              </span>
            </div>
            <div className="flex flex-col">
              <strong className="font-display text-2xl leading-none font-black tracking-[-0.03em] text-[#f4511e]">
                {answeredCount}
              </strong>
              <span className="mt-0.5 text-[9px] font-extrabold tracking-[0.1em] text-[#87a3b0] uppercase">
                ATTEMPTED
              </span>
            </div>
            <div className="flex flex-col">
              <strong className="font-display text-2xl leading-none font-black tracking-[-0.03em]">
                {accuracyPct !== null ? `${accuracyPct}%` : "--"}
              </strong>
              <span className="mt-0.5 text-[9px] font-extrabold tracking-[0.1em] text-[#87a3b0] uppercase">
                ACCURACY
              </span>
            </div>
            <div className="flex flex-col">
              <strong className="font-display text-2xl leading-none font-black tracking-[-0.03em]">
                {savedCount}
              </strong>
              <span className="mt-0.5 text-[9px] font-extrabold tracking-[0.1em] text-[#87a3b0] uppercase">
                SAVED
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={onQuickExam}
                className="inline-flex items-center gap-1.5 rounded-full bg-[#f4511e] px-3.5 py-2 text-[10px] font-black tracking-[0.08em] text-white uppercase transition hover:brightness-110"
              >
                <Play className="h-3 w-3 fill-current" />
                25-Q Mock Exam
              </button>
              <a
                href="https://github.com/thaamaraikannans/aws-dop-c02"
                target="_blank"
                rel="noopener noreferrer"
                title="Open GitHub Repository"
                className="inline-flex items-center gap-1 rounded-full border border-white/20 bg-white/5 px-3 py-2 text-[10px] font-extrabold tracking-[0.08em] text-[#ecf9ff] uppercase transition hover:border-white/50"
              >
                REPO <ArrowUpRight className="h-3 w-3 text-[#f4511e]" />
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
