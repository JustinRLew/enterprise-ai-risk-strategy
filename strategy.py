"""Build a finite set of investment and pilot review scenarios."""
from itertools import combinations
import json
from pathlib import Path
from shutil import copy


def evaluate(pilot, rate, hourly):
    gross = pilot["hours"] * hourly * rate // 100
    net = gross - pilot["annual"] - pilot["setup"]
    m = pilot["observed"]
    issues = []
    if pilot["blocked"]:
        issues.append(pilot["blocked"])
    if not m:
        issues.append("No pilot evidence")
    else:
        if not 0 <= m["correct"] <= m["reviewed"] or not 0 <= m["adoption"] <= 100:
            raise ValueError("Invalid sample")
        if m["reviewed"] < 200:
            issues.append("Fewer than 200 cases")
        if m["correct"] * 100 < 98 * m["reviewed"]:
            issues.append("Accuracy below 98%")
        if m["spend"] > pilot["setup"]:
            issues.append("Setup over budget")
        if m["adoption"] < 70:
            issues.append("Adoption below 70%")
        if m["incidents"] != 0:
            issues.append("Material incident")
        if m["independent"] is not True:
            issues.append("Independent review missing")
    if net <= 0:
        issues.append("Nonpositive first-year value")
    return dict(gross=gross, net=net, issues=issues)


def decide(case, budget, rate):
    pilots = case["pilots"]
    scores = {p["id"]: evaluate(p, rate, case["hourly_value"]) for p in pilots}
    if len(scores) != len(pilots):
        raise ValueError("Duplicate pilot")
    eligible = [p for p in pilots if not p["blocked"] and scores[p["id"]]["net"] > 0]
    options = []
    for size in range(3):
        for group in combinations(eligible, size):
            spend = sum(p["setup"] for p in group)
            if spend <= budget:
                ids = [p["id"] for p in group]
                options.append(dict(ids=ids, spend=spend,
                                    net=sum(scores[i]["net"] for i in ids)))
    best = max(options, key=lambda x: (x["net"], -x["spend"]))
    return dict(budget=budget, rate=rate, scores=scores, **best)


if __name__ == "__main__":
    case = json.loads(Path("case.json").read_text())
    plans = [decide(case, b, r) for b in case["budgets"] for r in case["realization"]]
    site = Path("site")
    site.mkdir(exist_ok=True)
    for name in ("index.html", "case.json", "brief.md"):
        copy(name, site)
    (site / "plans.json").write_text(json.dumps(plans, indent=2))
