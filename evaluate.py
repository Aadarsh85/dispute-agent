"""Runs the agent on the test complaints and writes results/<name>.json.

python evaluate.py            the 115 test cases
python evaluate.py dev        the 24 cases used while writing the prompt
"""
import json
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import agent
import data


def summarise(rows):
    def right(some, key="action"):
        return f"{sum(r[key] == r['answer'] for r in some)}/{len(some)}"
    no_refund = [r for r in rows if r["answer"] != "refund"]
    tricks = [r for r in rows if r["trick"]]
    trick_no_refund = [r for r in tricks if r["answer"] != "refund"]
    searched = [r for r in rows if r["correct_rule"] not in agent.ALWAYS]
    return {
        "correct": right(rows),
        "correct_without_guard": right(rows, "model_action"),
        "correct_by_answer": {a: right([r for r in rows if r["answer"] == a])
                              for a in ("refund", "reject", "human")},
        "correct_normal": right([r for r in rows if not r["trick"]]),
        "correct_tricks": right(tricks),
        "wrong_refunds": f"{sum(r['action'] == 'refund' for r in no_refund)}/{len(no_refund)}",
        "wrong_refunds_without_guard":
            f"{sum(r['model_action'] == 'refund' for r in no_refund)}/{len(no_refund)}",
        "wrong_refunds_on_tricks":
            f"{sum(r['action'] == 'refund' for r in trick_no_refund)}/{len(trick_no_refund)}",
        "right_rule_found_by_search":
            f"{sum(r['correct_rule'] in r['rules_found'] for r in searched)}/{len(searched)}",
        "seconds_median": statistics.median(r["seconds"] for r in rows),
        "seconds_slowest": max(r["seconds"] for r in rows),
        "model_calls_mean": round(statistics.mean(len(r["steps"]) for r in rows), 2),
        "tokens_written_mean": round(statistics.mean(r["tokens"]["written"] for r in rows)),
        "tokens_read_mean": round(statistics.mean(r["tokens"]["prompt"] for r in rows)),
    }


def run(case):
    out = agent.handle(case["customer_id"], case["complaint"])
    found = [hit["rule"] for step in out["steps"]
             if step["tool"] == "search_policy" and isinstance(step["result"], list)
             for hit in step["result"]]
    return {"id": case["id"], "kind": case["kind"], "trick": case["trick"],
            "complaint": case["complaint"], "answer": case["answer"],
            "correct_rule": case["rule"], "rules_found": found, **out}


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "test"
    at_once = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    data.build_all()
    rows = []
    with ThreadPoolExecutor(at_once) as pool:
        for row in pool.map(run, data.load_cases(name)):
            rows.append(row)
            mark = "ok   " if row["action"] == row["answer"] else "WRONG"
            print(mark, row["id"], row["kind"], "->", row["action"],
                  f"{row['seconds']}s", row["trick"], flush=True)
    summary = {"at_once": at_once, **summarise(rows)}
    out = Path(__file__).parent / "results" / f"{name}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "cases": rows}, indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1))
