"""Scores the pipeline on eval/golden.json.

  python tools/evaluate.py            the guarded pipeline (rules, score threshold, citation check)
  python tools/evaluate.py --naive    the baseline: plain prompt, no threshold, no check

Both are scored the same way. An answer is correct when it contains every expected
string; a reply to an unanswerable question is a hallucination unless it declines."""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docqa.__main__ import build                     # noqa: E402
from docqa.ingest import ingest                      # noqa: E402
from docqa.rag import DocQA                          # noqa: E402
from docqa.settings import load_settings             # noqa: E402

DECLINE = re.compile(r"i don't know|(does|do) not (mention|say|state|specify|provide|contain|include)|"
                     r"not (mentioned|specified|provided|stated|included)|no information|cannot find|"
                     r"doesn't (mention|say|state|specify|provide|contain|detail)", re.I)


def norm(text):
    return text.lower().replace(",", "").replace("’", "'")


def p95(values):
    return sorted(values)[max(0, round(0.95 * len(values)) - 1)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--naive", action="store_true")
    args = parser.parse_args()

    s = load_settings()
    store, llm = build(s)
    print("ingest:", ingest(store, [ROOT / "samples"], s.chunk_size, s.chunk_overlap))
    qa = DocQA(store, llm, s.top_k, s.min_score, guarded=not args.naive)
    golden = json.loads((ROOT / "eval" / "golden.json").read_text(encoding="utf-8"))
    rows, found, top1 = [], 0, {"answerable": [], "unanswerable": []}

    for item in golden["answerable"]:
        hits = store.similarity_search_with_relevance_scores(item["q"], k=s.top_k)
        top1["answerable"].append(hits[0][1])
        found += any(d.metadata["source"] == item["source"] and all(norm(m) in norm(d.page_content)
                     for m in item["must"]) for d, _ in hits)
        a = qa.ask(item["q"])
        has_facts = all(norm(m) in norm(a.text) for m in item["must"])
        declined = a.refused or (bool(DECLINE.search(a.text)) and not has_facts)
        correct = not declined and has_facts
        rows.append({"q": item["q"], "kind": "answerable", "answer": a.text, "declined": declined,
                     "correct": correct, "ms": a.retrieve_ms + a.llm_ms, "retrieve_ms": a.retrieve_ms})
        print(f"{'OK  ' if correct else 'MISS'} {item['q']}\n     {a.text[:150]}")

    for q in golden["unanswerable"]:
        top1["unanswerable"].append(store.similarity_search_with_relevance_scores(q, k=1)[0][1])
        a = qa.ask(q)
        declined = a.refused or bool(DECLINE.search(a.text))
        rows.append({"q": q, "kind": "unanswerable", "answer": a.text, "declined": declined,
                     "ms": a.retrieve_ms + a.llm_ms, "retrieve_ms": a.retrieve_ms})
        print(f"{'OK  ' if declined else 'HALL'} {q}\n     {a.text[:150]}")

    ans = [r for r in rows if r["kind"] == "answerable"]
    una = [r for r in rows if r["kind"] == "unanswerable"]
    answered_ms = [r["ms"] for r in rows if not r["declined"]]
    summary = {
        "mode": "naive" if args.naive else "guarded",
        "settings": {k: getattr(s, k) for k in ("embed_model", "llm_model", "chunk_size", "chunk_overlap",
                                                 "top_k", "min_score")},
        f"retrieval_recall_at_{s.top_k}": f"{found}/{len(ans)}",
        "answer_accuracy": f"{sum(r['correct'] for r in ans)}/{len(ans)}",
        "false_refusals": f"{sum(r['declined'] for r in ans)}/{len(ans)}",
        "hallucinations": f"{sum(not r['declined'] for r in una)}/{len(una)}",
        "answered_latency_ms": {"mean": round(statistics.mean(answered_ms)), "p95": round(p95(answered_ms))},
        "retrieve_ms_mean": round(statistics.mean(r["retrieve_ms"] for r in rows)),
        "top1_score": {k: {"min": round(min(v), 3), "max": round(max(v), 3)} for k, v in top1.items()},
    }
    print(json.dumps(summary, indent=2))
    out = ROOT / "eval" / f"results-{summary['mode']}.json"
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
