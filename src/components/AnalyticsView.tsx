import { ArrowUpRight } from "lucide-react";
import type { Question } from "../types/question";
import { computeDomainStats } from "../utils/questionUtils";

interface AnalyticsViewProps {
  questions: Question[];
  userAnswers: Record<string, string[]>;
  onPracticeDomain: (domain: string) => void;
}

export function AnalyticsView({
  questions,
  userAnswers,
  onPracticeDomain,
}: AnalyticsViewProps) {
  const stats = computeDomainStats(questions, userAnswers);

  return (
    <section className="mx-auto my-8 max-w-[1140px] px-4 sm:px-6">
      <div className="rounded-3xl border border-[#07121c]/20 bg-[#07121c] p-6 text-[#ecf9ff] shadow-xl sm:p-10">
        <div className="mb-2 inline-block border-t border-white/25 pt-2 text-[10px] font-black tracking-[0.13em] text-[#f4511e] uppercase">
          READINESS &amp; COVERAGE MATRIX
        </div>
        <h2 className="font-display text-4xl font-black tracking-tight uppercase sm:text-5xl">
          EXAM DOMAIN <span className="text-[#f4511e]">ANALYTICS</span>
        </h2>
        <p className="mt-2 max-w-2xl text-sm text-[#abc2ce]">
          Track your progress across all AWS Certified DevOps Engineer &ndash; Professional domains. Hit 75%+ consistently before booking your exam.
        </p>

        <div className="mt-6 divide-y divide-white/15">
          {stats.map((st, idx) => {
            const covPct = Math.round((st.answered / st.total) * 100);
            const accPct = st.answered ? Math.round((st.correct / st.answered) * 100) : null;
            return (
              <div
                key={st.domain}
                className="grid grid-cols-1 items-center gap-4 py-4 sm:grid-cols-[50px_1fr_auto]"
              >
                <span className="font-display text-3xl font-black text-[#f4511e]">
                  {String(idx + 1).padStart(2, "0")}
                </span>
                <div>
                  <div className="text-sm font-extrabold tracking-[0.04em] text-white uppercase">
                    {st.domain}
                  </div>
                  <div className="mt-1 text-xs text-[#87a3b0]">
                    Attempted {st.answered} / {st.total} ({covPct}%) &bull; Accuracy:{" "}
                    <span
                      className={`font-bold ${
                        accPct === null
                          ? "text-[#87a3b0]"
                          : accPct >= 75
                          ? "text-emerald-400"
                          : "text-[#f4511e]"
                      }`}
                    >
                      {accPct !== null ? `${accPct}%` : "No attempts yet"}
                    </span>
                  </div>
                  <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className="h-full rounded-full bg-[#f4511e] transition-all"
                      style={{ width: `${covPct}%` }}
                    />
                  </div>
                </div>
                <button
                  onClick={() => onPracticeDomain(st.domain)}
                  className="inline-flex items-center justify-center gap-1.5 rounded-full border border-white/25 px-4 py-2 text-[11px] font-extrabold tracking-[0.08em] text-white uppercase transition hover:border-[#f4511e] hover:bg-[#f4511e]"
                >
                  Practice <ArrowUpRight className="h-3.5 w-3.5" />
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
