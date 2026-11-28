"""Build the unified DOP-C02 master bank, Anki TSV deck, and interactive HTML study guide.

Maintained by Thaamaraikannan (@thaamaraikannans) - AWS DOP-C02 Community Question Bank.
Usage:
    python scripts/build_study_guide.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BANK_A_PATH = DATA_DIR / "dop_c02_bank_a.json"
BANK_B_PATH = DATA_DIR / "dop_c02_bank_b.json"
MASTER_JSON_PATH = DATA_DIR / "dop_c02_master_questions.json"
ANKI_TSV_PATH = DATA_DIR / "dop_c02_anki_deck.tsv"
OUT_HTML = ROOT / "DOP-C02_Study_Guide.html"
INDEX_HTML = ROOT / "index.html"


def normalize_bank_a(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    normalized = []
    for q in items:
        discussions = q.get("discussions") or []
        top_comments = [
            {
                "author": d.get("author", "Community"),
                "selected_answer": d.get("selected_answer", ""),
                "upvotes": d.get("upvotes", 0),
                "comment": d.get("comment", ""),
            }
            for d in sorted(discussions, key=lambda x: x.get("upvotes", 0), reverse=True)[:4]
            if d.get("comment")
        ]
        qnum = q.get("question_number", 0)
        normalized.append(
            {
                "uid": f"bank-a-{qnum}",
                "id": q.get("id", f"DOP-C02-Q{qnum:03d}"),
                "source": "bank_a",
                "source_label": "Core Bank",
                "set_number": None,
                "topic": q.get("topic", 1),
                "question_number": qnum,
                "exam": q.get("exam", "AWS Certified DevOps Engineer - Professional (DOP-C02)"),
                "type": q.get("type", "single_choice"),
                "required_choices_count": q.get("required_choices_count", 1),
                "question": q.get("question", ""),
                "options": q.get("options", {}),
                "options_list": q.get("options_list", []),
                "correct_answers": q.get("correct_answers", []),
                "community_votes": q.get("community_votes", {}),
                "explanation": q.get("explanation", ""),
                "top_comments": top_comments,
                "source_url": q.get("source_url", ""),
            }
        )
    return normalized


def normalize_bank_b(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    normalized = []
    for q in items:
        set_num = q.get("set_number") or q.get("topic") or 1
        qnum = q.get("question_number", 0)
        normalized.append(
            {
                "uid": f"bank-b-{qnum}",
                "id": f"DOP-C02-PS-Q{qnum:03d}",
                "source": "bank_b",
                "source_label": f"Practice Set {set_num}",
                "set_number": set_num,
                "topic": set_num,
                "question_number": qnum,
                "exam": q.get("exam", "AWS Certified DevOps Engineer - Professional (DOP-C02)"),
                "type": q.get("type", "single_choice"),
                "required_choices_count": q.get("required_choices_count", 1),
                "question": q.get("question", ""),
                "options": q.get("options", {}),
                "options_list": q.get("options_list", []),
                "correct_answers": q.get("correct_answers", []),
                "community_votes": {},
                "explanation": q.get("explanation", ""),
                "top_comments": [],
                "source_url": q.get("source_url", ""),
            }
        )
    return normalized


def write_master_json(questions: List[Dict[str, Any]]) -> None:
    clean_records = [
        {
            "id": q["id"],
            "source": q["source"],
            "source_label": q["source_label"],
            "set_number": q["set_number"],
            "topic": q["topic"],
            "question_number": q["question_number"],
            "exam": q["exam"],
            "type": q["type"],
            "required_choices_count": q["required_choices_count"],
            "question": q["question"],
            "options": q["options"],
            "options_list": q["options_list"],
            "correct_answers": q["correct_answers"],
            "explanation": q["explanation"],
            "source_url": q["source_url"],
        }
        for q in questions
    ]
    MASTER_JSON_PATH.write_text(
        json.dumps(clean_records, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def write_anki_tsv(questions: List[Dict[str, Any]]) -> None:
    rows = ["Front\tBack\tTags"]
    for q in questions:
        qtype = q["type"].replace("_", " ").upper()
        front = f"<b>[{html.escape(q['id'])}] {html.escape(q['source_label'])} &bull; {html.escape(qtype)}</b><br><br>"
        front += f"{html.escape(q['question'])}<br><br>"
        if q["required_choices_count"] > 1:
            front += f"<i>(Choose {q['required_choices_count']} answers)</i><br><br>"
        for opt in q["options_list"]:
            front += f"<b>{html.escape(str(opt['key']))}.</b> {html.escape(str(opt['text']))}<br>"

        ans = ", ".join(q["correct_answers"]) if q["correct_answers"] else "Unverified"
        back = f"<h3 style='color:green;'>Correct Answer: {html.escape(ans)}</h3>"
        if q["explanation"]:
            back += f"<b>Explanation:</b><br><p>{html.escape(q['explanation'])}</p>"
        if q["source_url"]:
            safe_url = html.escape(q["source_url"], quote=True)
            back += f"<hr><small><a href='{safe_url}'>Reference Link</a></small>"

        front_clean = front.replace("\t", " ").replace("\r", " ").replace("\n", " ")
        back_clean = back.replace("\t", " ").replace("\r", " ").replace("\n", " ")
        tag = f"AWS_DOP-C02 {q['source']}"
        if q["set_number"]:
            tag += f" Set_{q['set_number']}"
        rows.append(f"{front_clean}\t{back_clean}\t{tag}")

    ANKI_TSV_PATH.write_text("\n".join(rows) + "\n", encoding="utf-8")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AWS DOP-C02 Practice Question Bank &amp; Study Guide | @thaamaraikannans</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --border: #e2e8f0;
      --border-strong: #cbd5e1;
      --text: #0f172a;
      --text-muted: #475569;
      --text-soft: #64748b;
      --accent: #2563eb;
      --accent-soft: #eff6ff;
      --accent-text: #1d4ed8;
      --purple: #7c3aed;
      --purple-soft: #f5f3ff;
      --amber: #d97706;
      --amber-soft: #fffbeb;
      --green: #059669;
      --green-soft: #ecfdf5;
      --green-border: #a7f3d0;
      --red: #dc2626;
      --red-soft: #fef2f2;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.08), 0 1px 2px rgba(15, 23, 42, 0.04);
      --radius: 12px;
    }

    html.dark {
      --bg: #0b1120;
      --surface: #111827;
      --surface-alt: #1e293b;
      --border: #1f2937;
      --border-strong: #334155;
      --text: #f1f5f9;
      --text-muted: #cbd5e1;
      --text-soft: #94a3b8;
      --accent: #3b82f6;
      --accent-soft: rgba(59, 130, 246, 0.14);
      --accent-text: #93c5fd;
      --purple: #a78bfa;
      --purple-soft: rgba(167, 139, 250, 0.14);
      --amber: #fbbf24;
      --amber-soft: rgba(251, 191, 36, 0.12);
      --green: #34d399;
      --green-soft: rgba(16, 185, 129, 0.14);
      --green-border: rgba(52, 211, 153, 0.35);
      --red: #f87171;
      --red-soft: rgba(239, 68, 68, 0.14);
      --shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.65;
      transition: background 0.2s ease, color 0.2s ease;
    }

    .topbar {
      position: sticky;
      top: 0;
      z-index: 50;
      background: color-mix(in srgb, var(--surface) 92%, transparent);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      padding: 12px 20px;
    }

    .topbar-inner {
      max-width: 1080px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .header-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .brand h1 {
      margin: 0;
      font-size: 1.18rem;
      font-weight: 700;
      letter-spacing: -0.01em;
    }

    .brand p {
      margin: 2px 0 0;
      font-size: 0.84rem;
      color: var(--text-soft);
    }

    .brand a {
      color: var(--accent-text);
      text-decoration: none;
      font-weight: 600;
    }
    .brand a:hover { text-decoration: underline; }

    .header-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }

    .stat-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text-muted);
    }

    .btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 12px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .btn:hover { border-color: var(--accent); color: var(--accent-text); }
    .btn.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }
    .btn.primary:hover { filter: brightness(1.08); color: #fff; }
    .btn.active {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--accent-text);
    }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }

    .controls-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }

    .tabs {
      display: inline-flex;
      background: var(--surface-alt);
      padding: 3px;
      border-radius: 10px;
      border: 1px solid var(--border);
    }

    .tab-btn {
      padding: 6px 12px;
      border: none;
      background: transparent;
      color: var(--text-muted);
      font-size: 0.83rem;
      font-weight: 600;
      border-radius: 7px;
      cursor: pointer;
    }
    .tab-btn.active {
      background: var(--surface);
      color: var(--accent-text);
      box-shadow: var(--shadow);
    }

    .search-wrap {
      flex: 1 1 250px;
      position: relative;
    }
    .search-input {
      width: 100%;
      padding: 8px 34px 8px 12px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      font-size: 0.9rem;
      outline: none;
    }
    .search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
    .clear-search {
      position: absolute;
      right: 8px;
      top: 50%;
      transform: translateY(-50%);
      border: none;
      background: transparent;
      color: var(--text-soft);
      cursor: pointer;
      font-size: 1rem;
      display: none;
    }

    select.filter-select {
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      font-size: 0.84rem;
      font-weight: 500;
      cursor: pointer;
    }

    .container {
      max-width: 1080px;
      margin: 20px auto 60px;
      padding: 0 20px;
    }

    .subbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 14px;
      color: var(--text-soft);
      font-size: 0.86rem;
    }

    .pagination {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--accent);
      border-radius: var(--radius);
      padding: 20px 22px;
      margin-bottom: 16px;
      box-shadow: var(--shadow);
    }
    .card.multi { border-left-color: var(--purple); }
    .card.bank_b { border-left-color: #ea580c; }
    .card.bank_b.multi { border-left-color: var(--purple); }

    .card-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 12px;
    }

    .badges {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      padding: 3px 9px;
      border-radius: 6px;
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.02em;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text-muted);
    }
    .badge.single { background: var(--accent-soft); color: var(--accent-text); border-color: transparent; }
    .badge.multi { background: var(--purple-soft); color: var(--purple); border-color: transparent; }
    .badge.src-b { background: var(--amber-soft); color: var(--amber); border-color: transparent; }
    .badge.src-a { background: var(--surface-alt); color: var(--text-muted); }

    .card-tools {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .bookmark-btn {
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text-soft);
      border-radius: 6px;
      padding: 3px 8px;
      font-size: 0.82rem;
      cursor: pointer;
    }
    .bookmark-btn.saved {
      background: var(--amber-soft);
      color: var(--amber);
      border-color: var(--amber);
    }

    .source-link {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--accent-text);
      text-decoration: none;
    }
    .source-link:hover { text-decoration: underline; }

    .question-text {
      font-size: 1rem;
      font-weight: 500;
      color: var(--text);
      margin-bottom: 16px;
    }

    .options {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .option-item {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 10px 14px;
      border-radius: 9px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      font-size: 0.93rem;
      line-height: 1.55;
      color: var(--text);
      transition: all 0.15s ease;
    }

    .practice-mode .option-item { cursor: pointer; }
    .practice-mode .option-item:hover {
      border-color: var(--accent);
      background: var(--accent-soft);
    }
    .option-item.selected {
      border-color: var(--accent);
      background: var(--accent-soft);
      box-shadow: inset 0 0 0 1px var(--accent);
    }
    .option-item.correct-opt {
      border-color: var(--green);
      background: var(--green-soft);
      color: var(--text);
    }
    .option-item.wrong-opt {
      border-color: var(--red);
      background: var(--red-soft);
      color: var(--text);
    }

    .opt-key {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 24px;
      height: 24px;
      border-radius: 6px;
      font-size: 0.8rem;
      font-weight: 700;
      background: var(--surface);
      border: 1px solid var(--border-strong);
      color: var(--text);
      margin-top: 1px;
    }

    .quiz-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-top: 12px;
      flex-wrap: wrap;
    }
    .quiz-feedback {
      font-size: 0.86rem;
      font-weight: 700;
    }
    .quiz-feedback.ok { color: var(--green); }
    .quiz-feedback.bad { color: var(--red); }

    details.ans-details { margin-top: 14px; }
    details.ans-details summary {
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-weight: 600;
      font-size: 0.88rem;
      color: var(--accent-text);
      user-select: none;
      padding: 4px 0;
    }

    .answer-box {
      margin-top: 10px;
      padding: 14px 16px;
      border-radius: 10px;
      background: var(--green-soft);
      border: 1px solid var(--green-border);
    }
    .correct-badge {
      font-weight: 700;
      color: var(--green);
      font-size: 0.96rem;
      margin-bottom: 6px;
    }
    .votes-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 6px 0 10px;
    }
    .vote-chip {
      font-size: 0.76rem;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text-muted);
    }
    .explanation {
      font-size: 0.91rem;
      color: var(--text);
      line-height: 1.62;
    }
    .comments-box {
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px dashed var(--green-border);
      font-size: 0.84rem;
      color: var(--text-muted);
    }
    .comment-item {
      margin-top: 6px;
      padding: 8px 10px;
      border-radius: 8px;
      background: color-mix(in srgb, var(--surface) 78%, transparent);
    }

    .empty-state {
      text-align: center;
      padding: 48px 20px;
      background: var(--surface);
      border: 1px dashed var(--border-strong);
      border-radius: var(--radius);
      color: var(--text-soft);
    }

    .footer-note {
      margin-top: 32px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
      text-align: center;
      font-size: 0.83rem;
      color: var(--text-soft);
    }
    .footer-note a { color: var(--accent-text); text-decoration: none; font-weight: 600; }
    .footer-note a:hover { text-decoration: underline; }

    .back-top {
      position: fixed;
      right: 20px;
      bottom: 20px;
      z-index: 40;
      display: none;
      box-shadow: var(--shadow);
    }

    mark {
      background: #fde047;
      color: #0f172a;
      padding: 0 2px;
      border-radius: 3px;
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="header-row">
        <div class="brand">
          <h1>AWS DOP-C02 Practice Question Bank &amp; Study Guide</h1>
          <p>
            839 Questions &bull; Core Bank (410) + Practice Sets 1&ndash;23 (429) &bull;
            Community Project by <a href="https://github.com/thaamaraikannans/aws-dop-c02" target="_blank" rel="noopener noreferrer">@thaamaraikannans</a>
          </p>
        </div>
        <div class="header-actions">
          <span class="stat-pill" id="score-pill">Score: 0 / 0</span>
          <span class="stat-pill" id="bookmark-pill">Saved: 0</span>
          <button class="btn active" id="mode-toggle" title="Switch between Study Mode and Interactive Quiz Mode">Mode: Study</button>
          <button class="btn" id="expand-all-btn">Expand All</button>
          <button class="btn" id="reset-progress-btn" title="Clear quiz answers">Reset Quiz</button>
          <button class="btn" id="theme-toggle" title="Toggle Dark/Light Theme">Dark Mode</button>
        </div>
      </div>

      <div class="controls-row">
        <div class="tabs" role="tablist">
          <button class="tab-btn active" data-source="all">All (839)</button>
          <button class="tab-btn" data-source="bank_a">Core Bank (410)</button>
          <button class="tab-btn" data-source="bank_b">Practice Sets 1&ndash;23 (429)</button>
        </div>

        <div class="search-wrap">
          <input type="text" id="search" class="search-input" placeholder="Search keyword, Q#, ID, AWS service, or explanation..." />
          <button id="clear-search" class="clear-search" title="Clear search">&times;</button>
        </div>

        <select id="type-filter" class="filter-select" aria-label="Filter by question type">
          <option value="all">All Types</option>
          <option value="single_choice">Single Choice</option>
          <option value="multiple_choice">Multiple Choice</option>
        </select>

        <select id="set-filter" class="filter-select" aria-label="Filter by Practice Set">
          <option value="all">All Practice Sets</option>
        </select>

        <select id="status-filter" class="filter-select" aria-label="Filter by status">
          <option value="all">All Status</option>
          <option value="bookmarked">Bookmarked</option>
          <option value="unanswered">Unanswered</option>
          <option value="incorrect">Incorrect</option>
          <option value="correct">Correct</option>
        </select>

        <select id="page-size" class="filter-select" aria-label="Questions per page">
          <option value="25" selected>25 / page</option>
          <option value="50">50 / page</option>
          <option value="100">100 / page</option>
          <option value="all">Show All</option>
        </select>
      </div>
    </div>
  </header>

  <main class="container">
    <div class="subbar">
      <div id="results-summary">Showing 0 questions</div>
      <div class="pagination" id="pagination-top"></div>
    </div>

    <div id="questions-list"></div>

    <div class="subbar" style="margin-top: 20px;">
      <div id="results-summary-bottom"></div>
      <div class="pagination" id="pagination-bottom"></div>
    </div>

    <footer class="footer-note">
      AWS Certified DevOps Engineer &ndash; Professional (DOP-C02) Community Study Bank &bull;
      Maintained by <a href="https://github.com/thaamaraikannans/aws-dop-c02" target="_blank" rel="noopener noreferrer">Thaamaraikannan (@thaamaraikannans)</a>
    </footer>
  </main>

  <button class="btn primary back-top" id="back-top-btn">&uarr; Top</button>

  <script id="questions-data" type="application/json">__QUESTIONS_JSON__</script>
  <script>
    (function () {
      const ALL_QUESTIONS = JSON.parse(document.getElementById("questions-data").textContent);

      const STORAGE_BOOKMARKS = "thaamarai_dop_c02_bookmarks_v1";
      const STORAGE_ANSWERS = "thaamarai_dop_c02_answers_v1";
      const STORAGE_THEME = "thaamarai_dop_c02_theme_v1";

      let state = {
        source: "all",
        search: "",
        type: "all",
        setNum: "all",
        status: "all",
        pageSize: 25,
        page: 1,
        practiceMode: false,
        allExpanded: false,
        bookmarks: new Set(JSON.parse(localStorage.getItem(STORAGE_BOOKMARKS) || "[]")),
        userAnswers: JSON.parse(localStorage.getItem(STORAGE_ANSWERS) || "{}"),
        pendingMulti: {}
      };

      const elList = document.getElementById("questions-list");
      const elSearch = document.getElementById("search");
      const elClearSearch = document.getElementById("clear-search");
      const elType = document.getElementById("type-filter");
      const elSet = document.getElementById("set-filter");
      const elStatus = document.getElementById("status-filter");
      const elPageSize = document.getElementById("page-size");
      const elModeBtn = document.getElementById("mode-toggle");
      const elExpandBtn = document.getElementById("expand-all-btn");
      const elResetBtn = document.getElementById("reset-progress-btn");
      const elThemeBtn = document.getElementById("theme-toggle");
      const elScorePill = document.getElementById("score-pill");
      const elBookmarkPill = document.getElementById("bookmark-pill");
      const elSummaryTop = document.getElementById("results-summary");
      const elSummaryBottom = document.getElementById("results-summary-bottom");
      const elPagTop = document.getElementById("pagination-top");
      const elPagBottom = document.getElementById("pagination-bottom");
      const elBackTop = document.getElementById("back-top-btn");

      const sets = Array.from(new Set(ALL_QUESTIONS.filter(q => q.source === "bank_b").map(q => q.set_number))).sort((a, b) => a - b);
      sets.forEach(s => {
        const opt = document.createElement("option");
        opt.value = String(s);
        opt.textContent = `Practice Set ${s}`;
        elSet.appendChild(opt);
      });

      function applyTheme(dark) {
        document.documentElement.classList.toggle("dark", dark);
        elThemeBtn.textContent = dark ? "Light Mode" : "Dark Mode";
        localStorage.setItem(STORAGE_THEME, dark ? "dark" : "light");
      }
      applyTheme(localStorage.getItem(STORAGE_THEME) === "dark");

      function escapeHtml(str) {
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }

      function highlightText(text, term) {
        const safe = escapeHtml(text);
        if (!term || term.length < 2) return safe;
        const escapedTerm = term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        return safe.replace(new RegExp(`(${escapedTerm})`, "gi"), "<mark>$1</mark>");
      }

      function isAnswerCorrect(q, pickedArr) {
        if (!pickedArr || !pickedArr.length || !q.correct_answers.length) return false;
        return [...pickedArr].sort().join(",") === [...q.correct_answers].sort().join(",");
      }

      function updateStats() {
        let answered = 0;
        let correct = 0;
        for (const q of ALL_QUESTIONS) {
          const ua = state.userAnswers[q.uid];
          if (ua && ua.length) {
            answered++;
            if (isAnswerCorrect(q, ua)) correct++;
          }
        }
        const pct = answered ? Math.round((correct / answered) * 100) : 0;
        elScorePill.textContent = `Score: ${correct} / ${answered}${answered ? ` (${pct}%)` : ""}`;
        elBookmarkPill.textContent = `Saved: ${state.bookmarks.size}`;
      }

      function getFiltered() {
        const term = state.search.toLowerCase().trim();
        return ALL_QUESTIONS.filter(q => {
          if (state.source !== "all" && q.source !== state.source) return false;
          if (state.type !== "all" && q.type !== state.type) return false;
          if (state.setNum !== "all") {
            if (q.source !== "bank_b" || String(q.set_number) !== state.setNum) return false;
          }
          const ua = state.userAnswers[q.uid];
          if (state.status === "bookmarked" && !state.bookmarks.has(q.uid)) return false;
          if (state.status === "unanswered" && ua && ua.length) return false;
          if (state.status === "correct" && !(ua && ua.length && isAnswerCorrect(q, ua))) return false;
          if (state.status === "incorrect" && !(ua && ua.length && !isAnswerCorrect(q, ua))) return false;

          if (term) {
            const hay = (
              q.id + " " +
              q.source_label + " " +
              "q" + q.question_number + " " +
              q.question + " " +
              q.options_list.map(o => o.key + " " + o.text).join(" ") + " " +
              q.explanation
            ).toLowerCase();
            if (!hay.includes(term)) return false;
          }
          return true;
        });
      }

      function renderPagination(container, totalPages) {
        container.innerHTML = "";
        if (totalPages <= 1) return;

        const prev = document.createElement("button");
        prev.className = "btn";
        prev.textContent = "Prev";
        prev.disabled = state.page <= 1;
        prev.onclick = () => { state.page--; render(); window.scrollTo({ top: 0, behavior: "smooth" }); };

        const info = document.createElement("span");
        info.style.padding = "0 6px";
        info.textContent = `Page ${state.page} of ${totalPages}`;

        const next = document.createElement("button");
        next.className = "btn";
        next.textContent = "Next";
        next.disabled = state.page >= totalPages;
        next.onclick = () => { state.page++; render(); window.scrollTo({ top: 0, behavior: "smooth" }); };

        container.append(prev, info, next);
      }

      function render() {
        updateStats();
        const filtered = getFiltered();
        const total = filtered.length;
        const size = state.pageSize === "all" ? Math.max(1, total) : Number(state.pageSize);
        const totalPages = Math.max(1, Math.ceil(total / size));
        if (state.page > totalPages) state.page = totalPages;

        const startIdx = (state.page - 1) * size;
        const pageItems = filtered.slice(startIdx, startIdx + size);
        const term = state.search.trim();

        const rangeText = total === 0
          ? "Showing 0 matching questions"
          : `Showing ${startIdx + 1}–${startIdx + pageItems.length} of ${total} questions`;
        elSummaryTop.textContent = rangeText;
        elSummaryBottom.textContent = rangeText;

        renderPagination(elPagTop, totalPages);
        renderPagination(elPagBottom, totalPages);

        if (pageItems.length === 0) {
          elList.innerHTML = `<div class="empty-state"><h3>No questions match your filters</h3><p>Try clearing the search box or switching bank/status filters.</p></div>`;
          return;
        }

        elList.classList.toggle("practice-mode", state.practiceMode);

        elList.innerHTML = pageItems.map(q => {
          const isMulti = q.required_choices_count > 1;
          const cardClasses = ["card", isMulti ? "multi" : "single", q.source].join(" ");
          const typeBadge = isMulti
            ? `<span class="badge multi">CHOOSE ${q.required_choices_count}</span>`
            : `<span class="badge single">SINGLE CHOICE</span>`;
          const srcBadge = q.source === "bank_b"
            ? `<span class="badge src-b">${escapeHtml(q.source_label)}</span>`
            : `<span class="badge src-a">Core Bank</span>`;
          const saved = state.bookmarks.has(q.uid);
          const ua = state.userAnswers[q.uid] || [];
          const hasSubmitted = ua.length > 0;
          const pending = state.pendingMulti[q.uid] || [];

          const optsHtml = q.options_list.map(opt => {
            let optClass = "option-item";
            if (state.practiceMode) {
              if (hasSubmitted) {
                const isCorr = q.correct_answers.includes(opt.key);
                const wasPicked = ua.includes(opt.key);
                if (isCorr) optClass += " correct-opt";
                else if (wasPicked && !isCorr) optClass += " wrong-opt";
              } else if (pending.includes(opt.key)) {
                optClass += " selected";
              }
            }
            return `
              <div class="${optClass}" data-uid="${escapeHtml(q.uid)}" data-key="${escapeHtml(opt.key)}">
                <span class="opt-key">${escapeHtml(opt.key)}</span>
                <div>${highlightText(opt.text, term)}</div>
              </div>
            `;
          }).join("");

          let quizBar = "";
          if (state.practiceMode) {
            const checkBtn = isMulti && !hasSubmitted
              ? `<button class="btn primary check-multi-btn" data-uid="${escapeHtml(q.uid)}" ${pending.length === 0 ? "disabled" : ""}>Check Answer (${pending.length}/${q.required_choices_count})</button>`
              : "";
            const clearBtn = hasSubmitted
              ? `<button class="btn retry-btn" data-uid="${escapeHtml(q.uid)}">Try Again</button>`
              : "";
            let fb = "";
            if (hasSubmitted) {
              if (!q.correct_answers.length) {
                fb = `<span class="quiz-feedback">No answer recorded yet.</span>`;
              } else if (isAnswerCorrect(q, ua)) {
                fb = `<span class="quiz-feedback ok">&#10003; Correct!</span>`;
              } else {
                fb = `<span class="quiz-feedback bad">&#10007; Incorrect (Your pick: ${escapeHtml(ua.join(", "))})</span>`;
              }
            }
            quizBar = `<div class="quiz-actions">${checkBtn}${clearBtn}${fb}</div>`;
          }

          const votesEntries = Object.entries(q.community_votes || {});
          const votesHtml = votesEntries.length
            ? `<div class="votes-row">${votesEntries.map(([k, v]) => `<span class="vote-chip">${escapeHtml(k)}: ${v} votes</span>`).join("")}</div>`
            : "";

          const commentsHtml = (q.top_comments && q.top_comments.length)
            ? `<div class="comments-box"><strong>Peer Discussion Notes:</strong>${q.top_comments.map(c =>
                `<div class="comment-item"><strong>${escapeHtml(c.author)}</strong>${c.selected_answer ? ` &bull; Picked <strong>${escapeHtml(c.selected_answer)}</strong>` : ""}${c.upvotes ? ` &bull; ${c.upvotes} upvotes` : ""}<br>${highlightText(c.comment, term)}</div>`
              ).join("")}</div>`
            : "";

          const openAttr = (state.allExpanded || (state.practiceMode && hasSubmitted)) ? "open" : "";
          const ansText = q.correct_answers.length ? q.correct_answers.join(", ") : "Pending review";
          const linkText = q.source === "bank_b" ? "Video Walkthrough &nearr;" : "Reference Discussion &nearr;";
          const linkHtml = q.source_url
            ? `<a class="source-link" href="${escapeHtml(q.source_url)}" target="_blank" rel="noopener noreferrer">${linkText}</a>`
            : "";

          return `
            <article class="${cardClasses}">
              <div class="card-top">
                <div class="badges">
                  ${srcBadge}
                  ${typeBadge}
                  <span class="badge">Q#${q.question_number}</span>
                  <span class="badge">${escapeHtml(q.id)}</span>
                </div>
                <div class="card-tools">
                  ${linkHtml}
                  <button class="bookmark-btn ${saved ? "saved" : ""}" data-uid="${escapeHtml(q.uid)}" title="Bookmark question">${saved ? "&#9733; Saved" : "&#9734; Save"}</button>
                </div>
              </div>

              <div class="question-text">${highlightText(q.question, term)}</div>
              <div class="options">${optsHtml}</div>
              ${quizBar}

              <details class="ans-details" ${openAttr}>
                <summary>Show Correct Answer &amp; Explanation</summary>
                <div class="answer-box">
                  <div class="correct-badge">Answer: ${escapeHtml(ansText)}</div>
                  ${votesHtml}
                  ${q.explanation ? `<div class="explanation"><strong>Explanation:</strong> ${highlightText(q.explanation, term)}</div>` : ""}
                  ${commentsHtml}
                </div>
              </details>
            </article>
          `;
        }).join("");
      }

      document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          state.source = btn.dataset.source;
          if (state.source === "bank_a") { state.setNum = "all"; elSet.value = "all"; }
          state.page = 1;
          render();
        });
      });

      let searchTimer;
      elSearch.addEventListener("input", () => {
        elClearSearch.style.display = elSearch.value ? "block" : "none";
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
          state.search = elSearch.value;
          state.page = 1;
          render();
        }, 120);
      });
      elClearSearch.addEventListener("click", () => {
        elSearch.value = "";
        elClearSearch.style.display = "none";
        state.search = "";
        state.page = 1;
        render();
      });

      elType.addEventListener("change", () => { state.type = elType.value; state.page = 1; render(); });
      elSet.addEventListener("change", () => { state.setNum = elSet.value; state.page = 1; render(); });
      elStatus.addEventListener("change", () => { state.status = elStatus.value; state.page = 1; render(); });
      elPageSize.addEventListener("change", () => { state.pageSize = elPageSize.value; state.page = 1; render(); });

      elModeBtn.addEventListener("click", () => {
        state.practiceMode = !state.practiceMode;
        elModeBtn.textContent = state.practiceMode ? "Mode: Quiz" : "Mode: Study";
        elModeBtn.classList.toggle("active", true);
        render();
      });

      elExpandBtn.addEventListener("click", () => {
        state.allExpanded = !state.allExpanded;
        elExpandBtn.textContent = state.allExpanded ? "Collapse All" : "Expand All";
        elExpandBtn.classList.toggle("active", state.allExpanded);
        document.querySelectorAll("details.ans-details").forEach(d => { d.open = state.allExpanded; });
      });

      elResetBtn.addEventListener("click", () => {
        if (!Object.keys(state.userAnswers).length) return;
        state.userAnswers = {};
        state.pendingMulti = {};
        localStorage.removeItem(STORAGE_ANSWERS);
        render();
      });

      elThemeBtn.addEventListener("click", () => {
        applyTheme(!document.documentElement.classList.contains("dark"));
      });

      elList.addEventListener("click", (e) => {
        const bmBtn = e.target.closest(".bookmark-btn");
        if (bmBtn) {
          const uid = bmBtn.dataset.uid;
          if (state.bookmarks.has(uid)) state.bookmarks.delete(uid);
          else state.bookmarks.add(uid);
          localStorage.setItem(STORAGE_BOOKMARKS, JSON.stringify(Array.from(state.bookmarks)));
          render();
          return;
        }

        const retryBtn = e.target.closest(".retry-btn");
        if (retryBtn) {
          const uid = retryBtn.dataset.uid;
          delete state.userAnswers[uid];
          delete state.pendingMulti[uid];
          localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
          render();
          return;
        }

        const checkBtn = e.target.closest(".check-multi-btn");
        if (checkBtn) {
          const uid = checkBtn.dataset.uid;
          const picked = state.pendingMulti[uid] || [];
          if (picked.length) {
            state.userAnswers[uid] = [...picked].sort();
            delete state.pendingMulti[uid];
            localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
            render();
          }
          return;
        }

        if (!state.practiceMode) return;
        const optEl = e.target.closest(".option-item");
        if (!optEl) return;
        const uid = optEl.dataset.uid;
        const key = optEl.dataset.key;
        if (state.userAnswers[uid] && state.userAnswers[uid].length) return;

        const q = ALL_QUESTIONS.find(x => x.uid === uid);
        if (!q) return;

        if (q.required_choices_count <= 1) {
          state.userAnswers[uid] = [key];
          localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
          render();
        } else {
          const curr = state.pendingMulti[uid] || [];
          const idx = curr.indexOf(key);
          if (idx >= 0) curr.splice(idx, 1);
          else if (curr.length < q.required_choices_count) curr.push(key);
          state.pendingMulti[uid] = curr;
          render();
        }
      });

      window.addEventListener("scroll", () => {
        elBackTop.style.display = window.scrollY > 500 ? "inline-flex" : "none";
      });
      elBackTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

      render();
    })();
  </script>
</body>
</html>
"""

