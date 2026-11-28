# AWS Certified DevOps Engineer – Professional (DOP-C02) Practice Hub

[![Live Study Hub](https://img.shields.io/badge/Live_Study_Hub-GitHub_Pages-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![Questions](https://img.shields.io/badge/Questions-839-2563EB?style=for-the-badge)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)](LICENSE)

A modern, community-driven **839-question AWS DOP-C02 Practice Hub, Timed Mock Exam Simulator, PowerShell CLI Quiz Runner, and Anki Flashcard Deck** curated and maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)**.

### Launch Online Now: **[https://thaamaraikannans.github.io/aws-dop-c02/](https://thaamaraikannans.github.io/aws-dop-c02/)**

---

## Features

- **3 Interactive Modes ([Live App](https://thaamaraikannans.github.io/aws-dop-c02/))**:
  - **Study Bank:** Filter across **839 questions** by bank (`Core Bank 410` / `Practice Sets 1–23`), **AWS Exam Domain**, **Question Type**, or **Bookmark/Accuracy status**, with instant keyword highlighting and structured Reasoning + Distractor Analysis + Exam Tips.
  - **Interactive Quiz:** Clickable `A`–`G` options with instant grading, multi-select checking, and persistent browser progress (`localStorage`).
  - **Timed Mock Exam Simulator:** Configure 10, 25, 50, or full **75-question (180-min)** timed exams with a live countdown timer, question navigator palette, flag-for-review, and domain-by-domain pass/fail breakdown.
- **Zero-Backend & 100% Offline Ready:** Works seamlessly both on GitHub Pages (`index.html`) and locally by opening `index.html` directly in any browser.
- **Export Weak List:** Download bookmarked and missed questions directly as JSON for focused revision.

---

## What's Inside

| Resource | Count | Description |
|---|---|---|
| **[Live Study Hub (`index.html`)](https://thaamaraikannans.github.io/aws-dop-c02/)** | **839 questions** | Interactive web app with Dark/Light mode, Mock Exam Simulator & Study Bank |
| **[data/dop_c02_master_questions.json](data/dop_c02_master_questions.json)** | **839 questions** | Unified, domain-tagged JSON dataset for developers & study apps |
| **[data/dop_c02_bank_a.json](data/dop_c02_bank_a.json)** | **410 questions** | Core scenario bank with peer discussion notes & vote counts |
| **[data/dop_c02_bank_b.json](data/dop_c02_bank_b.json)** | **429 questions** | Practice Sets 1–23 with reasoning, distractor elimination & walkthrough links |
| **[data/dop_c02_anki_deck.tsv](data/dop_c02_anki_deck.tsv)** | **839 cards** | Ready-to-import Anki flashcard deck (`Front`, `Back`, `Tags`) |
| **[data/dop_c02_questions.txt](data/dop_c02_questions.txt)** | **410 questions** | Plain-text printable study reference |

---

## Repository Structure

```text
aws-dop-c02/
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── index.html                        # Primary interactive Study Hub & Mock Exam web app
├── DOP-C02_Study_Guide.html          # Redirect -> index.html for backward compatibility
├── data/
│   ├── dop_c02_master_questions.json # Combined 839-question domain-tagged JSON bank
│   ├── dop_c02_bank_a.json           # Core question bank (410 Qs)
│   ├── dop_c02_bank_b.json           # Practice Sets 1–23 (429 Qs)
│   ├── dop_c02_anki_deck.tsv         # 839-card Anki import deck
│   └── dop_c02_questions.txt         # Plain-text question reference
└── scripts/
    ├── practice_quiz.ps1             # Interactive PowerShell CLI quiz runner
    ├── build_study_guide.py          # Rebuilds index.html, Master JSON, and Anki TSV
    ├── validate_questions.py         # Validates JSON schema, IDs, options, and answers
    ├── merge_datasets.ps1            # Deduplicates & merges custom JSON banks
    ├── extract_practice_sets.py      # Extracts practice sets from local caption/OCR cache
    └── youtube_urls.txt              # Reference links for Practice Sets 1–23
```

---

## Quick Start for Learners

### 1. Use Online or Offline in Browser
Visit **[https://thaamaraikannans.github.io/aws-dop-c02/](https://thaamaraikannans.github.io/aws-dop-c02/)** or clone the repo and open `index.html` locally.

### 2. Terminal Practice Quiz (Windows PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1
```
With parameters:
```powershell
# Practice 20 questions sequentially from Practice Sets 1–23
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset bank_b -Mode sequential -Count 20

# Practice 15 random questions from the 839-question Master Bank
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset master -Mode random -Count 15
```

### 3. Import Into Anki
1. Open Anki → **File → Import** → select `data/dop_c02_anki_deck.tsv`.
2. Choose **Tab** separator and enable **Allow HTML in fields**.

---

## Quick Start for Developers & Contributors

All build and validation scripts use **Python 3 standard library only** — zero external dependencies required:

```bash
# Validate all JSON question banks
python scripts/validate_questions.py

# Rebuild Master JSON, Anki TSV (839 cards), and index.html
python scripts/build_study_guide.py
```

### JSON Question Schema
```json
{
  "id": "DOP-C02-PS-Q001",
  "source": "bank_b",
  "source_label": "Practice Set 1",
  "set_number": 1,
  "topic": 1,
  "question_number": 1,
  "domain": "Observability & Logging",
  "exam": "AWS Certified DevOps Engineer - Professional (DOP-C02)",
  "type": "single_choice",
  "required_choices_count": 1,
  "question": "...",
  "options": { "A": "...", "B": "...", "C": "...", "D": "..." },
  "options_list": [{ "key": "A", "text": "..." }],
  "correct_answers": ["A"],
  "explanation": "...",
  "source_url": "https://..."
}
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to help expand explanations, fix typos, or add new questions.

---

## Community & License

Maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)** for the AWS DevOps learning community.  
Released under the [MIT License](LICENSE).
