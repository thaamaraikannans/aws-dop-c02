# AWS Certified DevOps Engineer – Professional (DOP-C02) Practice Hub

[![Live App](https://img.shields.io/badge/Live_App-GitHub_Pages-F4511E?style=for-the-badge&logo=amazonaws&logoColor=white)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![Stack](https://img.shields.io/badge/React_19_+_TypeScript_+_Tailwind_4-07121C?style=for-the-badge&logo=react&logoColor=61DAFB)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![Questions](https://img.shields.io/badge/Questions-839-10B981?style=for-the-badge)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748B?style=for-the-badge)](LICENSE)

An open-source **React 19 + TypeScript + Vite + Tailwind CSS v4** exam preparation platform, timed mock exam simulator, domain readiness dashboard, PowerShell CLI quiz runner, and Anki flashcard bank for **AWS Certified DevOps Engineer – Professional (DOP-C02)** — curated and maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)**.

### Launch Live App: **[https://thaamaraikannans.github.io/aws-dop-c02/](https://thaamaraikannans.github.io/aws-dop-c02/)**

---

## Key Features

- **Study Bank (`839 Questions`):** Browse **410 Core Bank** scenarios and **429 Practice Set (Sets 1–23)** questions side-by-side with filters for **AWS Exam Domain**, **Practice Set (`S1`–`S23`)**, **Single/Multiple Choice**, and **Bookmark/Accuracy Status**. Press `/` to search and expand structured **Reasoning**, **Distractor Analysis**, and **Exam Tip** callouts.
- **Interactive Quiz Mode:** Clickable `A`–`G` options with instant grading, multi-select checking, live accuracy tracking, and **Focus View** (1-question-at-a-time study) or **List View** with persistent `localStorage` state.
- **Timed Mock Exam Simulator:** Configure `10 / 25 / 50 / 75` questions (up to full 180-minute exam pacing) with a live countdown timer, question navigator palette, **Flag for Review**, and a post-exam **Domain Breakdown** report against AWS's 75% benchmark.
- **Domain Readiness Analytics:** Track coverage and accuracy across every DOP-C02 domain and launch targeted quizzes on weak areas.
- **Sky / Ink Theme & Community Loop:** Switch between **Sky** and **Dark Ink** themes, export bookmarked/missed questions as JSON (**Export Weak List**), or report/improve any question directly via 1-click GitHub Issue links.

---

## Question Bank Coverage (`839` Scenarios)

| AWS Exam Domain | Questions |
|---|---:|
| Compute, Containers & Serverless | 264 |
| Security & Governance | 263 |
| CI/CD & Pipelines | 127 |
| IaC & Config Mgmt | 64 |
| Observability & Logging | 62 |
| Resilience & Multi-Region | 59 |
| **Total** | **839** |

### Datasets Included (`data/`)

| File | Count | Description |
|---|---:|---|
| [data/dop_c02_master_questions.json](data/dop_c02_master_questions.json) | 839 | Unified, domain-tagged JSON bank (served automatically to the React app) |
| [data/dop_c02_bank_a.json](data/dop_c02_bank_a.json) | 410 | Core scenario bank with peer discussion notes & vote counts |
| [data/dop_c02_bank_b.json](data/dop_c02_bank_b.json) | 429 | Practice Sets 1–23 with reasoning, distractor analysis & walkthrough links |
| [data/dop_c02_anki_deck.tsv](data/dop_c02_anki_deck.tsv) | 839 | Ready-to-import Anki flashcard deck (`Front`, `Back`, `Tags`) |
| [data/dop_c02_questions.txt](data/dop_c02_questions.txt) | 410 | Plain-text printable study reference |

---

## Repository Structure

```text
aws-dop-c02/
├── .github/workflows/deploy.yml      # GitHub Actions build & deploy to GitHub Pages
├── src/
│   ├── components/
│   │   ├── Navbar.tsx                # Mode switcher (Study/Quiz/Mock Exam/Analytics), export & theme
│   │   ├── DashboardHero.tsx         # Mode-aware header, live KPI stats & quick 25-Q exam CTA
│   │   ├── FilterSidebar.tsx         # Question Banks, AWS Domains, Practice Sets S1–S23
│   │   ├── QuestionCard.tsx          # Interactive options (A–G), votes, structured explanations
│   │   ├── MockExamSimulator.tsx     # Timed exam engine, navigator palette & domain score report
│   │   └── AnalyticsView.tsx         # Domain readiness & coverage breakdown
│   ├── hooks/usePersistentState.ts   # Typed localStorage persistence
│   ├── types/question.ts             # TypeScript schema definitions
│   ├── utils/questionUtils.ts        # Grading, explanation parser, domain stats & GitHub issue helper
│   ├── App.tsx                       # Main app state, search, Focus/List View & pagination
│   ├── index.css                     # Tailwind CSS v4 + Sky/Ink/Orange editorial theme tokens
│   ├── main.tsx
│   └── vite-env.d.ts
├── data/
│   ├── dop_c02_master_questions.json # Combined 839-question domain-tagged JSON bank
│   ├── dop_c02_bank_a.json           # Core question bank (410 Qs)
│   ├── dop_c02_bank_b.json           # Practice Sets 1–23 (429 Qs)
│   ├── dop_c02_anki_deck.tsv         # 839-card Anki import deck
│   └── dop_c02_questions.txt         # Plain-text question reference
├── scripts/
│   ├── practice_quiz.ps1             # Interactive PowerShell CLI quiz runner
│   ├── build_study_guide.py          # Rebuilds Master JSON & Anki TSV from source banks
│   ├── validate_questions.py         # Validates JSON schema, IDs, options & answers
│   ├── merge_datasets.ps1            # Deduplicates & merges custom JSON banks
│   ├── extract_practice_sets.py      # Extracts practice sets from local caption/OCR cache
│   └── youtube_urls.txt              # Reference links for Practice Sets 1–23
├── index.html                        # Vite entry + Barlow Condensed & Archivo fonts
├── package.json
├── package-lock.json
├── tsconfig.json
├── tsconfig.app.json
├── vite.config.ts                    # Serves/bundles data/dop_c02_master_questions.json cleanly
├── CONTRIBUTING.md
└── LICENSE
```

---

## Quick Start for Learners

### 1. Web App (Online)
Open **[https://thaamaraikannans.github.io/aws-dop-c02/](https://thaamaraikannans.github.io/aws-dop-c02/)**.

### 2. Terminal Practice Quiz (Windows PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset master -Mode random -Count 15
```
Available `-Dataset` values: `master` (`839`), `bank_a` (`410`), `bank_b` (`429`).

### 3. Anki Flashcards
Import `data/dop_c02_anki_deck.tsv` into Anki (`File → Import`, **Tab** separator, **Allow HTML in fields** enabled).

---

## Quick Start for Developers & Contributors

### Run the React App Locally
**Prerequisites:** Node.js 20+ (tested on Node 22 / 26)

```bash
git clone https://github.com/thaamaraikannans/aws-dop-c02.git
cd aws-dop-c02
npm install
npm run dev
```

Build for production:

```bash
npm run build
```

> **GitHub Pages Deployment:** Pushing to `main` automatically runs `.github/workflows/deploy.yml` and publishes `dist/`. In GitHub **Settings → Pages → Build and deployment → Source**, ensure **GitHub Actions** is selected.

### Validate & Rebuild Question Data (Python 3 Stdlib Only)
```bash
# Validate all JSON question banks (zero external pip dependencies)
python scripts/validate_questions.py

# Rebuild data/dop_c02_master_questions.json & data/dop_c02_anki_deck.tsv (839 items)
python scripts/build_study_guide.py
```

### JSON Question Schema
Developers building custom apps, bots, or flashcards can consume `data/dop_c02_master_questions.json` directly:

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

See [CONTRIBUTING.md](CONTRIBUTING.md) to fix typos, expand explanations, or submit new features.

---

## License

Maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)** under the [MIT License](LICENSE).