INDEX_REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url=DOP-C02_Study_Guide.html" />
  <title>AWS DOP-C02 Practice Question Bank</title>
</head>
<body>
  <p>Redirecting to <a href="DOP-C02_Study_Guide.html">AWS DOP-C02 Practice Question Bank &amp; Study Guide</a>...</p>
</body>
</html>
"""


def main() -> None:
    raw_a = json.loads(BANK_A_PATH.read_text(encoding="utf-8-sig"))
    raw_b = json.loads(BANK_B_PATH.read_text(encoding="utf-8-sig"))

    combined = normalize_bank_a(raw_a) + normalize_bank_b(raw_b)
    write_master_json(combined)
    write_anki_tsv(combined)

    payload = json.dumps(combined, ensure_ascii=False).replace("</", "<\\/")
    OUT_HTML.write_text(HTML_TEMPLATE.replace("__QUESTIONS_JSON__", payload), encoding="utf-8")
    INDEX_HTML.write_text(INDEX_REDIRECT_HTML, encoding="utf-8")

    print(
        f"Built:\n"
        f"  - {MASTER_JSON_PATH.relative_to(ROOT)} ({len(combined)} questions)\n"
        f"  - {ANKI_TSV_PATH.relative_to(ROOT)} ({len(combined)} cards)\n"
        f"  - {OUT_HTML.name} ({OUT_HTML.stat().st_size / (1024 * 1024):.2f} MB)\n"
        f"  - {INDEX_HTML.name} (GitHub Pages redirect)"
    )


if __name__ == "__main__":
    main()
