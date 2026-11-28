"""Validate DOP-C02 JSON question bank files for schema consistency and completeness.

Maintained by Thaamaraikannan (@thaamaraikannans) - AWS DOP-C02 Community Question Bank.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REQUIRED_KEYS = {
    "id",
    "question_number",
    "exam",
    "type",
    "required_choices_count",
    "question",
    "options_list",
    "correct_answers",
}


def validate_file(path: Path, allow_missing_answers: int = 0) -> List[str]:
    errors: List[str] = []
    if not path.exists():
        return [f"Missing file: {path}"]

    try:
        items: List[Dict[str, Any]] = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return [f"{path.name}: invalid JSON ({exc})"]

    if not isinstance(items, list) or not items:
        return [f"{path.name}: expected non-empty JSON array"]

    seen_ids = set()
    missing_ans_count = 0

    for idx, q in enumerate(items, 1):
        missing = REQUIRED_KEYS - set(q.keys())
        if missing:
            errors.append(f"{path.name}[{idx}]: missing keys {sorted(missing)}")
            continue

        qid = q["id"]
        if qid in seen_ids:
            errors.append(f"{path.name}[{idx}]: duplicate id {qid}")
        seen_ids.add(qid)

        if not str(q["question"]).strip():
            errors.append(f"{path.name} ({qid}): empty question text")

        opts = q.get("options_list") or []
        if len(opts) < 2:
            errors.append(f"{path.name} ({qid}): fewer than 2 options")
        opt_keys = {o.get("key") for o in opts}

        ans = q.get("correct_answers") or []
        if not ans:
            missing_ans_count += 1
        else:
            bad_keys = [a for a in ans if a not in opt_keys]
            if bad_keys:
                errors.append(f"{path.name} ({qid}): answers {bad_keys} not in options {sorted(opt_keys)}")

    if missing_ans_count > allow_missing_answers:
        errors.append(
            f"{path.name}: {missing_ans_count} questions have empty correct_answers "
            f"(allowed: {allow_missing_answers})"
        )

    print(f"Checked {path.name}: {len(items)} questions (unanswered={missing_ans_count})")
    return errors


def main() -> int:
    targets = [
        (DATA_DIR / "dop_c02_bank_a.json", 2),
        (DATA_DIR / "dop_c02_bank_b.json", 0),
        (DATA_DIR / "dop_c02_master_questions.json", 2),
    ]
    all_errors: List[str] = []
    for path, allowed in targets:
        all_errors.extend(validate_file(path, allow_missing_answers=allowed))

    if all_errors:
        print("\nValidation failed:")
        for err in all_errors[:30]:
            print(f"  - {err}")
        return 1

    print("\nAll question banks passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
