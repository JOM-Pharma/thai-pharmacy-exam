# -*- coding: utf-8 -*-
"""Apply answer-key corrections that came out of a notes audit.

Each finding is only applied when its evidence quote really occurs in the note
file it names — that keeps hallucinated corrections out of the bank.

Usage:  python3 apply_fixes.py findings.json [--dry-run]

findings.json: [{"id": 123, "source": 1, "correct": "ค", "evidence_file": "บทที่ 3.MD",
                 "evidence_quote": "...", "confidence": "high"}, ...]
(source may be omitted; บทที่ 1 questions are all source 1 in this bank.)
"""
import json
import re
import sys

BASE = "."
BANK = "all_questions.json"
NOTES = "/home/jom/.hermes/cache/scratch/notes"


def norm(s):
    return re.sub(r"[\s\u00a0]+", " ", s or "").strip()


def main():
    dry = "--dry-run" in sys.argv
    path = sys.argv[1]
    findings = json.load(open(path, encoding="utf-8"))
    if isinstance(findings, dict):
        findings = findings.get("findings", [])
    bank = json.load(open(f"{BASE}/{BANK}", encoding="utf-8"))
    index = {}
    for q in bank:
        index.setdefault((q["source"], q["id"]), []).append(q)

    applied, rejected = [], []
    for f in findings:
        qid, correct = f.get("id"), (f.get("correct") or "").strip()
        src = f.get("source", 1)
        letters = [x.strip() for x in re.split(r"[,\s]+", correct) if x.strip()]
        candidates = index.get((src, qid), [])
        if not letters or not candidates:
            rejected.append((f, "no such question / empty answer"))
            continue
        q = candidates[0]
        letters = [L for L in letters if any(o.strip().startswith(L) for o in q["options"])]
        if not letters:
            rejected.append((f, "letters not in options"))
            continue
        note_path = f"{NOTES}/{f.get('evidence_file', '')}"
        try:
            note = norm(open(note_path, encoding="utf-8", errors="replace").read())
        except FileNotFoundError:
            rejected.append((f, "note file missing"))
            continue
        quote = norm(f.get("evidence_quote", ""))
        if len(quote) < 12 or quote not in note:
            rejected.append((f, "evidence quote not found verbatim"))
            continue
        old = q["answer"]
        q["answer"] = letters
        q["verified"] = True
        q["audit"] = {"was": old, "file": f.get("evidence_file"), "quote": f.get("evidence_quote")}
        applied.append((qid, old, letters, quote[:60]))

    print(f"applied {len(applied)} / rejected {len(rejected)}")
    for a in applied:
        print(f"  ✔ id={a[0]} {a[1]} -> {a[2]}  | {a[3]}")
    for r in rejected:
        print(f"  ✘ id={r[0].get('id')} rejected: {r[1]}")

    if dry or not applied:
        return
    json.dump(bank, open(f"{BASE}/{BANK}", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("bank updated")


if __name__ == "__main__":
    main()
