# AWS Certified DevOps Engineer – Professional (DOP-C02) Practice Hub

[![Live App](https://img.shields.io/badge/Live_App-GitHub_Pages-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![Stack](https://img.shields.io/badge/React_19_+_TypeScript_+_Tailwind-2563EB?style=for-the-badge&logo=react&logoColor=white)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![Questions](https://img.shields.io/badge/Questions-839-10B981?style=for-the-badge)](https://thaamaraikannans.github.io/aws-dop-c02/)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748B?style=for-the-badge)](LICENSE)

A modern, open-source **React + TypeScript + Vite + Tailwind CSS** exam preparation platform, timed mock exam simulator, domain readiness dashboard, PowerShell CLI quiz runner, and Anki flashcard bank for **AWS DOP-C02** — curated and maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)**.

### Launch Live App: **[https://thaamaraikannans.github.io/aws-dop-c02/](https://thaamaraikannans.github.io/aws-dop-c02/)**

---

## Key Features

- **Study Bank (`839 Questions`):** Filter across **Core Bank (410)** and **Practice Sets 1–23 (429)** by **AWS Exam Domain**, **Set (`S1`–`S23`)**, **Question Type**, or **Bookmark/Accuracy Status**, with `/` shortcut search and structured **Reasoning**, **Distractor Analysis**, and **Exam Tip** callouts.
- **Interactive Quiz Mode:** Clickable `A`–`G` options with instant grading, multi-select checking, and persistent browser progress (`localStorage`).
- **Timed Mock Exam Simulator:** Configure `10 / 25 / 50 / 75` questions (up to full 180-minute exam length) with a countdown timer, question navigator palette, flag-for-review, and post-exam domain breakdown report.
- **Domain Readiness Analytics:** Track coverage and accuracy per AWS DOP-C02 domain against the 75% passing benchmark, and jump straight into weak areas.
- **Community Feedback Loop:** Every question includes a 1-click **Report / Discuss on GitHub** button and JSON **Export Weak List**.

---

## Repository Structure

```text
aws-dop-c02/
├── .github/workflows/deploy.yml      # GitHub Actions build & deploy to GitHub Pages
├── src/
│   ├── components/
│   │   ├── Navbar.tsx                # Mode switcher, weak-list export, theme toggle
│   │   ├── DashboardHero.tsx         # Live KPI progress, accuracy & quick exam CTA
│   │   ├── FilterSidebar.tsx         # Banks, AWS domains, Practice Sets S1–S23
│   │   ├── QuestionCard.tsx          # Interactive options, votes, structured explanations
│   │   ├── MockExamSimulator.tsx     # Timed exam engine + palette + domain report
│   │   └── AnalyticsView.tsx         # Domain readiness & coverage breakdown
│   ├── hooks/usePersistentState.ts   # Typed localStorage persistence
│   ├── types/question.ts             # TypeScript schema definitions
│   ├── utils/questionUtils.ts        # Grading, explanation parser, domain stats
│   ├── App.tsx
│   └── main.tsx
├── data/
│   ├── dop_c02_master_questions.json # Combined 839-question domain-tagged JSON bank
│   ├── dop_c02_bank_a.json           # Core question bank (410 Qs)
│   ├── dop_c02_bank_b.json           # Practice Sets 1–23 (429 Qs)
│   ├── dop_c02_anki_deck.tsv         # 839-card Anki import deck
│   └── dop_c02_questions.txt         # Plain-text printable reference
├── scripts/
│   ├── practice_quiz.ps1             # Interactive PowerShell CLI quiz runner
│   ├── build_study_guide.py          # Rebuilds Master JSON & Anki TSV from source banks
│   ├── validate_questions.py         # Validates JSON schema, IDs, options & answers
│   ├── merge_datasets.ps1            # Deduplicates & merges custom JSON banks
│   ├── extract_practice_sets.py      # Extracts practice sets from local caption/OCR cache
│   └── youtube_urls.txt              # Reference links for Practice Sets 1–23
├── package.json
├── vite.config.ts
└── tsconfig.json
```

---

## Local Development (React + Vite)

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

> **GitHub Pages Deployment:** Push to `main` triggers `.github/workflows/deploy.yml` automatically. Ensure **Settings → Pages → Build and deployment → Source** is set to **GitHub Actions**.

---

## CLI Quiz & Anki Deck

### PowerShell CLI Quiz
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset master -Mode random -Count 15
```

### Anki Flashcards
Import `data/dop_c02_anki_deck.tsv` into Anki (`File → Import`, **Tab** separated, **Allow HTML in fields**).

---

## Data Validation & Building

```bash
# Validate all JSON question banks (Python 3 stdlib only)
python scripts/validate_questions.py

# Rebuild Master JSON & Anki TSV (839 cards)
python scripts/build_study_guide.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute questions, improve explanations, or add UI features.

---

## License

Maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)** under the [MIT License](LICENSE).
