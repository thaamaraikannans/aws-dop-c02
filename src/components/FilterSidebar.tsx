import type { SourceFilter } from "../types/question";

interface FilterSidebarProps {
  total: number;
  bankACount: number;
  bankBCount: number;
  source: SourceFilter;
  onSourceChange: (s: SourceFilter) => void;
  domains: [string, number][];
  selectedDomain: string;
  onDomainChange: (d: string) => void;
  practiceSets: number[];
  selectedSet: number | null;
  onSetChange: (s: number | null) => void;
}

export function FilterSidebar({
  total,
  bankACount,
  bankBCount,
  source,
  onSourceChange,
  domains,
  selectedDomain,
  onDomainChange,
  practiceSets,
  selectedSet,
  onSetChange,
}: FilterSidebarProps) {
  const banks: { id: SourceFilter; label: string; count: number }[] = [
    { id: "all", label: "All Questions", count: total },
    { id: "bank_a", label: "Core Question Bank", count: bankACount },
    { id: "bank_b", label: "Practice Sets 1–23", count: bankBCount },
  ];

  return (
    <aside className="space-y-6 rounded-3xl border border-[#07121c]/20 bg-[#f6fbfd]/95 p-5 shadow-sm backdrop-blur-md dark:border-white/15 dark:bg-[#0c1c2a]/90 lg:sticky lg:top-24 lg:max-h-[calc(100vh-7.5rem)] lg:overflow-y-auto">
      <div>
        <div className="mb-2.5 border-t border-[#07121c]/20 pt-2 text-[10px] font-black tracking-[0.13em] text-[#07121c]/70 uppercase dark:border-white/20 dark:text-[#87a3b0]">
          Question Banks
        </div>
        <div className="space-y-1.5">
          {banks.map((b) => (
            <button
              key={b.id}
              onClick={() => onSourceChange(b.id)}
              className={`flex w-full items-center justify-between rounded-full px-3.5 py-2 text-left text-xs font-bold transition ${
                source === b.id
                  ? "bg-[#07121c] text-white dark:bg-[#f4511e] dark:text-white"
                  : "border border-[#07121c]/15 bg-white text-[#07121c] hover:border-[#f4511e] dark:border-white/10 dark:bg-white/5 dark:text-[#ecf9ff]"
              }`}
            >
              <span>{b.label}</span>
              <span
                className={`rounded-full px-2 py-0.5 text-[10px] font-black ${
                  source === b.id
                    ? "bg-white/20 text-white"
                    : "bg-[#ddf3ff] text-[#07121c] dark:bg-white/10 dark:text-[#ecf9ff]"
                }`}
              >
                {b.count}
              </span>
            </button>
          ))}
        </div>
      </div>

      <div>
        <div className="mb-2.5 border-t border-[#07121c]/20 pt-2 text-[10px] font-black tracking-[0.13em] text-[#07121c]/70 uppercase dark:border-white/20 dark:text-[#87a3b0]">
          AWS Exam Domains
        </div>
        <div className="space-y-1">
          <button
            onClick={() => onDomainChange("all")}
            className={`flex w-full items-center justify-between rounded-xl px-3 py-1.5 text-left text-xs font-bold transition ${
              selectedDomain === "all"
                ? "bg-[#07121c] text-white dark:bg-[#f4511e]"
                : "text-[#07121c]/80 hover:bg-[#ddf3ff] dark:text-[#ecf9ff]/80 dark:hover:bg-white/10"
            }`}
          >
            <span>All Domains</span>
            <span className="text-[11px] opacity-75">{total}</span>
          </button>
          {domains.map(([dom, count]) => (
            <button
              key={dom}
              onClick={() => onDomainChange(dom)}
              className={`flex w-full items-center justify-between gap-2 rounded-xl px-3 py-1.5 text-left text-xs font-bold transition ${
                selectedDomain === dom
                  ? "bg-[#07121c] text-white dark:bg-[#f4511e]"
                  : "text-[#07121c]/80 hover:bg-[#ddf3ff] dark:text-[#ecf9ff]/80 dark:hover:bg-white/10"
              }`}
            >
              <span className="truncate">{dom}</span>
              <span className="shrink-0 text-[11px] opacity-75">{count}</span>
            </button>
          ))}
        </div>
      </div>

      <div>
        <div className="mb-2.5 flex items-center justify-between border-t border-[#07121c]/20 pt-2 dark:border-white/20">
          <span className="text-[10px] font-black tracking-[0.13em] text-[#07121c]/70 uppercase dark:text-[#87a3b0]">
            Practice Sets (1–23)
          </span>
          {selectedSet !== null && (
            <button
              onClick={() => onSetChange(null)}
              className="text-[10px] font-black tracking-[0.08em] text-[#f4511e] uppercase hover:underline"
            >
              Reset
            </button>
          )}
        </div>
        <div className="grid grid-cols-4 gap-1.5">
          {practiceSets.map((s) => (
            <button
              key={s}
              onClick={() => onSetChange(selectedSet === s ? null : s)}
              className={`rounded-full border py-1 text-center text-[11px] font-extrabold transition ${
                selectedSet === s
                  ? "border-[#f4511e] bg-[#f4511e] text-white"
                  : "border-[#07121c]/15 bg-white text-[#07121c] hover:border-[#f4511e] dark:border-white/15 dark:bg-white/5 dark:text-[#ecf9ff]"
              }`}
            >
              S{s}
            </button>
          ))}
        </div>
      </div>
    </aside>
  );
}
