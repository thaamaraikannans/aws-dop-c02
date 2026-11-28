import { ArrowUpRight, Play } from "lucide-react";

interface DashboardHeroProps {
  total: number;
  bankACount: number;
  bankBCount: number;
  answeredCount: number;
  correctCount: number;
  savedCount: number;
  onQuickExam: () => void;
}

export function DashboardHero({
  total,
  bankACount,
  bankBCount,
  answeredCount,
  correctCount,
  savedCount,
  onQuickExam,
}: DashboardHeroProps) {
  const accuracyPct = answeredCount ? Math.round((correctCount / answeredCount) * 100) : 0;

  return (
    <section className="mx-auto mt-8 max-w-[1140px] px-4 sm:px-6">
      <div className="relative overflow-hidden rounded-3xl border border-[#07121c]/20 bg-[#07121c] p-6 text-[#ecf9ff] shadow-[0_24px_60px_rgba(7,18,28,0.28)] dark:border-white/15 sm:p-10">
        {/* Radial glow inside dark hero card */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full bg-[#f4511e]/25 blur-3xl"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-[#63afe5]/20 blur-3xl"
        />

        {/* Floating glass tech pills (mirroring port-for-ig hero) */}
        <div className="relative z-10 mb-6 flex flex-wrap items-center gap-2.5">
          <a
            href="https://github.com/thaamaraikannans/aws-dop-c02"
            target="_blank"
            rel="noopener noreferrer"
            className="group inline-flex items-center gap-2.5 rounded-xl border border-[#ddf3ff]/35 bg-gradient-to-br from-[#0c1f2d]/85 to-[#234657]/65 px-3.5 py-2 backdrop-blur-md transition hover:border-white/75"
          >
            <span className="h-2 w-2 rounded-full bg-[#f4511e] shadow-[0_0_0_4px_rgba(244,81,30,0.2)]" />
            <span className="grid gap-0.5">
              <strong className="text-[10px] font-extrabold tracking-[0.1em] uppercase">
                OPEN SOURCE REPO
              </strong>
              <small className="text-[9px] font-bold tracking-[0.06em] text-[#eef6fb]/65 uppercase">
                @thaamaraikannans
              </small>
            </span>
            <ArrowUpRight className="h-4 w-4 text-[#f4511e] transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </a>

          <button
            onClick={onQuickExam}
            className="group inline-flex items-center gap-2.5 rounded-xl border border-[#f4511e]/60 bg-[#f4511e] px-4 py-2 text-[#07121c] transition hover:brightness-110"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            <span className="grid gap-0.5 text-left">
              <strong className="text-[10px] font-black tracking-[0.1em] uppercase">
                LAUNCH 25-Q MOCK EXAM
              </strong>
              <small className="text-[9px] font-bold tracking-[0.06em] text-[#07121c]/75 uppercase">
                60 MIN TIMED SIMULATOR
              </small>
            </span>
          </button>
        </div>

        <div className="relative z-10">
          <div className="mb-2 inline-block border-t border-white/25 pt-2 text-[10px] font-black tracking-[0.14em] text-[#87a3b0] uppercase">
            AWS CERTIFIED DEVOPS ENGINEER &mdash; PROFESSIONAL
          </div>
          <h2 className="font-display text-5xl leading-[0.88] font-black tracking-[-0.03em] uppercase sm:text-7xl">
            DOP-C02 <span className="text-[#f4511e]">PRACTICE</span> HUB
          </h2>
          <p className="mt-4 max-w-2xl text-sm leading-relaxed text-[#abc2ce] sm:text-base">
            Master production AWS DevOps architectures across {total} curated scenarios ({bankACount} Core Bank + {bankBCount} Video Practice Sets), instant feedback quizzes, and domain readiness analytics.
          </p>
        </div>

        {/* 4-Column Stats Strip (mirroring .stats) */}
        <div className="relative z-10 mt-8 grid grid-cols-2 gap-6 border-t border-white/15 pt-6 sm:grid-cols-4">
          <div>
            <strong className="font-display text-4xl leading-none font-black tracking-[-0.04em] sm:text-5xl">
              {total}
            </strong>
            <span className="mt-1.5 text-[10px] font-extrabold tracking-[0.11em] text-[#87a3b0] uppercase">
              TOTAL SCENARIOS
            </span>
          </div>
          <div>
            <strong className="font-display text-4xl leading-none font-black tracking-[-0.04em] text-[#f4511e] sm:text-5xl">
              {answeredCount}
            </strong>
            <span className="mt-1.5 text-[10px] font-extrabold tracking-[0.11em] text-[#87a3b0] uppercase">
              ATTEMPTED SO FAR
            </span>
          </div>
          <div>
            <strong className="font-display text-4xl leading-none font-black tracking-[-0.04em] sm:text-5xl">
              {answeredCount ? `${accuracyPct}%` : "--"}
            </strong>
            <span className="mt-1.5 text-[10px] font-extrabold tracking-[0.11em] text-[#87a3b0] uppercase">
              ACCURACY (BAR: 75%)
            </span>
          </div>
          <div>
            <strong className="font-display text-4xl leading-none font-black tracking-[-0.04em] sm:text-5xl">
              {savedCount}
            </strong>
            <span className="mt-1.5 text-[10px] font-extrabold tracking-[0.11em] text-[#87a3b0] uppercase">
              SAVED BOOKMARKS
            </span>
          </div>
        </div>
      </div>

      {/* Marquee strip mirroring port-for-ig marquee */}
      <div className="mt-4 overflow-hidden rounded-full border border-[#07121c]/20 bg-[#07121c] py-2.5 text-white dark:border-white/15">
        <div className="marquee-track font-display text-sm font-extrabold tracking-[0.06em] uppercase">
          {[0, 1].map((dup) => (
            <div key={dup} className="flex items-center">
              <span className="px-5">
                CODEPIPELINE <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                CLOUDFORMATION <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                IAM &amp; ORGANIZATIONS <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                ECS &amp; EKS <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                CLOUDWATCH &amp; X-RAY <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                SYSTEMS MANAGER <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
              <span className="px-5">
                MULTI-REGION DR <i className="ml-4 text-[#f4511e] not-italic">&bull;</i>
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
