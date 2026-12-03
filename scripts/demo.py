"""Offline count of explicitly synthesized and adjudicated responses."""
import json
from collections import Counter
from pathlib import Path

ARMS = ("direct", "targeted")

def status(row):
    text, answer, evidence = (row[key] for key in ("text", "answer", "evidence"))
    if not isinstance(text, str) or type(row.get("semantic_ok")) is not bool:
        raise ValueError("expected text and a human- or rubric-adjudicated semantic_ok")
    if answer is None and evidence is None:
        return "abstain"
    if not isinstance(answer, str) or not answer.strip() or not isinstance(evidence, str):
        return "unsupported"
    if not evidence.strip() or evidence not in text or not row["semantic_ok"]:
        return "unsupported"
    return "grounded"

def summarize(data):
    if data.get("kind") != "synthetic-scripted":
        raise ValueError("this preview runner accepts only the synthetic example schema")
    cases = data["cases"]
    if not cases or len({row["id"] for row in cases}) != len(cases):
        raise ValueError("need distinct document IDs")
    counts = {arm: Counter() for arm in ARMS}
    pairs = Counter({"direct_only": 0, "targeted_only": 0, "tied": 0})
    for case in cases:
        if set(case["arms"]) != set(ARMS):
            raise ValueError("each case must provide both conditions")
        a, b = (status(case["arms"][arm]) for arm in ARMS)
        counts["direct"][a] += 1
        counts["targeted"][b] += 1
        if (a == "grounded") == (b == "grounded"):
            pairs["tied"] += 1
        else:
            pairs["direct_only" if a == "grounded" else "targeted_only"] += 1
    return {"kind": data["kind"], "documents": len(cases), "by_arm": counts, "paired": pairs}

if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "examples" / "synthetic.json"
    print(json.dumps(summarize(json.loads(path.read_text(encoding="utf-8"))), indent=2))

