# -*- coding: utf-8 -*-
"""Clean the 3,501-question bank into a no-repeat-friendly round bank.

What it does
------------
1. Re-reads the printed answer key ("เฉลยข้อสอบ") from each source .txt and
   makes it authoritative for ชุด 2-5 (handles the book's repeated "315" number
   and multi-letter keys such as "358) ข,ง").
2. Recomputes a `verified` flag: only answers that come from a printed key are
   verified; ยชุด 1 has no printed key at all, so its answers stay unverified.
3. De-duplicates:
      a. identical stem + identical option set  -> one copy (prefer verified,
         then the copy with more options);
      b. identical *long* stem (>= MIN_STEM_CHARS) with different OCR variants
         of the options -> one copy (same preference). Short generic stems such
         as "ข้อใดกล่าวถูกต้อง" are kept, they are genuinely different questions.
4. Writes all_questions.v2.json.

Usage:  python3 build_rounds.py [--dry-run]
"""
import collections
import json
import re
import sys

BASE = "."
SRC = "all_questions.json"
OUT = "all_questions.v2.json"
MIN_STEM_CHARS = 25

# printed-key values that the OCR dropped or mangled (verified against the PDF)
KEY_OVERRIDES = {
    (4, 310): ["ค"],   # PDF ชุด 4: "309) ข.  310) ค."
}


def norm(s):
    return re.sub(r"[\s\u00a0]+", "", s or "")


def opt_text(q, letters):
    """Option text (without its letter prefix) for the given answer letters."""
    out = []
    for L in letters or []:
        for o in q["options"]:
            if re.match(r"\s*" + re.escape(L) + r"\s*[\.\)]", o):
                out.append(re.sub(r"^\s*[ก-จ]\s*[\.\)]\s*", "", o).strip())
    return out


def opt_sig(q):
    """Normalised option texts (letter prefixes stripped), order-independent."""
    texts = []
    for o in q["options"]:
        t = re.sub(r"^\s*[ก-จ]\s*[\.\)]\s*", "", o)
        texts.append(norm(t))
    return tuple(sorted(texts))


def parse_keys(path):
    """Printed answer key for one set -> {question no: [letters]}."""
    t = open(path, encoding="utf-8", errors="replace").read()
    i = t.rfind("เฉลยข้อสอบ")
    if i < 0:
        i = t.rfind("เฉลย")
    if i < 0:
        return {}
    seg = t[i:]
    raw = [(int(m.group(1)), [x.strip() for x in m.group(2).split(",")])
           for m in re.finditer(r"(\d{1,4})\s*\)\s*([ก-จ](?:\s*,\s*[ก-จ])*)", seg)]
    keys, last = {}, 0
    for idx, (num, letters) in enumerate(raw):
        if num < last:                       # page footer noise
            continue
        if num == last:                      # book repeats a number: "315) ง. 315) ค. 317)"
            nxt = raw[idx + 1][0] if idx + 1 < len(raw) else None
            if nxt == num + 2:
                keys[num + 1] = letters
                last = num + 1
            continue
        keys[num] = letters
        last = num
    return keys


def main():
    dry = "--dry-run" in sys.argv
    data = json.load(open(f"{BASE}/{SRC}", encoding="utf-8"))

    # ---- 1. printed keys become authoritative --------------------------------
    keys = {s: parse_keys(f"{BASE}/ตัวอย่างข้อสอบเล่มสีเขียว ชุดที่ {s}.txt") for s in (2, 3, 4, 5)}
    changed = 0
    for q in data:
        letters = keys.get(q["source"], {}).get(q["id"]) or KEY_OVERRIDES.get((q["source"], q["id"]))
        if letters and not q.get("audit"):
            # a notes-audit correction (q["audit"]) outranks the printed key: the
            # book does misprint answers, and the audit carries the evidence.
            valid = [L for L in letters if any(o.strip().startswith(L) for o in q["options"])]
            if valid and sorted(valid) != sorted(q["answer"]):
                q["answer"] = valid
                changed += 1
        # an answer is "verified" when a printed key backs it OR a notes audit
        # (apply_fixes.py, which stores the evidence under q["audit"]) did.
        q["verified"] = bool(q.get("audit")) or (bool(letters) and bool(q["answer"]))

    print(f"answers replaced from printed key : {changed}")
    print(f"verified={sum(1 for q in data if q['verified'])}  "
          f"unverified={sum(1 for q in data if not q['verified'])}  "
          f"no answer={sum(1 for q in data if not q['answer'])}")

    # ---- 2. de-duplicate -----------------------------------------------------
    def better(a, b):
        """True when a is the copy to keep over b."""
        ka = (a["verified"], len(a["options"]), len(a["question"]))
        kb = (b["verified"], len(b["options"]), len(b["question"]))
        return ka > kb

    exact = collections.defaultdict(list)
    for q in data:
        exact[(norm(q["question"]), opt_sig(q))].append(q)
    stage1 = []
    for grp in exact.values():
        keep = grp[0]
        for q in grp[1:]:
            if better(q, keep):
                keep = q
        stage1.append(keep)
    print(f"identical stem+options: {len(data)} -> {len(stage1)}")

    by_stem = collections.defaultdict(list)
    for q in stage1:
        by_stem[norm(q["question"])].append(q)
    stage2 = []
    merged_long = 0
    for stem, grp in by_stem.items():
        if len(grp) == 1 or len(stem) < MIN_STEM_CHARS:
            stage2.extend(grp)
            continue
        keep = grp[0]
        for q in grp[1:]:
            if better(q, keep):
                keep = q
        stage2.append(keep)
        merged_long += len(grp) - 1
    print(f"long-stem OCR variants merged  : {merged_long}")
    stage2.sort(key=lambda q: (q["source"], q["id"]))
    print(f"final bank size                : {len(stage2)}")

    dist = collections.Counter(q["source"] for q in stage2)
    print("per set:", dict(sorted(dist.items())))
    print("chapter:", dict(sorted(collections.Counter(q["chapter"] for q in stage2).items())))
    print("verified per set:", dict(sorted(collections.Counter(q["source"] for q in stage2 if q["verified"]).items())))

    if dry:
        return
    json.dump(stage2, open(f"{BASE}/{OUT}", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
