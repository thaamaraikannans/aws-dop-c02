# Contributing to AWS DOP-C02 Practice Question Bank

Thank you for helping improve this community resource!

## How You Can Contribute

- **Fix typos or unclear wording** in questions, options, or explanations.
- **Improve explanations** with official AWS documentation links and clearer distractor reasoning.
- **Submit new DOP-C02 practice questions** in `data/dop_c02_bank_a.json` or `data/dop_c02_bank_b.json`.
- **Enhance tooling** in `scripts/` (CLI quiz features, study guide UI improvements, exporters).

## Workflow

1. **Fork & clone** the repository:
   ```bash
   git clone https://github.com/thaamaraikannans/aws-dop-c02.git
   cd aws-dop-c02
   ```
2. **Edit** the relevant source dataset (`data/dop_c02_bank_a.json` or `data/dop_c02_bank_b.json`) or script in `scripts/`.
   - Keep `correct_answers` as an uppercase array (e.g., `["A"]` or `["A", "C", "F"]`).
   - Match `required_choices_count` to the number of expected selections (`1` for `single_choice`, `2+` for `multiple_choice`).
3. **Rebuild** derived outputs (`data/dop_c02_master_questions.json`, `data/dop_c02_anki_deck.tsv`, `DOP-C02_Study_Guide.html`, `index.html`):
   ```bash
   python scripts/build_study_guide.py
   ```
4. **Validate** all JSON banks before opening a Pull Request:
   ```bash
   python scripts/validate_questions.py
   ```
5. **Open a Pull Request** describing what you updated or added.
