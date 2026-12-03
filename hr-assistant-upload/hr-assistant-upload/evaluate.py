"""
Measure the assistant on your own question set.

  python evaluate.py --retrieval-only   # no model calls: is the right section found? what scores?
  python evaluate.py                    # full run with the model (one call per question at most)

Scoring copies the hidden-test rules: each question 1.67 points, 60% for the fact and
40% for the section; a made-up answer to a question the handbook doesn't cover loses 0.56.
"""

import argparse
import json
import re

import solution

POINTS = 50 / 30  # 1.67 per question, as in the brief


def norm(text: str) -> str:
    return re.sub(r"(?<=\d),(?=\d)", "", text.lower())


def score_one(q: dict, out: dict) -> tuple[float, str]:
    said_ask_hr = out["answer"] == solution.ASK_HR
    if q.get("ask_hr"):
        return (POINTS, "ok") if said_ask_hr else (-0.56, "MADE UP")
    if said_ask_hr:
        return 0.0, "refused"
    fact_ok = all(norm(f) in norm(out["answer"]) for f in q["facts"])
    cited = {s.strip() for s in (out["section"] or "").split(",")}
    section_ok = set(q["sections"]) <= cited
    pts = POINTS * (0.6 * fact_ok + 0.4 * section_ok)
    status = "ok" if fact_ok and section_ok else ("wrong fact" if not fact_ok else "wrong section")
    return pts, status


def retrieval_report(questions: list[dict]) -> None:
    sections, index = solution.load_index(solution.CONFIG["handbook_path"])
    k = solution.CONFIG["top_k"]
    print(f"{'id':>3} {'kind':<12} {'top score':>9}  found?  question")
    for q in questions:
        hits = solution.retrieve(solution.clean_question(q["question"]), sections, index, k)
        top = hits[0][1] if hits else 0.0
        ids = [s.id for s, _ in hits]
        found = "n/a" if q.get("ask_hr") else ("yes" if set(q["sections"]) <= set(ids) else "NO")
        print(f"{q['id']:>3} {q['kind']:<12} {top:>9.2f}  {found:<6}  {q['question'][:60]}")
    print(f"\nCurrent MIN_BM25_SCORE = {solution.CONFIG['min_score']}. "
          "Pick a value below the covered questions' scores and above the not-covered ones where you can.")


def full_report(questions: list[dict]) -> None:
    total, rows = 0.0, []
    for q in questions:
        out = solution.answer(q["question"])
        pts, status = score_one(q, out)
        total += pts
        rows.append((q["id"], q["kind"], status, out["section"], out["answer"][:70]))
    for r in rows:
        print(f"{r[0]:>3} {r[1]:<12} {r[2]:<14} {str(r[3]):<10} {r[4]}")
    max_pts = POINTS * len(questions)
    print(f"\nScore: {total:.1f} / {max_pts:.1f} ({100 * total / max_pts:.0f}%)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--retrieval-only", action="store_true")
    parser.add_argument("--questions", default="data/questions.json")
    args = parser.parse_args()
    qs = json.load(open(args.questions, encoding="utf-8"))
    retrieval_report(qs) if args.retrieval_only else full_report(qs)
