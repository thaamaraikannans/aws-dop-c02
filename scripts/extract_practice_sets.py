"""Parse DOP-C02 practice questions from downloaded YouTube captions into quiz JSON."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "youtube_cache"
OUTPUT_JSON = ROOT / "data" / "dop_c02_bank_b.json"
WBG_OCR_PATH = CACHE_DIR / "wbg_ocr.json"

QUESTION_SPLIT_RE = re.compile(
    r"(?:^|[.?!]\s*|(?:Next,?\s*|Here comes\s*|Next up is\s*|Now for\s*|continue with\s*))"
    r"Question\s+(?:number\s+)?(\d+)\b",
    re.IGNORECASE,
)

# Case-sensitive on option letters [A-G] so lowercase "a" ("choose a ...") never matches!
ANSWER_REVEAL_RE = re.compile(
    r"(?:"
    r"(?i:Go with)|"
    r"(?i:The answer here is)|"
    r"(?i:In this case,\s*choose)|"
    r"(?i:The best choice is)|"
    r"(?i:The right response is)|"
    r"(?i:The right answer is)|"
    r"(?i:The correct (?:answer|choice|option|selections?)s? (?:is|are))|"
    r"(?i:The required selections? (?:is|are))|"
    r"(?i:The answers? that work here (?:is|are))|"
    r"(?i:Here,\s*(?:the best|you should|choose|go with))|"
    r"(?i:You should (?:go with|choose|select))|"
    r"(?i:Let's go with)|"
    r"(?:^|[.?!]\s*)(?i:Choose|Select|Opt for|Pick)"
    r")\s+(?:(?:Options?|Choices?)\s+)?[A-G](?=[.,:\s]|$)"
)

EXPLANATION_START_RE = re.compile(
    r"(?:"
    r"\.\.(?:\s|$)|"
    r"(?:^|[.?!]\s+)(?:"
    r"(?i:This works because)|"
    r"(?i:Let's look at the reasoning)|"
    r"(?i:The main reason is)|"
    r"(?i:This is the best choice because)|"
    r"(?i:This is correct because)|"
    r"(?i:Why this is correct)|"
    r"(?i:Here's why)|"
    r"(?i:Here is why)|"
    r"(?i:Now let's rule out)|"
    r"(?i:Let's quickly check)|"
    r"(?i:The remaining options)|"
    r"(?i:The other choices)|"
    r"[A-G]\s+(?:creates|authorizes|gives|grants|provides|ensures|allows|configures|routes|uses|is|works)\b"
    r"))"
)

INTRO_NOISE_RE = re.compile(
    r"^(?:[,.\s]+|"
    r"(?i:let's go|let us go|let's begin|"
    r"this one focuses on [^.]*\.|"
    r"this question takes us into [^.]*\.|"
    r"we're moving on to [^.]*\.|"
    r"we're working with [^.]*\.|"
    r"the focus now shifts to [^.]*\.|"
    r"this is a harder question[^.]*\.|"
    r"this is marked as [^.]*\.|"
    r"next,\s*let's move into [^.]*\.|"
    r"let's move into [^.]*\.|"
    r"let's start with the scenario\.?|"
    r"here's the scenario\.?|"
    r"here's what is happening\.?|"
    r"consider this situation\.?|"
    r"scenario\.?))"
)

OPTIONS_LEADIN_RE = re.compile(
    r"(?:\s+(?:Identify all valid responses\.?|More than one answer may be correct\.?|"
    r"Let's compare the available options\.?|Review the options\.?|"
    r"Choose every option that satisfies the requirement\.?|"
    r"Select all answers that apply\.?|Options\.?|Choices\.?))+\s*$",
    re.IGNORECASE,
)


def parse_timestamp(ts: str) -> float:
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def load_vtt_cues(vtt_path: Path) -> List[Tuple[float, str]]:
    text = vtt_path.read_text(encoding="utf-8")
    cues: List[Tuple[float, str]] = []
    for block in re.split(r"\r?\n\r?\n+", text):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        ts_line = next((line for line in lines if "-->" in line), None)
        if not ts_line:
            continue
        start_str = ts_line.split("-->")[0].strip().split()[0]
        start_sec = parse_timestamp(start_str)
        cue_text = " ".join(
            line
            for line in lines
            if "-->" not in line
            and not line.startswith("WEBVTT")
            and not line.startswith("Kind:")
            and not line.startswith("Language:")
        )
        if cue_text:
            cues.append((start_sec, cue_text))
    return cues


def strip_intro_noise(text: str) -> str:
    cleaned = text.strip()
    while True:
        updated = INTRO_NOISE_RE.sub("", cleaned).strip()
        if updated == cleaned:
            break
        cleaned = updated
    return cleaned


def detect_required_choices(question_text: str) -> int:
    m = re.search(r"Choose\s+(two|three|four|five|\d+)", question_text, re.IGNORECASE)
    if not m:
        return 1
    word = m.group(1).lower()
    mapping = {"two": 2, "three": 3, "four": 4, "five": 5}
    return mapping.get(word, int(word) if word.isdigit() else 1)


def extract_options(pre_answer: str) -> Tuple[str, Dict[str, str]]:
    """Split pre_answer into question stem and ordered options A..G."""
    marker_pat = re.compile(
        r"(?:^|(?<=[\s.?!]))(?:(Option|Choice)\s+([A-G])(?:\.|(?=\s+is\b))|([A-G])\.)(?=\s|$)"
    )

    candidates = []
    for m in marker_pat.finditer(pre_answer):
        letter = m.group(2) or m.group(3)
        is_explicit = m.group(1) is not None
        candidates.append((m.start(), m.end(), letter, is_explicit))

    best_seq: List[Tuple[int, int, str, bool]] = []
    expected_letters = ["A", "B", "C", "D", "E", "F", "G"]

    for i, cand in enumerate(candidates):
        if cand[2] != "A":
            continue
        seq = [cand]
        next_idx = 1
        for j in range(i + 1, len(candidates)):
            if next_idx < len(expected_letters) and candidates[j][2] == expected_letters[next_idx]:
                if candidates[j][0] - seq[-1][1] >= 8:
                    seq.append(candidates[j])
                    next_idx += 1
        if len(seq) >= 4 and len(seq) > len(best_seq):
            best_seq = seq

    if not best_seq:
        return pre_answer.strip(), {}

    stem = pre_answer[: best_seq[0][0]].strip()
    stem = OPTIONS_LEADIN_RE.sub("", stem).strip()
    stem = strip_intro_noise(stem)

    options: Dict[str, str] = {}
    for idx, (start, end, letter, _) in enumerate(best_seq):
        opt_end = best_seq[idx + 1][0] if idx + 1 < len(best_seq) else len(pre_answer)
        opt_text = pre_answer[end:opt_end].strip()
        if pre_answer[start:end].endswith(letter) and opt_text.lower().startswith("is "):
            opt_text = opt_text[3:].strip()
        opt_text = re.sub(r"\s+", " ", opt_text).strip()
        options[letter] = opt_text

    return stem, options


def extract_answer_and_explanation(
    answer_segment: str, expected_count: int, valid_letters: List[str]
) -> Tuple[List[str], str]:
    """Extract correct answer letters and clean explanation from post-options text."""
    exp_match = EXPLANATION_START_RE.search(answer_segment)
    if exp_match:
        ans_zone = answer_segment[: exp_match.start()]
        exp_text = answer_segment[exp_match.start() :].lstrip(". ").strip()
    else:
        ans_zone = answer_segment[:600]
        exp_text = answer_segment

    found: List[str] = []
    for m in re.finditer(r"\b(?:Option|Choice)\s+([A-G])\b", ans_zone):
        letter = m.group(1)
        if letter in valid_letters and letter not in found:
            found.append(letter)

    if len(found) < expected_count:
        for m in re.finditer(r"\b([A-G])\b", ans_zone[:220]):
            letter = m.group(1)
            if letter in valid_letters and letter not in found:
                found.append(letter)

    correct = sorted(found[:expected_count])
    exp_text = re.sub(r"\s+", " ", exp_text).strip()
    return correct, exp_text


def build_sources() -> List[Tuple[int, str, Path]]:
    sources: List[Tuple[int, str, Path]] = []
    for info_path in sorted(CACHE_DIR.glob("*.info.json")):
        info = json.loads(info_path.read_text(encoding="utf-8"))
        vid = info["id"]
        title = info.get("title", "")
        m = re.search(r"Set\s+(\d+)", title, re.IGNORECASE)
        set_num = int(m.group(1)) if m else 0
        if vid == "WBrgCaHSzKk":
            # Uploader attached Set 18 en-US captions onto NTq2VPAP894
            vtt_path = CACHE_DIR / "00_NTq2VPAP894.en-US.vtt"
        else:
            vtt_path = CACHE_DIR / f"00_{vid}.en-eEY6OEpapPo.vtt"
            if not vtt_path.exists():
                vtt_path = CACHE_DIR / f"00_{vid}.en-US.vtt"
        sources.append((set_num, vid, vtt_path))
    sources.sort(key=lambda item: item[0])
    return sources


def main() -> None:
    sources = build_sources()
    all_questions = []
    issues = []

    for set_num, vid, vtt_path in sources:
        cues = load_vtt_cues(vtt_path)
        full_text = ""
        offsets: List[Tuple[int, float]] = []
        for start_s, cue_text in cues:
            char_idx = len(full_text)
            full_text += ("" if not full_text else " ") + cue_text
            offsets.append((char_idx, start_s))

        matches = list(QUESTION_SPLIT_RE.finditer(full_text))
        for idx, m in enumerate(matches):
            qnum = int(m.group(1))
            end_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(full_text)
            block = full_text[m.end() : end_pos].strip()

            t_sec = 0
            for off, cs in offsets:
                if off <= m.start():
                    t_sec = int(cs)
                else:
                    break

            # Use the answer reveal match that occurs after at least the first third of the block
            ans_matches = [am for am in ANSWER_REVEAL_RE.finditer(block) if am.start() > len(block) * 0.2]
            ans_match = ans_matches[0] if ans_matches else ANSWER_REVEAL_RE.search(block)
            if not ans_match:
                issues.append(f"Q{qnum} ({vid}): no answer reveal found")
                pre_answer = block
                post_answer = ""
            else:
                pre_answer = block[: ans_match.start()].strip()
                post_answer = block[ans_match.start() :].strip()

            question_stem, options = extract_options(pre_answer)
            req_count = detect_required_choices(question_stem)
            correct_answers, explanation = extract_answer_and_explanation(
                post_answer, req_count, list(options.keys())
            )

            if not question_stem:
                issues.append(f"Q{qnum} ({vid}): empty question stem")
            if len(options) < 4:
                issues.append(f"Q{qnum} ({vid}): only {len(options)} options")
            if len(correct_answers) != req_count:
                issues.append(
                    f"Q{qnum} ({vid}): expected {req_count} answers, got {correct_answers}"
                )
            if not explanation:
                issues.append(f"Q{qnum} ({vid}): empty explanation")

            options_list = [{"key": k, "text": v} for k, v in options.items()]
            q_type = "multiple_choice" if req_count > 1 else "single_choice"

            all_questions.append(
                {
                    "id": f"YT-DOP-C02-Q{qnum:03d}",
                    "topic": set_num,
                    "question_number": qnum,
                    "set_number": set_num,
                    "exam": "AWS Certified DevOps Engineer - Professional (DOP-C02)",
                    "type": q_type,
                    "required_choices_count": req_count,
                    "question": question_stem,
                    "options": options,
                    "options_list": options_list,
                    "correct_answers": correct_answers,
                    "explanation": explanation,
                    "source_url": f"https://www.youtube.com/watch?v={vid}&t={t_sec}s",
                }
            )

    all_questions.sort(key=lambda q: q["question_number"])

    if WBG_OCR_PATH.exists():
        ocr = json.loads(WBG_OCR_PATH.read_text(encoding="utf-8-sig"))
        ocr_mismatches = []
        by_num = {q["question_number"]: q for q in all_questions}
        for i in range(1, 19):
            qnum = 319 + i
            at = ocr.get(f"q{i:02d}_answer.png", "")
            m = re.search(r"CORRECT ANSWER\s*(.*?)\s*WHY THIS IS CORRECT", at, re.DOTALL)
            if m and qnum in by_num:
                ocr_letters = sorted(set(re.findall(r"(?:^|\n)([A-G])\.\s", m.group(1))))
                if ocr_letters and ocr_letters != by_num[qnum]["correct_answers"]:
                    ocr_mismatches.append((qnum, by_num[qnum]["correct_answers"], ocr_letters))
        print(f"OCR cross-check (Q320-337) mismatches: {len(ocr_mismatches)} {ocr_mismatches}")

    OUTPUT_JSON.write_text(
        json.dumps(all_questions, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(all_questions)} questions to {OUTPUT_JSON}")
    print(f"Issues ({len(issues)}):")
    for iss in issues[:30]:
        print(" ", iss)


if __name__ == "__main__":
    main()
