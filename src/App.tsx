import { useEffect, useMemo, useRef, useState } from "react";
import { ArrowUp, ArrowUpRight, Check, ChevronsUpDown, Copy, Layers, Maximize2, Search, X } from "lucide-react";
import { AnalyticsView } from "./components/AnalyticsView";
import { DashboardHero } from "./components/DashboardHero";
import { FilterSidebar } from "./components/FilterSidebar";
import { MockExamSimulator } from "./components/MockExamSimulator";
import { Navbar } from "./components/Navbar";
import { QuestionCard } from "./components/QuestionCard";
import { usePersistentState } from "./hooks/usePersistentState";
import type { AppMode, Question, SourceFilter, StatusFilter, TypeFilter } from "./types/question";
import { isAnswerCorrect } from "./utils/questionUtils";

export function App() {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [dark, setDark] = usePersistentState<boolean>("dop_c02_dark_v3", false);
  const [bookmarks, setBookmarks] = usePersistentState<string[]>("dop_c02_bookmarks_v3", []);
  const [userAnswers, setUserAnswers] = usePersistentState<Record<string, string[]>>(
    "dop_c02_answers_v3",
    {}
  );

  const [mode, setMode] = useState<AppMode>("study");
  const [autoExamCount, setAutoExamCount] = useState<number | null>(null);
  const [source, setSource] = useState<SourceFilter>("all");
  const [selectedDomain, setSelectedDomain] = useState<string>("all");
  const [selectedSet, setSelectedSet] = useState<number | null>(null);
  const [typeFilter, setTypeFilter] = useState<TypeFilter>("all");
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [search, setSearch] = useState("");
  const [pageSize, setPageSize] = useState<number | "all">(20);
  const [page, setPage] = useState(1);
  const [forceExpanded, setForceExpanded] = useState(false);
  const [focusView, setFocusView] = useState(false);
  const [focusIdx, setFocusIdx] = useState(0);
  const [showBackTop, setShowBackTop] = useState(false);
  const [copiedCli, setCopiedCli] = useState(false);

  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  useEffect(() => {
    const url = `${import.meta.env.BASE_URL}data/dop_c02_master_questions.json`;
    fetch(url)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json() as Promise<Question[]>;
      })
      .then((data) => {
        setQuestions(data);
        setLoading(false);
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Failed to load questions");
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    const onScroll = () => setShowBackTop(window.scrollY > 500);
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "/" && document.activeElement?.tagName !== "INPUT") {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener("scroll", onScroll);
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, []);

  const bookmarkSet = useMemo(() => new Set(bookmarks), [bookmarks]);

  const { bankACount, bankBCount, domains, practiceSets, answeredCount, correctCount } =
    useMemo(() => {
      let a = 0;
      let b = 0;
      let ans = 0;
      let corr = 0;
      const domMap = new Map<string, number>();
      const setSet = new Set<number>();

      for (const q of questions) {
        if (q.source === "bank_a") a++;
        else b++;
        domMap.set(q.domain, (domMap.get(q.domain) ?? 0) + 1);
        if (q.source === "bank_b" && q.set_number) setSet.add(q.set_number);
        const ua = userAnswers[q.id];
        if (ua && ua.length > 0) {
          ans++;
          if (isAnswerCorrect(q, ua)) corr++;
        }
      }
      return {
        bankACount: a,
        bankBCount: b,
        domains: Array.from(domMap.entries()).sort((x, y) => y[1] - x[1]),
        practiceSets: Array.from(setSet).sort((x, y) => x - y),
        answeredCount: ans,
        correctCount: corr,
      };
    }, [questions, userAnswers]);

  const filtered = useMemo(() => {
    const term = search.toLowerCase().trim();
    return questions.filter((q) => {
      if (source !== "all" && q.source !== source) return false;
      if (selectedDomain !== "all" && q.domain !== selectedDomain) return false;
      if (selectedSet !== null && (q.source !== "bank_b" || q.set_number !== selectedSet)) {
        return false;
      }
      if (typeFilter !== "all" && q.type !== typeFilter) return false;

      const ua = userAnswers[q.id];
      if (statusFilter === "bookmarked" && !bookmarkSet.has(q.id)) return false;
      if (statusFilter === "unanswered" && ua && ua.length > 0) return false;
      if (statusFilter === "correct" && !(ua && ua.length > 0 && isAnswerCorrect(q, ua))) {
        return false;
      }
      if (statusFilter === "incorrect" && !(ua && ua.length > 0 && !isAnswerCorrect(q, ua))) {
        return false;
      }

      if (term) {
        const hay = `${q.id} ${q.source_label} ${q.domain} q${q.question_number} ${q.question} ${q.options_list
          .map((o) => `${o.key} ${o.text}`)
          .join(" ")} ${q.explanation}`.toLowerCase();
        if (!hay.includes(term)) return false;
      }
      return true;
    });
  }, [
    questions,
    source,
    selectedDomain,
    selectedSet,
    typeFilter,
    statusFilter,
    search,
    userAnswers,
    bookmarkSet,
  ]);

  const size = pageSize === "all" ? Math.max(1, filtered.length) : pageSize;
  const totalPages = Math.max(1, Math.ceil(filtered.length / size));
  const safePage = Math.min(page, totalPages);
  const startIdx = (safePage - 1) * size;
  const pageItems = filtered.slice(startIdx, startIdx + size);
  const safeFocusIdx = Math.min(focusIdx, Math.max(0, filtered.length - 1));

  const toggleBookmark = (id: string) => {
    setBookmarks((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const submitAnswer = (id: string, picked: string[]) => {
    setUserAnswers((prev) => ({ ...prev, [id]: picked }));
  };

  const resetSingleAnswer = (id: string) => {
    setUserAnswers((prev) => {
      const next = { ...prev };
      delete next[id];
      return next;
    });
  };

  const exportWeakList = () => {
    const weak = questions.filter((q) => {
      const ua = userAnswers[q.id];
      const wrong = Boolean(ua && ua.length > 0 && !isAnswerCorrect(q, ua));
      return bookmarkSet.has(q.id) || wrong;
    });
    const blob = new Blob([JSON.stringify(weak, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "dop_c02_review_list.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  const cliCommand =
    "powershell -ExecutionPolicy Bypass -File .\\scripts\\practice_quiz.ps1 -Dataset master -Mode random -Count 15";

  const copyCli = () => {
    navigator.clipboard?.writeText(cliCommand);
    setCopiedCli(true);
    setTimeout(() => setCopiedCli(false), 1800);
  };

  if (loading) {
    return (
      <div className="grid min-h-screen place-items-center text-sm font-bold text-[#07121c] dark:text-[#ecf9ff]">
        <div className="atmosphere"><i /><i /><i /></div>
        Loading 839 AWS DOP-C02 questions...
      </div>
    );
  }

  if (error) {
    return (
      <div className="grid min-h-screen place-items-center p-6 text-center font-bold text-[#f4511e]">
        <div className="atmosphere"><i /><i /><i /></div>
        Failed to load question bank ({error}).
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      {/* Drifting Sky Atmosphere */}
      <div className="atmosphere" aria-hidden="true">
        <i />
        <i />
        <i />
      </div>

      <Navbar
        mode={mode}
        onModeChange={(m) => {
          setAutoExamCount(null);
          setMode(m);
          window.scrollTo({ top: 0, behavior: "smooth" });
        }}
        totalQuestions={questions.length}
        dark={dark}
        onToggleTheme={() => setDark((d) => !d)}
        onExportWeakList={exportWeakList}
        onResetProgress={() => setUserAnswers({})}
      />

      {(mode === "study" || mode === "quiz") && (
        <DashboardHero
          mode={mode}
          total={questions.length}
          bankACount={bankACount}
          bankBCount={bankBCount}
          answeredCount={answeredCount}
          correctCount={correctCount}
          savedCount={bookmarks.length}
          onQuickExam={() => {
            setAutoExamCount(25);
            setMode("exam");
            window.scrollTo({ top: 0, behavior: "smooth" });
          }}
        />
      )}

      {mode === "exam" && (
        <MockExamSimulator
          questions={questions}
          autoStartCount={autoExamCount}
          onExit={() => {
            setAutoExamCount(null);
            setMode("study");
          }}
        />
      )}

      {mode === "analytics" && (
        <AnalyticsView
          questions={questions}
          userAnswers={userAnswers}
          onPracticeDomain={(dom) => {
            setSelectedDomain(dom);
            setPage(1);
            setMode("quiz");
          }}
        />
      )}

      {(mode === "study" || mode === "quiz") && (
        <div className="mx-auto mt-4 grid max-w-[1140px] grid-cols-1 gap-5 px-4 pb-10 sm:px-6 lg:grid-cols-[260px_minmax(0,1fr)]">
          <FilterSidebar
            total={questions.length}
            bankACount={bankACount}
            bankBCount={bankBCount}
            source={source}
            onSourceChange={(s) => {
              setSource(s);
              if (s === "bank_a") setSelectedSet(null);
              setPage(1);
            }}
            domains={domains}
            selectedDomain={selectedDomain}
            onDomainChange={(d) => {
              setSelectedDomain(d);
              setPage(1);
            }}
            practiceSets={practiceSets}
            selectedSet={selectedSet}
            onSetChange={(s) => {
              setSelectedSet(s);
              if (s !== null) setSource("bank_b");
              setPage(1);
            }}
          />

          <main>
            <div className="mb-4 flex flex-wrap items-center gap-2.5 rounded-3xl border border-[#07121c]/20 bg-[#f6fbfd]/95 p-3 shadow-sm backdrop-blur-md dark:border-white/15 dark:bg-[#0c1c2a]/90">
              <div className="relative min-w-[210px] flex-1">
                <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#07121c]/45 dark:text-[#87a3b0]" />
                <input
                  ref={searchRef}
                  type="text"
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value);
                    setPage(1);
                  }}
                  placeholder="Press / to search AWS services, keywords, or ID..."
                  className="w-full rounded-full border border-[#07121c]/15 bg-white py-2 pr-8 pl-10 text-sm text-[#07121c] outline-none focus:border-[#f4511e] dark:border-white/15 dark:bg-[#07121c] dark:text-white"
                />
                {search && (
                  <button
                    onClick={() => {
                      setSearch("");
                      setPage(1);
                    }}
                    className="absolute top-1/2 right-3 -translate-y-1/2 text-[#07121c]/50 hover:text-[#f4511e] dark:text-white/60"
                  >
                    <X className="h-4 w-4" />
                  </button>
                )}
              </div>

              <select
                value={typeFilter}
                onChange={(e) => {
                  setTypeFilter(e.target.value as TypeFilter);
                  setPage(1);
                }}
                className="rounded-full border border-[#07121c]/15 bg-white px-3.5 py-2 text-xs font-bold text-[#07121c] dark:border-white/15 dark:bg-[#07121c] dark:text-white"
              >
                <option value="all">All Types</option>
                <option value="single_choice">Single Choice</option>
                <option value="multiple_choice">Multiple Choice</option>
              </select>

              <select
                value={statusFilter}
                onChange={(e) => {
                  setStatusFilter(e.target.value as StatusFilter);
                  setPage(1);
                }}
                className="rounded-full border border-[#07121c]/15 bg-white px-3.5 py-2 text-xs font-bold text-[#07121c] dark:border-white/15 dark:bg-[#07121c] dark:text-white"
              >
                <option value="all">All Status</option>
                <option value="bookmarked">Bookmarked</option>
                <option value="unanswered">Unanswered</option>
                <option value="incorrect">Incorrect</option>
                <option value="correct">Correct</option>
              </select>

              <select
                value={pageSize}
                onChange={(e) => {
                  const v = e.target.value;
                  setPageSize(v === "all" ? "all" : Number(v));
                  setPage(1);
                }}
                className="rounded-full border border-[#07121c]/15 bg-white px-3.5 py-2 text-xs font-bold text-[#07121c] dark:border-white/15 dark:bg-[#07121c] dark:text-white"
              >
                <option value={20}>20 / page</option>
                <option value={50}>50 / page</option>
                <option value={100}>100 / page</option>
                <option value="all">Show All</option>
              </select>

              <button
                onClick={() => setForceExpanded((v) => !v)}
                className="inline-flex items-center gap-1 rounded-full bg-[#07121c] px-4 py-2 text-[11px] font-extrabold tracking-[0.06em] text-white uppercase transition hover:bg-[#f4511e] dark:bg-[#f4511e]"
              >
                <ChevronsUpDown className="h-3.5 w-3.5" />
                {forceExpanded ? "Collapse" : "Expand All"}
              </button>

              <button
                onClick={() => {
                  setFocusView((v) => !v);
                  setFocusIdx(0);
                }}
                title="Switch between List View and 1-Question Focus View"
                className={`inline-flex items-center gap-1 rounded-full border px-3.5 py-2 text-[11px] font-extrabold tracking-[0.06em] uppercase transition ${
                  focusView
                    ? "border-[#f4511e] bg-[#f4511e] text-white"
                    : "border-[#07121c]/20 bg-white text-[#07121c] hover:border-[#f4511e] dark:border-white/15 dark:bg-[#07121c] dark:text-white"
                }`}
              >
                {focusView ? <Layers className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
                {focusView ? "List View" : "Focus View"}
              </button>
            </div>

            <div className="mb-3 flex flex-wrap items-center justify-between gap-2 px-1 text-xs font-bold text-[#07121c]/75 dark:text-[#abc2ce]">
              <span>
                {filtered.length === 0
                  ? "Showing 0 matching questions"
                  : focusView
                  ? `Focus Question ${safeFocusIdx + 1} of ${filtered.length}`
                  : `Showing ${startIdx + 1}–${startIdx + pageItems.length} of ${filtered.length} questions`}
              </span>
              {!focusView && totalPages > 1 && (
                <div className="flex items-center gap-2">
                  <button
                    disabled={safePage <= 1}
                    onClick={() => {
                      setPage((p) => p - 1);
                      window.scrollTo({ top: 0, behavior: "smooth" });
                    }}
                    className="rounded-full border border-[#07121c]/20 bg-white px-3.5 py-1 text-xs font-extrabold text-[#07121c] disabled:opacity-40 dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
                  >
                    Prev
                  </button>
                  <span>
                    Page {safePage} of {totalPages}
                  </span>
                  <button
                    disabled={safePage >= totalPages}
                    onClick={() => {
                      setPage((p) => p + 1);
                      window.scrollTo({ top: 0, behavior: "smooth" });
                    }}
                    className="rounded-full border border-[#07121c]/20 bg-white px-3.5 py-1 text-xs font-extrabold text-[#07121c] disabled:opacity-40 dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
                  >
                    Next
                  </button>
                </div>
              )}
              {focusView && filtered.length > 0 && (
                <div className="flex items-center gap-2">
                  <button
                    disabled={safeFocusIdx <= 0}
                    onClick={() => setFocusIdx((i) => Math.max(0, i - 1))}
                    className="rounded-full border border-[#07121c]/20 bg-white px-3.5 py-1 text-xs font-extrabold text-[#07121c] disabled:opacity-40 dark:border-white/15 dark:bg-[#0c1c2a] dark:text-white"
                  >
                    &larr; Prev
                  </button>
                  <button
                    disabled={safeFocusIdx >= filtered.length - 1}
                    onClick={() => setFocusIdx((i) => Math.min(filtered.length - 1, i + 1))}
                    className="rounded-full bg-[#07121c] px-3.5 py-1 text-xs font-extrabold text-white disabled:opacity-40 dark:bg-[#f4511e]"
                  >
                    Next &rarr;
                  </button>
                </div>
              )}
            </div>

            {pageItems.length === 0 ? (
              <div className="rounded-3xl border border-dashed border-[#07121c]/30 bg-[#f6fbfd]/90 p-12 text-center text-sm font-semibold text-[#07121c]/70 dark:border-white/20 dark:bg-[#0c1c2a]/90 dark:text-[#abc2ce]">
                No questions match your current filters. Try clearing your search or switching domains.
              </div>
            ) : focusView ? (
              <div>
                <QuestionCard
                  key={filtered[safeFocusIdx].id}
                  question={filtered[safeFocusIdx]}
                  searchTerm={search}
                  interactive={mode === "quiz"}
                  isBookmarked={bookmarkSet.has(filtered[safeFocusIdx].id)}
                  submittedAnswer={userAnswers[filtered[safeFocusIdx].id]}
                  forceExpanded={forceExpanded}
                  onToggleBookmark={toggleBookmark}
                  onSubmitAnswer={submitAnswer}
                  onResetAnswer={resetSingleAnswer}
                />
              </div>
            ) : (
              <>
                <div className="space-y-4">
                  {pageItems.map((q) => (
                    <QuestionCard
                      key={q.id}
                      question={q}
                      searchTerm={search}
                      interactive={mode === "quiz"}
                      isBookmarked={bookmarkSet.has(q.id)}
                      submittedAnswer={userAnswers[q.id]}
                      forceExpanded={forceExpanded}
                      onToggleBookmark={toggleBookmark}
                      onSubmitAnswer={submitAnswer}
                      onResetAnswer={resetSingleAnswer}
                    />
                  ))}
                </div>

                {totalPages > 1 && (
                  <div className="mt-5 flex items-center justify-between rounded-2xl border border-[#07121c]/15 bg-[#f6fbfd]/90 px-4 py-3 text-xs font-bold text-[#07121c]/80 dark:border-white/15 dark:bg-[#0c1c2a]/90 dark:text-[#abc2ce]">
                    <span>
                      Showing {startIdx + 1}–{startIdx + pageItems.length} of {filtered.length}
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        disabled={safePage <= 1}
                        onClick={() => {
                          setPage((p) => p - 1);
                          window.scrollTo({ top: 0, behavior: "smooth" });
                        }}
                        className="rounded-full border border-[#07121c]/20 bg-white px-3.5 py-1.5 text-xs font-extrabold text-[#07121c] disabled:opacity-40 dark:border-white/15 dark:bg-[#07121c] dark:text-white"
                      >
                        &larr; Prev
                      </button>
                      <span>
                        Page {safePage} of {totalPages}
                      </span>
                      <button
                        disabled={safePage >= totalPages}
                        onClick={() => {
                          setPage((p) => p + 1);
                          window.scrollTo({ top: 0, behavior: "smooth" });
                        }}
                        className="rounded-full bg-[#07121c] px-3.5 py-1.5 text-xs font-extrabold text-white disabled:opacity-40 dark:bg-[#f4511e]"
                      >
                        Next &rarr;
                      </button>
                    </div>
                  </div>
                )}
              </>
            )}
          </main>
        </div>
      )}

      {/* Terminal CLI Section (mirroring .terminal-section) */}
      <section className="mx-auto mt-10 max-w-[1140px] px-4 sm:px-6">
        <div className="hard-shadow overflow-hidden rounded-3xl bg-[#07121c] text-[#e6f7ff]">
          <div className="flex items-center justify-between bg-[#d9eff9] px-4 py-2.5 text-[11px] font-extrabold text-[#07121c]">
            <div className="flex items-center">
              <span className="mr-1.5 inline-block h-2.5 w-2.5 rounded-full bg-[#f4511e]" />
              <span className="mr-1.5 inline-block h-2.5 w-2.5 rounded-full bg-[#ffb52b]" />
              <span className="mr-3 inline-block h-2.5 w-2.5 rounded-full bg-[#36ae74]" />
              <span>thaamarai@aws-dop-c02 ~ powershell-cli-quiz</span>
            </div>
            <button
              onClick={copyCli}
              className="inline-flex items-center gap-1 rounded-full bg-[#07121c] px-2.5 py-0.5 text-[10px] font-bold text-white hover:bg-[#f4511e]"
            >
              {copiedCli ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
              {copiedCli ? "COPIED" : "COPY"}
            </button>
          </div>
          <div className="p-6 font-mono text-xs leading-relaxed sm:p-8 sm:text-sm">
            <p className="mb-2">
              <b className="text-[#70d8ff]">PS&gt;</b> {cliCommand}
            </p>
            <p className="text-[#bdd0d9]">
              <i className="text-[#f4511e] not-italic">&rarr;</i> Loaded 839 DOP-C02 questions •
              Single &amp; Multi-choice (A–G) • Anki TSV ready in{" "}
              <span className="text-white">data/dop_c02_anki_deck.tsv</span>
            </p>
          </div>
        </div>
      </section>

      {/* Orange Community Signature Band + Footer (mirroring .contact + footer) */}
      <section className="mt-14 bg-[#f4511e] px-6 py-16 text-[#07121c]">
        <div className="mx-auto max-w-[1140px]">
          <div className="mb-3 inline-block border-t border-[#07121c]/40 pt-2 text-[10px] font-black tracking-[0.14em] uppercase">
            COMMUNITY OPEN SOURCE
          </div>
          <h2 className="font-display text-5xl leading-[0.88] font-black tracking-[-0.03em] uppercase sm:text-7xl">
            BUILD &amp; LEARN <em className="text-white not-italic">TOGETHER.</em>
          </h2>
          <p className="mt-4 max-w-xl text-sm font-semibold sm:text-base">
            Found a typo, want to add AWS doc references, or build on top of the 839-question JSON bank? Open a PR or star the repository.
          </p>
          <div className="mt-6">
            <a
              href="https://github.com/thaamaraikannans/aws-dop-c02"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 rounded-full bg-[#07121c] px-6 py-3 text-xs font-black tracking-[0.09em] text-white uppercase transition hover:bg-white hover:text-[#07121c]"
            >
              VIEW ON GITHUB <ArrowUpRight className="h-4 w-4" />
            </a>
          </div>
          <div className="mt-12 border-t border-[#07121c]/35 pt-4 font-display text-3xl font-black tracking-[-0.03em] uppercase sm:text-5xl">
            THAAMARAIKANNAN{" "}
            <span className="ml-2 font-sans text-[11px] font-extrabold tracking-[0.1em]">
              @THAAMARAIKANNANS &bull; AWS DOP-C02
            </span>
          </div>
        </div>
      </section>

      <footer className="flex flex-wrap items-center justify-between gap-3 bg-[#07121c] px-6 py-4 text-[11px] font-bold tracking-[0.07em] text-[#ecf9ff] uppercase">
        <strong>AWS DOP-C02 PRACTICE HUB</strong>
        <span>839 SCENARIOS &bull; REACT + TYPESCRIPT + TAILWIND</span>
        <a
          href="https://github.com/thaamaraikannans/aws-dop-c02"
          target="_blank"
          rel="noopener noreferrer"
          className="text-[#f4511e] hover:underline"
        >
          MIT LICENSE
        </a>
      </footer>

      {showBackTop && (
        <button
          onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
          className="fixed right-5 bottom-5 z-40 inline-flex items-center gap-1 rounded-full bg-[#07121c] px-4 py-2.5 text-[11px] font-black tracking-[0.08em] text-white uppercase shadow-xl transition hover:bg-[#f4511e] dark:bg-[#f4511e]"
        >
          <ArrowUp className="h-3.5 w-3.5" /> Top
        </button>
      )}
    </div>
  );
}

export default App;
