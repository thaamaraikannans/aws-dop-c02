"""Build the unified DOP-C02 master bank, Anki TSV deck, and modern interactive web app.

Maintained by Thaamaraikannan (@thaamaraikannans) - AWS DOP-C02 Community Question Bank.
Usage:
    python scripts/build_study_guide.py
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BANK_A_PATH = DATA_DIR / "dop_c02_bank_a.json"
BANK_B_PATH = DATA_DIR / "dop_c02_bank_b.json"
MASTER_JSON_PATH = DATA_DIR / "dop_c02_master_questions.json"
ANKI_TSV_PATH = DATA_DIR / "dop_c02_anki_deck.tsv"
INDEX_HTML = ROOT / "index.html"
GUIDE_REDIRECT_HTML = ROOT / "DOP-C02_Study_Guide.html"

DOMAIN_RULES = [
    ("CI/CD & Pipelines", ("codepipeline", "codebuild", "codedeploy", "codecommit", "codeartifact", "jenkins", "git", "pull request", "appspec")),
    ("IaC & Config Mgmt", ("cloudformation", "cdk", "terraform", "stackset", "systems manager", "ssm", "opsworks", "service catalog", "ansible", "chef")),
    ("Security & Governance", ("kms", "iam", "scp", "organizations", "control tower", "waf", "shield", "guardduty", "security hub", "inspector", "config", "cloudtrail", "secrets manager", "acm", "macie", "abac", "identity center")),
    ("Observability & Logging", ("cloudwatch", "x-ray", "opensearch", "kibana", "athena", "metric filter", "log group", "fluent bit", "container insights", "alarms")),
    ("Resilience & Multi-Region", ("route 53", "aurora", "dynamodb", "backup", "disaster recovery", "multi-az", "multi-region", "failover", "rto", "rpo", "replication", "s3 rtc", "pilot light", "warm standby")),
    ("Compute, Containers & Serverless", ("lambda", "ecs", "eks", "fargate", "ecr", "ec2", "auto scaling", "alb", "nlb", "api gateway", "sqs", "sns", "eventbridge", "step functions", "kinesis")),
]


def detect_domain(question_text: str, options_list: List[Dict[str, Any]]) -> str:
    hay = (question_text + " " + " ".join(str(o.get("text", "")) for o in options_list)).lower()
    best_domain = "Cloud Operations & Architecture"
    best_hits = 0
    for domain, keywords in DOMAIN_RULES:
        hits = sum(1 for kw in keywords if kw in hay)
        if hits > best_hits:
            best_hits = hits
            best_domain = domain
    return best_domain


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
        opts_list = q.get("options_list", [])
        normalized.append(
            {
                "uid": f"bank-a-{qnum}",
                "id": q.get("id", f"DOP-C02-Q{qnum:03d}"),
                "source": "bank_a",
                "source_label": "Core Bank",
                "set_number": None,
                "topic": q.get("topic", 1),
                "question_number": qnum,
                "domain": detect_domain(q.get("question", ""), opts_list),
                "exam": q.get("exam", "AWS Certified DevOps Engineer - Professional (DOP-C02)"),
                "type": q.get("type", "single_choice"),
                "required_choices_count": q.get("required_choices_count", 1),
                "question": q.get("question", ""),
                "options": q.get("options", {}),
                "options_list": opts_list,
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
        opts_list = q.get("options_list", [])
        normalized.append(
            {
                "uid": f"bank-b-{qnum}",
                "id": f"DOP-C02-PS-Q{qnum:03d}",
                "source": "bank_b",
                "source_label": f"Practice Set {set_num}",
                "set_number": set_num,
                "topic": set_num,
                "question_number": qnum,
                "domain": detect_domain(q.get("question", ""), opts_list),
                "exam": q.get("exam", "AWS Certified DevOps Engineer - Professional (DOP-C02)"),
                "type": q.get("type", "single_choice"),
                "required_choices_count": q.get("required_choices_count", 1),
                "question": q.get("question", ""),
                "options": q.get("options", {}),
                "options_list": opts_list,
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
            "domain": q["domain"],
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
        front = f"<b>[{html.escape(q['id'])}] {html.escape(q['source_label'])} &bull; {html.escape(q['domain'])} &bull; {html.escape(qtype)}</b><br><br>"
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
        rows.append(f"{front_clean}\t$back\t{tag}".replace("$back", back_clean))

    ANKI_TSV_PATH.write_text("\n".join(rows) + "\n", encoding="utf-8")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AWS DOP-C02 Practice Hub | 839 Questions | Thaamaraikannan</title>
  <meta name="description" content="Interactive AWS Certified DevOps Engineer - Professional (DOP-C02) 839-question practice hub, mock exam simulator, and study guide by Thaamaraikannan." />
  <style>
    :root {
      --bg: #f8fafc;
      --bg-elevated: #ffffff;
      --bg-subtle: #f1f5f9;
      --bg-glass: rgba(255, 255, 255, 0.86);
      --border: #e2e8f0;
      --border-strong: #cbd5e1;
      --text: #0f172a;
      --text-secondary: #334155;
      --text-muted: #64748b;
      --aws-orange: #ff9900;
      --aws-orange-soft: rgba(255, 153, 0, 0.14);
      --aws-orange-text: #c2410c;
      --blue: #2563eb;
      --blue-soft: rgba(37, 99, 235, 0.1);
      --blue-text: #1d4ed8;
      --purple: #7c3aed;
      --purple-soft: rgba(124, 58, 237, 0.1);
      --green: #059669;
      --green-soft: rgba(5, 150, 105, 0.1);
      --green-border: rgba(5, 150, 105, 0.35);
      --red: #dc2626;
      --red-soft: rgba(220, 38, 38, 0.1);
      --red-border: rgba(220, 38, 38, 0.35);
      --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
      --shadow-md: 0 8px 24px -4px rgba(15, 23, 42, 0.08);
      --radius: 14px;
    }

    html.dark {
      --bg: #070b14;
      --bg-elevated: #0f172a;
      --bg-subtle: #162033;
      --bg-glass: rgba(15, 23, 42, 0.85);
      --border: #1e293b;
      --border-strong: #334155;
      --text: #f8fafc;
      --text-secondary: #cbd5e1;
      --text-muted: #94a3b8;
      --aws-orange: #ff9900;
      --aws-orange-soft: rgba(255, 153, 0, 0.15);
      --aws-orange-text: #fbbf24;
      --blue: #3b82f6;
      --blue-soft: rgba(59, 130, 246, 0.16);
      --blue-text: #93c5fd;
      --purple: #a78bfa;
      --purple-soft: rgba(167, 139, 250, 0.16);
      --green: #10b981;
      --green-soft: rgba(16, 185, 129, 0.14);
      --green-border: rgba(16, 185, 129, 0.35);
      --red: #f87171;
      --red-soft: rgba(248, 113, 113, 0.14);
      --red-border: rgba(248, 113, 113, 0.35);
      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.3);
      --shadow-md: 0 12px 30px -6px rgba(0, 0, 0, 0.5);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }

    a { color: var(--blue-text); text-decoration: none; }
    a:hover { text-decoration: underline; }

    /* Top Navbar */
    .navbar {
      position: sticky;
      top: 0;
      z-index: 60;
      background: var(--bg-glass);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }
    .nav-inner {
      max-width: 1320px;
      margin: 0 auto;
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-logo {
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(135deg, #ff9900 0%, #f97316 100%);
      display: grid;
      place-items: center;
      color: #0b1120;
      font-weight: 900;
      font-size: 0.92rem;
      letter-spacing: -0.04em;
      box-shadow: 0 4px 14px rgba(255, 153, 0, 0.35);
      flex-shrink: 0;
    }
    .brand-title {
      font-size: 1.04rem;
      font-weight: 700;
      letter-spacing: -0.01em;
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .brand-tag {
      font-size: 0.7rem;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--aws-orange-soft);
      color: var(--aws-orange-text);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .brand-sub {
      font-size: 0.78rem;
      color: var(--text-muted);
    }

    .nav-modes {
      display: inline-flex;
      background: var(--bg-subtle);
      padding: 4px;
      border-radius: 11px;
      border: 1px solid var(--border);
      gap: 4px;
    }
    .mode-pill {
      border: none;
      background: transparent;
      color: var(--text-muted);
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .mode-pill:hover { color: var(--text); }
    .mode-pill.active {
      background: var(--bg-elevated);
      color: var(--text);
      box-shadow: var(--shadow-sm);
    }

    .nav-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 8px 13px;
      border-radius: 9px;
      border: 1px solid var(--border-strong);
      background: var(--bg-elevated);
      color: var(--text);
      font-size: 0.83rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      white-space: nowrap;
    }
    .btn:hover { border-color: var(--blue); color: var(--blue-text); }
    .btn.primary {
      background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
      border-color: transparent;
      color: #ffffff;
    }
    .btn.primary:hover { filter: brightness(1.1); color: #ffffff; }
    .btn.accent {
      background: linear-gradient(135deg, #ff9900 0%, #ea580c 100%);
      border-color: transparent;
      color: #0b1120;
      font-weight: 700;
    }
    .btn.accent:hover { filter: brightness(1.06); color: #0b1120; }
    .btn.ghost { background: transparent; border-color: var(--border); }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }

    /* Hero / Stats Strip */
    .hero-wrap {
      max-width: 1320px;
      margin: 20px auto 0;
      padding: 0 24px;
    }
    .hero-grid {
      display: grid;
      grid-template-columns: 1.5fr 1fr 1fr 1fr;
      gap: 14px;
    }
    @media (max-width: 960px) {
      .hero-grid { grid-template-columns: 1fr 1fr; }
    }
    @media (max-width: 580px) {
      .hero-grid { grid-template-columns: 1fr; }
    }

    .kpi-card {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow-sm);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 8px;
    }
    .kpi-hero {
      background: linear-gradient(135deg, rgba(37, 99, 235, 0.14) 0%, rgba(255, 153, 0, 0.10) 100%);
      border-color: var(--border-strong);
    }
    .kpi-label {
      font-size: 0.76rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      font-weight: 700;
    }
    .kpi-value {
      font-size: 1.65rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      line-height: 1.15;
    }
    .kpi-sub {
      font-size: 0.82rem;
      color: var(--text-muted);
    }
    .progress-track {
      width: 100%;
      height: 7px;
      background: var(--bg-subtle);
      border-radius: 999px;
      overflow: hidden;
    }
    .progress-fill {
      height: 100%;
      background: linear-gradient(90deg, #10b981, #3b82f6);
      width: 0%;
      transition: width 0.3s ease;
    }

    /* Main Workspace Layout */
    .workspace {
      max-width: 1320px;
      margin: 18px auto 60px;
      padding: 0 24px;
      display: grid;
      grid-template-columns: 280px minmax(0, 1fr);
      gap: 22px;
      align-items: start;
    }
    .workspace.no-sidebar {
      grid-template-columns: minmax(0, 1fr);
    }
    @media (max-width: 980px) {
      .workspace { grid-template-columns: minmax(0, 1fr); }
    }

    /* Sidebar */
    .sidebar {
      position: sticky;
      top: 80px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      box-shadow: var(--shadow-sm);
      max-height: calc(100vh - 100px);
      overflow-y: auto;
    }
    @media (max-width: 980px) {
      .sidebar { position: static; max-height: none; }
    }
    .side-section { margin-bottom: 18px; }
    .side-section:last-child { margin-bottom: 0; }
    .side-title {
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .side-item {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 7px 10px;
      border-radius: 8px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      font-size: 0.83rem;
      font-weight: 500;
      cursor: pointer;
      text-align: left;
      margin-bottom: 3px;
      transition: all 0.12s ease;
    }
    .side-item:hover { background: var(--bg-subtle); color: var(--text); }
    .side-item.active {
      background: var(--blue-soft);
      color: var(--blue-text);
      border-color: rgba(59, 130, 246, 0.25);
      font-weight: 600;
    }
    .side-count {
      font-size: 0.74rem;
      font-weight: 700;
      padding: 1px 7px;
      border-radius: 999px;
      background: var(--bg-subtle);
      color: var(--text-muted);
    }
    .set-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 5px;
    }
    .set-chip {
      padding: 5px 4px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-subtle);
      color: var(--text-secondary);
      font-size: 0.75rem;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
    }
    .set-chip:hover { border-color: var(--aws-orange); color: var(--aws-orange-text); }
    .set-chip.active {
      background: var(--aws-orange-soft);
      border-color: var(--aws-orange);
      color: var(--aws-orange-text);
    }

    /* Filter Toolbar */
    .toolbar {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 12px 14px;
      margin-bottom: 14px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      box-shadow: var(--shadow-sm);
    }
    .search-box {
      flex: 1 1 260px;
      position: relative;
    }
    .search-input {
      width: 100%;
      padding: 9px 34px 9px 12px;
      border-radius: 9px;
      border: 1px solid var(--border-strong);
      background: var(--bg-subtle);
      color: var(--text);
      font-size: 0.9rem;
      outline: none;
    }
    .search-input:focus {
      border-color: var(--blue);
      background: var(--bg-elevated);
      box-shadow: 0 0 0 3px var(--blue-soft);
    }
    .clear-search {
      position: absolute;
      right: 10px;
      top: 50%;
      transform: translateY(-50%);
      border: none;
      background: transparent;
      color: var(--text-muted);
      cursor: pointer;
      font-size: 1.1rem;
      display: none;
    }
    select.select-input, input.jump-input {
      padding: 8px 10px;
      border-radius: 9px;
      border: 1px solid var(--border-strong);
      background: var(--bg-subtle);
      color: var(--text);
      font-size: 0.83rem;
      font-weight: 500;
    }
    input.jump-input { width: 92px; }

    .subbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 14px;
      font-size: 0.84rem;
      color: var(--text-muted);
    }

    .pagination {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    /* Question Cards */
    .card {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px 24px;
      margin-bottom: 16px;
      box-shadow: var(--shadow-sm);
      position: relative;
      transition: border-color 0.15s ease;
    }
    .card:hover { border-color: var(--border-strong); }
    .card-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 14px;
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
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.02em;
      background: var(--bg-subtle);
      color: var(--text-secondary);
      border: 1px solid var(--border);
    }
    .badge.bank-a { background: var(--blue-soft); color: var(--blue-text); border-color: transparent; }
    .badge.bank-b { background: var(--aws-orange-soft); color: var(--aws-orange-text); border-color: transparent; }
    .badge.multi { background: var(--purple-soft); color: var(--purple); border-color: transparent; }
    .badge.domain { background: var(--bg-subtle); color: var(--text-muted); }

    .card-tools {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .icon-btn {
      padding: 4px 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-subtle);
      color: var(--text-muted);
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
    }
    .icon-btn:hover { border-color: var(--blue); color: var(--blue-text); }
    .icon-btn.saved {
      background: var(--aws-orange-soft);
      color: var(--aws-orange-text);
      border-color: var(--aws-orange);
    }

    .question-body {
      font-size: 1.01rem;
      font-weight: 500;
      color: var(--text);
      margin-bottom: 16px;
      line-height: 1.7;
    }

    .options-list {
      display: flex;
      flex-direction: column;
      gap: 9px;
    }

    .option-row {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 11px 14px;
      border-radius: 10px;
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      font-size: 0.94rem;
      line-height: 1.58;
      color: var(--text-secondary);
      transition: all 0.14s ease;
    }
    .interactive .option-row { cursor: pointer; }
    .interactive .option-row:hover {
      border-color: var(--blue);
      background: var(--blue-soft);
      color: var(--text);
    }
    .option-row.selected {
      border-color: var(--blue);
      background: var(--blue-soft);
      color: var(--text);
      box-shadow: inset 0 0 0 1px var(--blue);
    }
    .option-row.is-correct {
      border-color: var(--green);
      background: var(--green-soft);
      color: var(--text);
    }
    .option-row.is-wrong {
      border-color: var(--red);
      background: var(--red-soft);
      color: var(--text);
    }
    .opt-badge {
      flex: 0 0 auto;
      width: 26px;
      height: 26px;
      border-radius: 7px;
      background: var(--bg-elevated);
      border: 1px solid var(--border-strong);
      display: grid;
      place-items: center;
      font-size: 0.78rem;
      font-weight: 800;
      color: var(--text);
      margin-top: 1px;
    }

    .quiz-bar {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-top: 14px;
      flex-wrap: wrap;
    }
    .feedback-pill {
      font-size: 0.85rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 7px;
    }
    .feedback-pill.ok { background: var(--green-soft); color: var(--green); }
    .feedback-pill.bad { background: var(--red-soft); color: var(--red); }

    details.ans-panel { margin-top: 16px; }
    details.ans-panel summary {
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 0.86rem;
      font-weight: 700;
      color: var(--blue-text);
      user-select: none;
      padding: 4px 0;
    }

    .answer-card {
      margin-top: 10px;
      padding: 16px 18px;
      border-radius: 11px;
      background: var(--green-soft);
      border: 1px solid var(--green-border);
    }
    .answer-headline {
      font-size: 0.96rem;
      font-weight: 800;
      color: var(--green);
      margin-bottom: 8px;
    }
    .vote-bars {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin: 8px 0 12px;
    }
    .vote-pill {
      font-size: 0.76rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      color: var(--text-secondary);
    }
    .exp-block {
      font-size: 0.92rem;
      color: var(--text-secondary);
      line-height: 1.66;
    }
    .exp-block + .exp-block { margin-top: 10px; }
    .exp-tip {
      margin-top: 12px;
      padding: 10px 12px;
      border-radius: 8px;
      background: var(--aws-orange-soft);
      border-left: 3px solid var(--aws-orange);
      font-size: 0.88rem;
      color: var(--text);
    }
    .peer-notes {
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px dashed var(--green-border);
      font-size: 0.84rem;
    }
    .peer-note {
      margin-top: 6px;
      padding: 8px 10px;
      border-radius: 8px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      color: var(--text-secondary);
    }

    /* Mock Exam Simulator */
    .exam-shell {
      max-width: 1120px;
      margin: 22px auto 60px;
      padding: 0 24px;
    }
    .exam-setup {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 28px;
      box-shadow: var(--shadow-md);
      max-width: 680px;
      margin: 24px auto;
    }
    .exam-setup h2 { margin-top: 0; }
    .setup-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin: 18px 0 22px;
    }
    @media (max-width: 560px) { .setup-grid { grid-template-columns: 1fr; } }
    .field label {
      display: block;
      font-size: 0.8rem;
      font-weight: 700;
      color: var(--text-muted);
      margin-bottom: 6px;
      text-transform: uppercase;
    }
    .field select { width: 100%; }

    .exam-layout {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 260px;
      gap: 20px;
      align-items: start;
    }
    @media (max-width: 900px) { .exam-layout { grid-template-columns: minmax(0, 1fr); } }
    .exam-palette {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      position: sticky;
      top: 84px;
    }
    .timer-box {
      font-size: 1.5rem;
      font-weight: 800;
      font-variant-numeric: tabular-nums;
      text-align: center;
      padding: 10px;
      border-radius: 10px;
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      margin-bottom: 12px;
      color: var(--aws-orange-text);
    }
    .palette-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 6px;
      margin: 12px 0 16px;
      max-height: 300px;
      overflow-y: auto;
    }
    .pal-dot {
      padding: 6px 0;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-subtle);
      color: var(--text-muted);
      font-size: 0.76rem;
      font-weight: 700;
      cursor: pointer;
    }
    .pal-dot.current { border-color: var(--blue); box-shadow: 0 0 0 2px var(--blue-soft); color: var(--text); }
    .pal-dot.answered { background: var(--blue-soft); color: var(--blue-text); border-color: transparent; }
    .pal-dot.flagged { border-color: var(--aws-orange); color: var(--aws-orange-text); }
    .pal-dot.res-ok { background: var(--green-soft); color: var(--green); border-color: var(--green-border); }
    .pal-dot.res-bad { background: var(--red-soft); color: var(--red); border-color: var(--red-border); }

    .result-banner {
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      margin-bottom: 20px;
      box-shadow: var(--shadow-md);
    }
    .domain-bars {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 12px;
      margin-top: 16px;
    }
    .domain-stat {
      padding: 10px 12px;
      border-radius: 9px;
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      font-size: 0.83rem;
    }

    /* Footer & Modals */
    .footer {
      border-top: 1px solid var(--border);
      padding: 24px;
      text-align: center;
      font-size: 0.84rem;
      color: var(--text-muted);
      margin-top: 40px;
    }
    .back-top {
      position: fixed;
      right: 22px;
      bottom: 22px;
      z-index: 45;
      display: none;
      box-shadow: var(--shadow-md);
    }
    mark {
      background: #fde047;
      color: #0f172a;
      padding: 0 2px;
      border-radius: 3px;
    }
    .hidden { display: none !important; }
    .empty-state {
      text-align: center;
      padding: 48px 20px;
      background: var(--bg-elevated);
      border: 1px dashed var(--border-strong);
      border-radius: var(--radius);
      color: var(--text-muted);
    }
  </style>
</head>
<body>
  <nav class="navbar">
    <div class="nav-inner">
      <div class="brand">
        <div class="brand-logo">AWS</div>
        <div>
          <div class="brand-title">
            DOP-C02 Practice Hub
            <span class="brand-tag">839 Questions</span>
          </div>
          <div class="brand-sub">
            Community Question Bank by
            <a href="https://github.com/thaamaraikannans/aws-dop-c02" target="_blank" rel="noopener noreferrer">@thaamaraikannans</a>
          </div>
        </div>
      </div>

      <div class="nav-modes" role="tablist">
        <button class="mode-pill active" data-appmode="study">Study Bank</button>
        <button class="mode-pill" data-appmode="quiz">Interactive Quiz</button>
        <button class="mode-pill" data-appmode="exam">Mock Exam</button>
      </div>

      <div class="nav-actions">
        <button class="btn ghost" id="export-btn" title="Export bookmarked &amp; missed questions as JSON">Export Weak List</button>
        <button class="btn ghost" id="reset-btn" title="Reset saved quiz answers">Reset Progress</button>
        <button class="btn" id="theme-btn">Light Mode</button>
      </div>
    </div>
  </nav>

  <!-- KPI Hero Strip -->
  <section class="hero-wrap">
    <div class="hero-grid">
      <div class="kpi-card kpi-hero">
        <div class="kpi-label">AWS Certified DevOps Engineer &ndash; Professional</div>
        <div class="kpi-value">839 Curated Scenarios</div>
        <div class="kpi-sub">
          410 Core Bank + 429 Practice Sets (Sets 1&ndash;23) &bull;
          <a href="https://github.com/thaamaraikannans/aws-dop-c02" target="_blank" rel="noopener noreferrer">Star / Contribute on GitHub &nearr;</a>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Practice Progress</div>
        <div class="kpi-value" id="kpi-answered">0 / 839</div>
        <div class="progress-track"><div class="progress-fill" id="kpi-progress-bar"></div></div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Accuracy Rate</div>
        <div class="kpi-value" id="kpi-accuracy">--%</div>
        <div class="kpi-sub" id="kpi-correct-sub">0 correct &bull; AWS passing bar: 75%</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Saved &amp; Quick Exam</div>
        <div class="kpi-value" id="kpi-saved">0 Saved</div>
        <div>
          <button class="btn accent" id="quick-exam-btn" style="width: 100%; padding: 6px 10px;">Launch 25-Q Mock Exam</button>
        </div>
      </div>
    </div>
  </section>

  <!-- Study & Quiz Workspace -->
  <div id="browse-view" class="workspace">
    <aside class="sidebar">
      <div class="side-section">
        <div class="side-title">Question Banks</div>
        <button class="side-item active" data-source="all"><span>All Questions</span><span class="side-count">839</span></button>
        <button class="side-item" data-source="bank_a"><span>Core Question Bank</span><span class="side-count">410</span></button>
        <button class="side-item" data-source="bank_b"><span>Practice Sets 1&ndash;23</span><span class="side-count">429</span></button>
      </div>

      <div class="side-section">
        <div class="side-title">AWS Exam Domains</div>
        <div id="domain-filters"></div>
      </div>

      <div class="side-section">
        <div class="side-title">
          <span>Practice Sets (1&ndash;23)</span>
          <button id="clear-set-btn" style="border:none;background:none;color:var(--blue-text);cursor:pointer;font-size:0.74rem;font-weight:600;">All</button>
        </div>
        <div class="set-grid" id="set-grid"></div>
      </div>
    </aside>

    <main>
      <div class="toolbar">
        <div class="search-box">
          <input type="text" id="search" class="search-input" placeholder="Search keywords, AWS services (CodeDeploy, KMS, CloudFormation...), Q#, or ID..." />
          <button id="clear-search" class="clear-search">&times;</button>
        </div>

        <select id="type-filter" class="select-input" aria-label="Question type">
          <option value="all">All Types</option>
          <option value="single_choice">Single Choice</option>
          <option value="multiple_choice">Multiple Choice</option>
        </select>

        <select id="status-filter" class="select-input" aria-label="Status filter">
          <option value="all">All Status</option>
          <option value="bookmarked">Bookmarked</option>
          <option value="unanswered">Unanswered</option>
          <option value="incorrect">Incorrect</option>
          <option value="correct">Correct</option>
        </select>

        <select id="page-size" class="select-input" aria-label="Items per page">
          <option value="20" selected>20 / page</option>
          <option value="50">50 / page</option>
          <option value="100">100 / page</option>
          <option value="all">Show All</option>
        </select>

        <input type="number" id="jump-q" class="jump-input" min="1" max="839" placeholder="Jump #" title="Jump to question index in current filter" />
        <button class="btn" id="expand-all-btn">Expand All</button>
      </div>

      <div class="subbar">
        <div id="results-summary">Showing 0 questions</div>
        <div class="pagination" id="pagination-top"></div>
      </div>

      <div id="questions-list"></div>

      <div class="subbar" style="margin-top: 18px;">
        <div id="results-summary-bottom"></div>
        <div class="pagination" id="pagination-bottom"></div>
      </div>
    </main>
  </div>

  <!-- Timed Mock Exam Simulator View -->
  <section id="exam-view" class="exam-shell hidden">
    <div id="exam-setup-panel" class="exam-setup">
      <h2>Timed Mock Exam Simulator</h2>
      <p style="color: var(--text-muted); margin-top: 6px;">
        Simulate the AWS DOP-C02 exam experience with a countdown timer, question navigator, flag-for-review, and domain-level score breakdown.
      </p>
      <div class="setup-grid">
        <div class="field">
          <label for="exam-source">Question Source</label>
          <select id="exam-source" class="select-input">
            <option value="all">All Banks (839 Qs)</option>
            <option value="bank_a">Core Bank (410 Qs)</option>
            <option value="bank_b">Practice Sets 1&ndash;23 (429 Qs)</option>
          </select>
        </div>
        <div class="field">
          <label for="exam-count">Question Count &amp; Time</label>
          <select id="exam-count" class="select-input">
            <option value="10">10 Questions (24 mins)</option>
            <option value="25" selected>25 Questions (60 mins)</option>
            <option value="50">50 Questions (120 mins)</option>
            <option value="75">75 Questions (Full 180 mins)</option>
          </select>
        </div>
      </div>
      <div style="display:flex; gap:10px; flex-wrap:wrap;">
        <button class="btn accent" id="start-exam-btn">Start Mock Exam</button>
        <button class="btn ghost" id="cancel-exam-btn">Back to Study Bank</button>
      </div>
    </div>

    <div id="exam-active-panel" class="hidden">
      <div id="exam-result-banner" class="result-banner hidden"></div>
      <div class="exam-layout">
        <div>
          <div id="exam-question-host"></div>
          <div style="display:flex; justify-content:space-between; gap:10px; margin-top:14px; flex-wrap:wrap;">
            <div style="display:flex; gap:8px;">
              <button class="btn" id="exam-prev-btn">&larr; Previous</button>
              <button class="btn" id="exam-next-btn">Next &rarr;</button>
            </div>
            <div style="display:flex; gap:8px;">
              <button class="btn" id="exam-flag-btn">Flag for Review</button>
              <button class="btn primary" id="exam-submit-btn">Submit Exam</button>
            </div>
          </div>
        </div>

        <aside class="exam-palette">
          <div class="timer-box" id="exam-timer">60:00</div>
          <div style="font-size:0.78rem; color:var(--text-muted); display:flex; justify-content:space-between;">
            <span id="exam-prog-text">0 / 25 answered</span>
            <span id="exam-flag-text">0 flagged</span>
          </div>
          <div class="palette-grid" id="exam-palette-grid"></div>
          <button class="btn ghost" id="exam-new-btn" style="width:100%;">New Mock Exam</button>
        </aside>
      </div>
    </div>
  </section>

  <footer class="footer">
    AWS Certified DevOps Engineer &ndash; Professional (DOP-C02) Community Question Bank &bull;
    Built &amp; Maintained by <a href="https://github.com/thaamaraikannans/aws-dop-c02" target="_blank" rel="noopener noreferrer">Thaamaraikannan (@thaamaraikannans)</a>
  </footer>

  <button class="btn primary back-top" id="back-top-btn">&uarr; Top</button>

  <script id="questions-data" type="application/json">__QUESTIONS_JSON__</script>
  <script>
    (function () {
      const ALL_QUESTIONS = JSON.parse(document.getElementById("questions-data").textContent);

      const STORAGE_BOOKMARKS = "thaamarai_dop_c02_bookmarks_v2";
      const STORAGE_ANSWERS = "thaamarai_dop_c02_answers_v2";
      const STORAGE_THEME = "thaamarai_dop_c02_theme_v2";

      let state = {
        appMode: "study", // study | quiz | exam
        source: "all",
        domain: "all",
        setNum: "all",
        type: "all",
        status: "all",
        search: "",
        pageSize: 20,
        page: 1,
        allExpanded: false,
        bookmarks: new Set(JSON.parse(localStorage.getItem(STORAGE_BOOKMARKS) || "[]")),
        userAnswers: JSON.parse(localStorage.getItem(STORAGE_ANSWERS) || "{}"),
        pendingMulti: {}
      };

      let exam = {
        questions: [],
        answers: {},
        flagged: new Set(),
        idx: 0,
        submitted: false,
        secondsLeft: 0,
        timerId: null
      };

      const elBrowse = document.getElementById("browse-view");
      const elExamView = document.getElementById("exam-view");
      const elList = document.getElementById("questions-list");
      const elSearch = document.getElementById("search");
      const elClearSearch = document.getElementById("clear-search");
      const elType = document.getElementById("type-filter");
      const elStatus = document.getElementById("status-filter");
      const elPageSize = document.getElementById("page-size");
      const elJump = document.getElementById("jump-q");
      const elExpandBtn = document.getElementById("expand-all-btn");
      const elThemeBtn = document.getElementById("theme-btn");
      const elSummaryTop = document.getElementById("results-summary");
      const elSummaryBottom = document.getElementById("results-summary-bottom");
      const elPagTop = document.getElementById("pagination-top");
      const elPagBottom = document.getElementById("pagination-bottom");
      const elBackTop = document.getElementById("back-top-btn");

      function applyTheme(dark) {
        document.documentElement.classList.toggle("dark", dark);
        elThemeBtn.textContent = dark ? "Light Mode" : "Dark Mode";
        localStorage.setItem(STORAGE_THEME, dark ? "dark" : "light");
      }
      const savedTheme = localStorage.getItem(STORAGE_THEME);
      applyTheme(savedTheme ? savedTheme === "dark" : true);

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

      function formatExplanationHtml(text, term) {
        if (!text) return "";
        const tipSplit = text.split(/(?=Exam tip\.|Here's a useful exam tip\.|Keep this point in mind|The main takeaway is|A helpful shortcut is this\.)/i);
        let main = tipSplit[0] || "";
        let tip = tipSplit.slice(1).join(" ").trim();
        const blocks = main.split(/(?=Now let's rule out|Here's why the alternatives|The other choices do not work|The remaining options can be eliminated|Let's quickly check the incorrect)/i);
        let htmlOut = blocks.map((b, idx) => {
          const label = idx === 0 ? "Reasoning" : "Distractor Analysis";
          return `<div class="exp-block"><strong>${label}:</strong> ${highlightText(b.trim(), term)}</div>`;
        }).join("");
        if (tip) {
          htmlOut += `<div class="exp-tip"><strong>Exam Tip:</strong> ${highlightText(tip, term)}</div>`;
        }
        return htmlOut;
      }

      // Build Domain & Set Sidebar
      function buildSidebar() {
        const domainCounts = {};
        for (const q of ALL_QUESTIONS) {
          domainCounts[q.domain] = (domainCounts[q.domain] || 0) + 1;
        }
        const elDom = document.getElementById("domain-filters");
        const domains = Object.entries(domainCounts).sort((a, b) => b[1] - a[1]);
        elDom.innerHTML =
          `<button class="side-item active" data-domain="all"><span>All Domains</span><span class="side-count">${ALL_QUESTIONS.length}</span></button>` +
          domains.map(([d, c]) =>
            `<button class="side-item" data-domain="${escapeHtml(d)}"><span>${escapeHtml(d)}</span><span class="side-count">${c}</span></button>`
          ).join("");

        const sets = Array.from(new Set(ALL_QUESTIONS.filter(q => q.source === "bank_b").map(q => q.set_number))).sort((a, b) => a - b);
        const elGrid = document.getElementById("set-grid");
        elGrid.innerHTML = sets.map(s => `<button class="set-chip" data-set="${s}">S${s}</button>`).join("");
      }
      buildSidebar();

      function updateKPIs() {
        let answered = 0;
        let correct = 0;
        for (const q of ALL_QUESTIONS) {
          const ua = state.userAnswers[q.uid];
          if (ua && ua.length) {
            answered++;
            if (isAnswerCorrect(q, ua)) correct++;
          }
        }
        const pctProg = Math.round((answered / ALL_QUESTIONS.length) * 100);
        const acc = answered ? Math.round((correct / answered) * 100) : null;
        document.getElementById("kpi-answered").textContent = `${answered} / ${ALL_QUESTIONS.length}`;
        document.getElementById("kpi-progress-bar").style.width = `${pctProg}%`;
        document.getElementById("kpi-accuracy").textContent = acc !== null ? `${acc}%` : "--%";
        document.getElementById("kpi-correct-sub").textContent = `${correct} correct • AWS passing bar: 75%`;
        document.getElementById("kpi-saved").textContent = `${state.bookmarks.size} Saved`;
      }

      function getFiltered() {
        const term = state.search.toLowerCase().trim();
        return ALL_QUESTIONS.filter(q => {
          if (state.source !== "all" && q.source !== state.source) return false;
          if (state.domain !== "all" && q.domain !== state.domain) return false;
          if (state.setNum !== "all" && (q.source !== "bank_b" || String(q.set_number) !== state.setNum)) return false;
          if (state.type !== "all" && q.type !== state.type) return false;

          const ua = state.userAnswers[q.uid];
          if (state.status === "bookmarked" && !state.bookmarks.has(q.uid)) return false;
          if (state.status === "unanswered" && ua && ua.length) return false;
          if (state.status === "correct" && !(ua && ua.length && isAnswerCorrect(q, ua))) return false;
          if (state.status === "incorrect" && !(ua && ua.length && !isAnswerCorrect(q, ua))) return false;

          if (term) {
            const hay = (
              q.id + " " + q.source_label + " " + q.domain + " q" + q.question_number + " " +
              q.question + " " + q.options_list.map(o => o.key + " " + o.text).join(" ") + " " + q.explanation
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
        prev.onclick = () => { state.page--; renderBrowse(); window.scrollTo({ top: 0, behavior: "smooth" }); };

        const info = document.createElement("span");
        info.style.padding = "0 6px";
        info.textContent = `Page ${state.page} of ${totalPages}`;

        const next = document.createElement("button");
        next.className = "btn";
        next.textContent = "Next";
        next.disabled = state.page >= totalPages;
        next.onclick = () => { state.page++; renderBrowse(); window.scrollTo({ top: 0, behavior: "smooth" }); };

        container.append(prev, info, next);
      }

      function renderQuestionCard(q, term, interactive) {
        const isMulti = q.required_choices_count > 1;
        const srcClass = q.source === "bank_b" ? "bank-b" : "bank-a";
        const typeBadge = isMulti
          ? `<span class="badge multi">CHOOSE ${q.required_choices_count}</span>`
          : `<span class="badge">SINGLE CHOICE</span>`;
        const saved = state.bookmarks.has(q.uid);
        const ua = state.userAnswers[q.uid] || [];
        const hasSubmitted = ua.length > 0;
        const pending = state.pendingMulti[q.uid] || [];

        const optsHtml = q.options_list.map(opt => {
          let cls = "option-row";
          if (interactive) {
            if (hasSubmitted) {
              const isCorr = q.correct_answers.includes(opt.key);
              const picked = ua.includes(opt.key);
              if (isCorr) cls += " is-correct";
              else if (picked && !isCorr) cls += " is-wrong";
            } else if (pending.includes(opt.key)) {
              cls += " selected";
            }
          }
          return `
            <div class="${cls}" data-uid="${escapeHtml(q.uid)}" data-key="${escapeHtml(opt.key)}">
              <span class="opt-badge">${escapeHtml(opt.key)}</span>
              <div>${highlightText(opt.text, term)}</div>
            </div>
          `;
        }).join("");

        let quizBar = "";
        if (interactive) {
          const checkBtn = isMulti && !hasSubmitted
            ? `<button class="btn primary check-multi-btn" data-uid="${escapeHtml(q.uid)}" ${pending.length === 0 ? "disabled" : ""}>Check Answer (${pending.length}/${q.required_choices_count})</button>`
            : "";
          const retryBtn = hasSubmitted
            ? `<button class="btn retry-btn" data-uid="${escapeHtml(q.uid)}">Try Again</button>`
            : "";
          let fb = "";
          if (hasSubmitted) {
            if (!q.correct_answers.length) fb = `<span class="feedback-pill">Answer pending community review</span>`;
            else if (isAnswerCorrect(q, ua)) fb = `<span class="feedback-pill ok">&#10003; Correct!</span>`;
            else fb = `<span class="feedback-pill bad">&#10007; Incorrect (Your pick: ${escapeHtml(ua.join(", "))})</span>`;
          }
          quizBar = `<div class="quiz-bar">${checkBtn}${retryBtn}${fb}</div>`;
        }

        const votesEntries = Object.entries(q.community_votes || {});
        const votesHtml = votesEntries.length
          ? `<div class="vote-bars">${votesEntries.map(([k, v]) => `<span class="vote-pill">${escapeHtml(k)}: ${v} votes</span>`).join("")}</div>`
          : "";

        const commentsHtml = (q.top_comments && q.top_comments.length)
          ? `<div class="peer-notes"><strong>Peer Notes:</strong>${q.top_comments.map(c =>
              `<div class="peer-note"><strong>${escapeHtml(c.author)}</strong>${c.selected_answer ? ` &bull; Picked <strong>${escapeHtml(c.selected_answer)}</strong>` : ""}${c.upvotes ? ` &bull; ${c.upvotes} upvotes` : ""}<br>${highlightText(c.comment, term)}</div>`
            ).join("")}</div>`
          : "";

        const openAttr = (state.allExpanded || (interactive && hasSubmitted)) ? "open" : "";
        const ansText = q.correct_answers.length ? q.correct_answers.join(", ") : "Pending review";
        const linkText = q.source === "bank_b" ? "Walkthrough &nearr;" : "Reference &nearr;";
        const linkHtml = q.source_url
          ? `<a class="icon-btn" href="${escapeHtml(q.source_url)}" target="_blank" rel="noopener noreferrer">${linkText}</a>`
          : "";

        return `
          <article class="card ${interactive ? "interactive" : ""}">
            <div class="card-header">
              <div class="badges">
                <span class="badge ${srcClass}">${escapeHtml(q.source_label)}</span>
                ${typeBadge}
                <span class="badge domain">${escapeHtml(q.domain)}</span>
                <span class="badge">${escapeHtml(q.id)}</span>
              </div>
              <div class="card-tools">
                ${linkHtml}
                <button class="icon-btn bookmark-btn ${saved ? "saved" : ""}" data-uid="${escapeHtml(q.uid)}">${saved ? "&#9733; Saved" : "&#9734; Save"}</button>
              </div>
            </div>
            <div class="question-body">${highlightText(q.question, term)}</div>
            <div class="options-list">${optsHtml}</div>
            ${quizBar}
            <details class="ans-panel" ${openAttr}>
              <summary>Show Correct Answer &amp; Detailed Explanation</summary>
              <div class="answer-card">
                <div class="answer-headline">Correct Answer: ${escapeHtml(ansText)}</div>
                ${votesHtml}
                ${formatExplanationHtml(q.explanation, term)}
                ${commentsHtml}
              </div>
            </details>
          </article>
        `;
      }

      function renderBrowse() {
        updateKPIs();
        const filtered = getFiltered();
        const total = filtered.length;
        const size = state.pageSize === "all" ? Math.max(1, total) : Number(state.pageSize);
        const totalPages = Math.max(1, Math.ceil(total / size));
        if (state.page > totalPages) state.page = totalPages;

        const startIdx = (state.page - 1) * size;
        const pageItems = filtered.slice(startIdx, startIdx + size);
        const term = state.search.trim();

        const summary = total === 0
          ? "Showing 0 matching questions"
          : `Showing ${startIdx + 1}–${startIdx + pageItems.length} of ${total} questions`;
        elSummaryTop.textContent = summary;
        elSummaryBottom.textContent = summary;
        elJump.max = String(Math.max(1, total));

        renderPagination(elPagTop, totalPages);
        renderPagination(elPagBottom, totalPages);

        if (!pageItems.length) {
          elList.innerHTML = `<div class="empty-state"><h3>No questions match your current filters</h3><p>Try clearing your search query or selecting another domain/bank.</p></div>`;
          return;
        }
        const interactive = state.appMode === "quiz";
        elList.innerHTML = pageItems.map(q => renderQuestionCard(q, term, interactive)).join("");
      }

      // App mode switching
      function setAppMode(mode) {
        state.appMode = mode;
        document.querySelectorAll(".mode-pill").forEach(p => p.classList.toggle("active", p.dataset.appmode === mode));
        elBrowse.classList.toggle("hidden", mode === "exam");
        elExamView.classList.toggle("hidden", mode !== "exam");
        if (mode !== "exam") renderBrowse();
      }

      document.querySelectorAll(".mode-pill").forEach(btn => {
        btn.addEventListener("click", () => setAppMode(btn.dataset.appmode));
      });

      // Sidebar listeners
      document.querySelectorAll("[data-source]").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("[data-source]").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          state.source = btn.dataset.source;
          if (state.source === "bank_a") {
            state.setNum = "all";
            document.querySelectorAll(".set-chip").forEach(c => c.classList.remove("active"));
          }
          state.page = 1;
          renderBrowse();
        });
      });

      document.getElementById("domain-filters").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-domain]");
        if (!btn) return;
        document.querySelectorAll("[data-domain]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        state.domain = btn.dataset.domain;
        state.page = 1;
        renderBrowse();
      });

      document.getElementById("set-grid").addEventListener("click", (e) => {
        const chip = e.target.closest(".set-chip");
        if (!chip) return;
        const val = chip.dataset.set;
        state.setNum = state.setNum === val ? "all" : val;
        document.querySelectorAll(".set-chip").forEach(c => c.classList.toggle("active", c.dataset.set === state.setNum));
        if (state.setNum !== "all") {
          state.source = "bank_b";
          document.querySelectorAll("[data-source]").forEach(b => b.classList.toggle("active", b.dataset.source === "bank_b"));
        }
        state.page = 1;
        renderBrowse();
      });

      document.getElementById("clear-set-btn").addEventListener("click", () => {
        state.setNum = "all";
        document.querySelectorAll(".set-chip").forEach(c => c.classList.remove("active"));
        state.page = 1;
        renderBrowse();
      });

      // Toolbar listeners
      let searchTimer;
      elSearch.addEventListener("input", () => {
        elClearSearch.style.display = elSearch.value ? "block" : "none";
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => { state.search = elSearch.value; state.page = 1; renderBrowse(); }, 120);
      });
      elClearSearch.addEventListener("click", () => {
        elSearch.value = "";
        elClearSearch.style.display = "none";
        state.search = "";
        state.page = 1;
        renderBrowse();
      });

      elType.addEventListener("change", () => { state.type = elType.value; state.page = 1; renderBrowse(); });
      elStatus.addEventListener("change", () => { state.status = elStatus.value; state.page = 1; renderBrowse(); });
      elPageSize.addEventListener("change", () => { state.pageSize = elPageSize.value; state.page = 1; renderBrowse(); });
      elJump.addEventListener("change", () => {
        const n = parseInt(elJump.value, 10);
        if (!n || n < 1 || state.pageSize === "all") return;
        state.page = Math.ceil(n / Number(state.pageSize));
        renderBrowse();
      });

      elExpandBtn.addEventListener("click", () => {
        state.allExpanded = !state.allExpanded;
        elExpandBtn.textContent = state.allExpanded ? "Collapse All" : "Expand All";
        document.querySelectorAll("details.ans-panel").forEach(d => { d.open = state.allExpanded; });
      });

      elThemeBtn.addEventListener("click", () => applyTheme(!document.documentElement.classList.contains("dark")));

      document.getElementById("reset-btn").addEventListener("click", () => {
        state.userAnswers = {};
        state.pendingMulti = {};
        localStorage.removeItem(STORAGE_ANSWERS);
        renderBrowse();
      });

      document.getElementById("export-btn").addEventListener("click", () => {
        const weak = ALL_QUESTIONS.filter(q => {
          const ua = state.userAnswers[q.uid];
          const wrong = ua && ua.length && !isAnswerCorrect(q, ua);
          return state.bookmarks.has(q.uid) || wrong;
        });
        const blob = new Blob([JSON.stringify(weak, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dop_c02_review_list.json";
        a.click();
        URL.revokeObjectURL(url);
      });

      // Card delegation
      elList.addEventListener("click", (e) => {
        const bm = e.target.closest(".bookmark-btn");
        if (bm) {
          const uid = bm.dataset.uid;
          if (state.bookmarks.has(uid)) state.bookmarks.delete(uid);
          else state.bookmarks.add(uid);
          localStorage.setItem(STORAGE_BOOKMARKS, JSON.stringify(Array.from(state.bookmarks)));
          renderBrowse();
          return;
        }
        const retry = e.target.closest(".retry-btn");
        if (retry) {
          const uid = retry.dataset.uid;
          delete state.userAnswers[uid];
          delete state.pendingMulti[uid];
          localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
          renderBrowse();
          return;
        }
        const chk = e.target.closest(".check-multi-btn");
        if (chk) {
          const uid = chk.dataset.uid;
          const picked = state.pendingMulti[uid] || [];
          if (picked.length) {
            state.userAnswers[uid] = [...picked].sort();
            delete state.pendingMulti[uid];
            localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
            renderBrowse();
          }
          return;
        }
        if (state.appMode !== "quiz") return;
        const opt = e.target.closest(".option-row");
        if (!opt) return;
        const uid = opt.dataset.uid;
        const key = opt.dataset.key;
        if (state.userAnswers[uid] && state.userAnswers[uid].length) return;
        const q = ALL_QUESTIONS.find(x => x.uid === uid);
        if (!q) return;

        if (q.required_choices_count <= 1) {
          state.userAnswers[uid] = [key];
          localStorage.setItem(STORAGE_ANSWERS, JSON.stringify(state.userAnswers));
          renderBrowse();
        } else {
          const curr = state.pendingMulti[uid] || [];
          const i = curr.indexOf(key);
          if (i >= 0) curr.splice(i, 1);
          else if (curr.length < q.required_choices_count) curr.push(key);
          state.pendingMulti[uid] = curr;
          renderBrowse();
        }
      });

      // --- Mock Exam Simulator ---
      function shuffle(arr) {
        const copy = [...arr];
        for (let i = copy.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [copy[i], copy[j]] = [copy[j], copy[i]];
        }
        return copy;
      }

      function startMockExam(src, count) {
        clearInterval(exam.timerId);
        const pool = ALL_QUESTIONS.filter(q => q.correct_answers.length && (src === "all" || q.source === src));
        exam.questions = shuffle(pool).slice(0, count);
        exam.answers = {};
        exam.flagged = new Set();
        exam.idx = 0;
        exam.submitted = false;
        exam.secondsLeft = Math.round(count * 144); // 75 Qs = 180 mins

        document.getElementById("exam-setup-panel").classList.add("hidden");
        document.getElementById("exam-active-panel").classList.remove("hidden");
        document.getElementById("exam-result-banner").classList.add("hidden");
        document.getElementById("exam-submit-btn").classList.remove("hidden");

        exam.timerId = setInterval(() => {
          if (exam.submitted) return;
          exam.secondsLeft = Math.max(0, exam.secondsLeft - 1);
          updateTimerDisplay();
          if (exam.secondsLeft === 0) submitMockExam();
        }, 1000);
        updateTimerDisplay();
        renderExam();
      }

      function updateTimerDisplay() {
        const m = Math.floor(exam.secondsLeft / 60);
        const s = exam.secondsLeft % 60;
        document.getElementById("exam-timer").textContent = `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
      }

      function submitMockExam() {
        exam.submitted = true;
        clearInterval(exam.timerId);
        document.getElementById("exam-submit-btn").classList.add("hidden");

        let correct = 0;
        const domStats = {};
        for (const q of exam.questions) {
          const ua = exam.answers[q.uid] || [];
          const ok = isAnswerCorrect(q, ua);
          if (ok) correct++;
          if (!domStats[q.domain]) domStats[q.domain] = { ok: 0, total: 0 };
          domStats[q.domain].total++;
          if (ok) domStats[q.domain].ok++;
        }
        const total = exam.questions.length;
        const pct = Math.round((correct / total) * 100);
        const passed = pct >= 75;
        const banner = document.getElementById("exam-result-banner");
        banner.classList.remove("hidden");
        banner.innerHTML = `
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div>
              <div style="font-size:0.8rem; text-transform:uppercase; font-weight:700; color:var(--text-muted);">Mock Exam Complete</div>
              <h2 style="margin:4px 0;">Score: ${correct} / ${total} (${pct}%) &mdash;
                <span style="color:${passed ? "var(--green)" : "var(--red)"};">${passed ? "PASS (75%+ Benchmark)" : "KEEP PRACTICING (<75%)"}</span>
              </h2>
            </div>
            <button class="btn primary" id="review-new-exam-btn">Take Another Exam</button>
          </div>
          <div class="domain-bars">
            ${Object.entries(domStats).map(([d, st]) => {
              const dp = Math.round((st.ok / st.total) * 100);
              return `<div class="domain-stat"><strong>${escapeHtml(d)}</strong><br>${st.ok} / ${st.total} (${dp}%)</div>`;
            }).join("")}
          </div>
        `;
        document.getElementById("review-new-exam-btn").onclick = () => {
          document.getElementById("exam-active-panel").classList.add("hidden");
          document.getElementById("exam-setup-panel").classList.remove("hidden");
        };
        renderExam();
      }

      function renderExam() {
        const q = exam.questions[exam.idx];
        const ua = exam.answers[q.uid] || [];
        const isMulti = q.required_choices_count > 1;
        const host = document.getElementById("exam-question-host");

        const optsHtml = q.options_list.map(opt => {
          let cls = "option-row";
          const picked = ua.includes(opt.key);
          if (exam.submitted) {
            if (q.correct_answers.includes(opt.key)) cls += " is-correct";
            else if (picked) cls += " is-wrong";
          } else if (picked) {
            cls += " selected";
          }
          return `
            <div class="${cls}" data-exam-key="${escapeHtml(opt.key)}">
              <span class="opt-badge">${escapeHtml(opt.key)}</span>
              <div>${escapeHtml(opt.text)}</div>
            </div>
          `;
        }).join("");

        const explanationHtml = exam.submitted
          ? `<div class="answer-card" style="margin-top:16px;">
               <div class="answer-headline">Correct Answer: ${escapeHtml(q.correct_answers.join(", "))}${ua.length ? ` &bull; Your Pick: ${escapeHtml(ua.join(", "))}` : " &bull; Unanswered"}</div>
               ${formatExplanationHtml(q.explanation, "")}
             </div>`
          : "";

        host.innerHTML = `
          <article class="card interactive">
            <div class="card-header">
              <div class="badges">
                <span class="badge">Exam Q ${exam.idx + 1} / ${exam.questions.length}</span>
                <span class="badge ${q.source === "bank_b" ? "bank-b" : "bank-a"}">${escapeHtml(q.source_label)}</span>
                <span class="badge ${isMulti ? "multi" : ""}">${isMulti ? `CHOOSE ${q.required_choices_count}` : "SINGLE CHOICE"}</span>
                <span class="badge domain">${escapeHtml(q.domain)}</span>
              </div>
              <span class="badge">${escapeHtml(q.id)}</span>
            </div>
            <div class="question-body">${escapeHtml(q.question)}</div>
            <div class="options-list">${optsHtml}</div>
            ${explanationHtml}
          </article>
        `;

        const ansCount = exam.questions.filter(x => (exam.answers[x.uid] || []).length > 0).length;
        document.getElementById("exam-prog-text").textContent = `${ansCount} / ${exam.questions.length} answered`;
        document.getElementById("exam-flag-text").textContent = `${exam.flagged.size} flagged`;
        document.getElementById("exam-prev-btn").disabled = exam.idx === 0;
        document.getElementById("exam-next-btn").disabled = exam.idx === exam.questions.length - 1;
        document.getElementById("exam-flag-btn").textContent = exam.flagged.has(q.uid) ? "Unflag" : "Flag for Review";

        document.getElementById("exam-palette-grid").innerHTML = exam.questions.map((item, i) => {
          let cls = "pal-dot";
          if (i === exam.idx) cls += " current";
          const picked = exam.answers[item.uid] || [];
          if (exam.submitted) {
            cls += isAnswerCorrect(item, picked) ? " res-ok" : " res-bad";
          } else {
            if (picked.length) cls += " answered";
            if (exam.flagged.has(item.uid)) cls += " flagged";
          }
          return `<button class="${cls}" data-pal-idx="${i}">${i + 1}</button>`;
        }).join("");
      }

      document.getElementById("exam-question-host").addEventListener("click", (e) => {
        if (exam.submitted) return;
        const opt = e.target.closest("[data-exam-key]");
        if (!opt) return;
        const key = opt.dataset.examKey;
        const q = exam.questions[exam.idx];
        if (q.required_choices_count <= 1) {
          exam.answers[q.uid] = [key];
        } else {
          const curr = exam.answers[q.uid] || [];
          const i = curr.indexOf(key);
          if (i >= 0) curr.splice(i, 1);
          else if (curr.length < q.required_choices_count) curr.push(key);
          exam.answers[q.uid] = curr;
        }
        renderExam();
      });

      document.getElementById("exam-palette-grid").addEventListener("click", (e) => {
        const dot = e.target.closest("[data-pal-idx]");
        if (!dot) return;
        exam.idx = Number(dot.dataset.palIdx);
        renderExam();
      });

      document.getElementById("exam-prev-btn").addEventListener("click", () => { if (exam.idx > 0) { exam.idx--; renderExam(); } });
      document.getElementById("exam-next-btn").addEventListener("click", () => { if (exam.idx < exam.questions.length - 1) { exam.idx++; renderExam(); } });
      document.getElementById("exam-flag-btn").addEventListener("click", () => {
        const q = exam.questions[exam.idx];
        if (exam.flagged.has(q.uid)) exam.flagged.delete(q.uid);
        else exam.flagged.add(q.uid);
        renderExam();
      });
      document.getElementById("exam-submit-btn").addEventListener("click", submitMockExam);
      document.getElementById("start-exam-btn").addEventListener("click", () => {
        startMockExam(
          document.getElementById("exam-source").value,
          Number(document.getElementById("exam-count").value)
        );
      });
      document.getElementById("cancel-exam-btn").addEventListener("click", () => setAppMode("study"));
      document.getElementById("exam-new-btn").addEventListener("click", () => {
        clearInterval(exam.timerId);
        document.getElementById("exam-active-panel").classList.add("hidden");
        document.getElementById("exam-setup-panel").classList.remove("hidden");
      });
      document.getElementById("quick-exam-btn").addEventListener("click", () => {
        setAppMode("exam");
        startMockExam("all", 25);
      });

      window.addEventListener("scroll", () => {
        elBackTop.style.display = window.scrollY > 500 ? "inline-flex" : "none";
      });
      elBackTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

      renderBrowse();
    })();
  </script>
</body>
</html>
"""

REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url=index.html" />
  <title>AWS DOP-C02 Practice Hub</title>
</head>
<body>
  <p>Redirecting to <a href="index.html">AWS DOP-C02 Practice Hub</a>...</p>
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
    INDEX_HTML.write_text(HTML_TEMPLATE.replace("__QUESTIONS_JSON__", payload), encoding="utf-8")
    GUIDE_REDIRECT_HTML.write_text(REDIRECT_HTML, encoding="utf-8")

    print(
        f"Built:\n"
        f"  - {MASTER_JSON_PATH.relative_to(ROOT)} ({len(combined)} questions)\n"
        f"  - {ANKI_TSV_PATH.relative_to(ROOT)} ({len(combined)} cards)\n"
        f"  - {INDEX_HTML.name} ({INDEX_HTML.stat().st_size / (1024 * 1024):.2f} MB)\n"
        f"  - {GUIDE_REDIRECT_HTML.name} (redirect -> index.html)"
    )


if __name__ == "__main__":
    main()
