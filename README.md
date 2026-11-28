# AWS Certified DevOps Engineer – Professional (DOP-C02) Practice Question Bank

A free, open, community-driven **839-question DOP-C02 study bank, interactive web quiz, PowerShell CLI practice runner, and Anki flashcard deck** curated and maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)**.

> Built for AWS DevOps learners and community contributors who want structured, offline-ready practice materials and clean JSON datasets to build study apps, CLI tools, or flashcards.

---

## What's Inside

| Resource | Count / Size | Description |
|---|---|---|
| **[DOP-C02_Study_Guide.html](DOP-C02_Study_Guide.html)** | **839 questions** | Single-file offline web Study Guide & Interactive Quiz (Dark/Light mode, search, bookmarks, score tracker) |
| **[data/dop_c02_master_questions.json](data/dop_c02_master_questions.json)** | **839 questions** | Combined, unified JSON dataset (`Core Bank` + `Practice Sets 1–23`) |
| **[data/dop_c02_bank_a.json](data/dop_c02_bank_a.json)** | **410 questions** | Core scenario bank with peer notes & vote counts |
| **[data/dop_c02_bank_b.json](data/dop_c02_bank_b.json)** | **429 questions** | Practice Sets 1–23 with detailed reasoning & timestamped walkthrough links |
| **[data/dop_c02_anki_deck.tsv](data/dop_c02_anki_deck.tsv)** | **839 cards** | Ready-to-import Anki flashcard deck (`Front`, `Back`, `Tags`) |
| **[data/dop_c02_questions.txt](data/dop_c02_questions.txt)** | **410 questions** | Plain-text printable study reference |

---

## Repository Structure

```text
aws-dop-c02/
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── index.html                        # GitHub Pages entry redirect -> DOP-C02_Study_Guide.html
├── DOP-C02_Study_Guide.html          # Offline/Web interactive Study Guide & Quiz (839 Qs)
├── data/
│   ├── dop_c02_master_questions.json # Combined 839-question JSON bank
│   ├── dop_c02_bank_a.json           # Core question bank (410 Qs)
│   ├── dop_c02_bank_b.json           # Practice Sets 1–23 (429 Qs)
│   ├── dop_c02_anki_deck.tsv         # 839-card Anki import deck
│   └── dop_c02_questions.txt         # Plain-text question reference
└── scripts/
    ├── practice_quiz.ps1             # Interactive PowerShell CLI quiz runner
    ├── build_study_guide.py          # Rebuilds HTML Study Guide, Master JSON, and Anki TSV
    ├── validate_questions.py         # Validates JSON schema, IDs, options, and answers
    ├── merge_datasets.ps1            # Deduplicates & merges custom JSON banks
    ├── extract_practice_sets.py      # Extracts practice sets from local caption/OCR cache
    └── youtube_urls.txt              # Reference links for Practice Sets 1–23
```

---

## Quick Start for Learners

### 1. Interactive Web Study Guide (Recommended, Zero Setup)
Open **[DOP-C02_Study_Guide.html](DOP-C02_Study_Guide.html)** directly in any browser (or enable GitHub Pages on `main` to host via `index.html`).

- Switch between **Study Mode** (expandable answers/explanations) and **Quiz Mode** (clickable `A`–`G` options with instant feedback & live score)
- Filter by **Core Bank (410)**, **Practice Sets 1–23 (429)**, **Single/Multiple Choice**, **Practice Set #**, or **Bookmarked / Unanswered / Incorrect**
- Toggle **Dark / Light Mode** (`localStorage` persists bookmarks, quiz progress, and theme)

### 2. Terminal Practice Quiz (Windows PowerShell)
Run the interactive CLI quiz directly from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1
```

Or pass options directly:

```powershell
# Practice 20 questions sequentially from Practice Sets 1–23
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset bank_b -Mode sequential -Count 20

# Practice 15 random questions from the 839-question Master Bank
powershell -ExecutionPolicy Bypass -File .\scripts\practice_quiz.ps1 -Dataset master -Mode random -Count 15
```

### 3. Anki Flashcards
1. Open Anki and select **File → Import**.
2. Choose `data/dop_c02_anki_deck.tsv`.
3. Set separator to **Tab** and check **Allow HTML in fields**.

---

## Quick Start for Developers & Contributors

All build and validation scripts use **Python 3 standard library only** — no external `pip` dependencies required.

```bash
# 1. Validate all JSON question banks
python scripts/validate_questions.py

# 2. Rebuild Master JSON, Anki TSV (839 cards), and DOP-C02_Study_Guide.html
python scripts/build_study_guide.py
```

### JSON Question Schema

Each entry in `data/dop_c02_master_questions.json` follows a consistent structure you can plug directly into web apps, Discord/Slack bots, or mobile quiz tools:

```json
{
  "id": "DOP-C02-PS-Q001",
  "source": "bank_b",
  "source_label": "Practice Set 1",
  "set_number": 1,
  "topic": 1,
  "question_number": 1,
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

See [CONTRIBUTING.md](CONTRIBUTING.md) if you'd like to add questions, fix typos/explanations, or build tools on top of this bank.

---

## Community & License

Maintained by **[Thaamaraikannan (@thaamaraikannans)](https://github.com/thaamaraikannans)** for the AWS DevOps learning community.  
Released under the [MIT License](LICENSE).
