import { Download, Moon, RotateCcw, Sun } from "lucide-react";
import type { AppMode } from "../types/question";

interface NavbarProps {
  mode: AppMode;
  onModeChange: (mode: AppMode) => void;
  totalQuestions: number;
  dark: boolean;
  onToggleTheme: () => void;
  onExportWeakList: () => void;
  onResetProgress: () => void;
}

const MODES: { id: AppMode; label: string }[] = [
  { id: "study", label: "STUDY" },
  { id: "quiz", label: "QUIZ" },
  { id: "exam", label: "MOCK EXAM" },
  { id: "analytics", label: "ANALYTICS" },
];

export function Navbar({
  mode,
  onModeChange,
  totalQuestions,
  dark,
  onToggleTheme,
  onExportWeakList,
  onResetProgress,
}: NavbarProps) {
  return (
    <header className="relative z-30 mx-auto w-[min(94%,1140px)] px-1 pt-4">
      <nav
        aria-label="Main navigation"
        className="flex h-16 items-center justify-between gap-3 rounded-full border border-white/85 bg-[#f6fdff]/80 px-3 py-1.5 shadow-[0_12px_35px_rgba(7,18,28,0.12)] backdrop-blur-xl dark:border-slate-700/80 dark:bg-[#0c1c2a]/85 dark:shadow-[0_12px_35px_rgba(0,0,0,0.45)]"
      >
        <button
          onClick={() => onModeChange("study")}
          className="inline-flex items-center gap-2.5 pl-1 text-left"
        >
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full border-2 border-[#f4511e] bg-[#07121c] font-display text-sm font-black tracking-tight text-white shadow-[0_0_0_3px_rgba(244,81,30,0.16)]">
            TK
          </span>
          <span className="text-base font-black tracking-[-0.06em] text-[#07121c] dark:text-[#ecf9ff] sm:text-lg">
            thaamarai <span className="text-[#f4511e]">.</span> dop_c02
          </span>
        </button>

        <div className="hidden items-center gap-1 md:flex">
          {MODES.map((m) => {
            const active = mode === m.id;
            return (
              <button
                key={m.id}
                onClick={() => onModeChange(m.id)}
                className={`rounded-full px-4 py-2 text-[11px] font-extrabold tracking-[0.09em] transition ${
                  active
                    ? "bg-[#07121c] text-white dark:bg-[#f4511e] dark:text-white"
                    : "text-[#07121c]/80 hover:bg-[#07121c]/8 dark:text-[#ecf9ff]/80 dark:hover:bg-white/10"
                }`}
              >
                {m.label}
              </button>
            );
          })}
        </div>

        <div className="flex items-center gap-1.5">
          <span className="hidden rounded-full border border-[#07121c]/20 bg-white/70 px-2.5 py-1 text-[10px] font-black tracking-[0.08em] text-[#07121c] dark:border-white/15 dark:bg-white/10 dark:text-[#ecf9ff] lg:inline-flex">
            {totalQuestions} QS
          </span>
          <button
            onClick={onExportWeakList}
            title="Export bookmarked & missed questions"
            className="grid h-9 w-9 place-items-center rounded-full border border-[#07121c]/15 bg-white/75 text-[#07121c] transition hover:border-[#f4511e] hover:text-[#f4511e] dark:border-white/15 dark:bg-white/10 dark:text-[#ecf9ff]"
          >
            <Download className="h-3.5 w-3.5" />
          </button>
          <button
            onClick={onResetProgress}
            title="Reset saved quiz answers"
            className="grid h-9 w-9 place-items-center rounded-full border border-[#07121c]/15 bg-white/75 text-[#07121c] transition hover:border-[#f4511e] hover:text-[#f4511e] dark:border-white/15 dark:bg-white/10 dark:text-[#ecf9ff]"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
          <button
            onClick={onToggleTheme}
            title="Toggle Sky / Dark Ink theme"
            className="inline-flex h-9 items-center gap-1.5 rounded-full bg-[#07121c] px-3.5 text-[10px] font-extrabold tracking-[0.08em] text-white transition hover:bg-[#f4511e] dark:bg-white dark:text-[#07121c] dark:hover:bg-[#f4511e] dark:hover:text-white"
          >
            {dark ? <Sun className="h-3.5 w-3.5" /> : <Moon className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">{dark ? "SKY" : "INK"}</span>
          </button>
        </div>
      </nav>

      {/* Mobile mode pills */}
      <div className="mt-2 flex justify-center gap-1 rounded-full border border-white/75 bg-[#f6fdff]/85 p-1 backdrop-blur-md dark:border-slate-700/80 dark:bg-[#0c1c2a]/90 md:hidden">
        {MODES.map((m) => (
          <button
            key={m.id}
            onClick={() => onModeChange(m.id)}
            className={`flex-1 rounded-full py-1.5 text-[10px] font-extrabold tracking-[0.06em] ${
              mode === m.id
                ? "bg-[#07121c] text-white dark:bg-[#f4511e]"
                : "text-[#07121c]/75 dark:text-[#ecf9ff]/75"
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>
    </header>
  );
}
