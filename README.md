# Enterprise AI and Risk Transformation Strategy

**A payments company can fund two AI pilots. The proposal with the highest projected return would influence customer disputes. Should it get a seat?**

In this fictional executive committee case, I recommend funding two internal tools and deferring dispute recommendations. After 90 simulated days, I would expand only one tool. The other misses its accuracy target by two cases.

[Open the interactive scorecard](https://justinrlew.github.io/enterprise-ai-risk-strategy/) · [Watch the 36-second walkthrough](https://justinrlew.github.io/enterprise-ai-risk-strategy/walkthrough.mp4) · [Read the committee memo](brief.md)

![Investment recommendations and evidence review](https://justinrlew.github.io/enterprise-ai-risk-strategy/overview.png)

## The investment decision

Northline Payments has a $200,000 setup budget. The two recommended pilots also require $60,000 for a full year of operations. The committee must approve that recurring expense separately.

| Proposal | Modeled first-year net value | Funding decision | Day 90 decision |
| --- | ---: | --- | --- |
| Control evidence review | $60,000 | Fund | Hold at 97% accuracy. Fix the source mismatches and retest. |
| Policy lookup | $28,000 | Fund | Expand to one more team at 99% accuracy. Check citations weekly. |
| Dispute recommendations | $198,000 | Defer | Require an appeal process and independent customer-impact review before a pilot. |

The base case values 5,800 hours of released capacity at $60 per hour. Deducting setup and a full year of operations leaves **$88,000 of modeled net capacity value**. Finance still needs to validate the hours and show how teams will use them. No cash savings are assumed.

## Challenge the recommendation

1. Select **Dispute recommendations**. Even a $300,000 budget leaves the customer-impact concern unresolved.
2. Set **Capacity realized** to **75%** with the default budget. Only evidence review remains economically attractive at $6,000 net. Its quality issue still blocks expansion.
3. Try **50%**. Keeping the manual process beats both eligible proposals.
4. Reset and choose **$80,000**. Select **Export decision** to save the policy-only recommendation, assumptions and review results as JSON.

![Limited expansion decision for policy lookup](https://justinrlew.github.io/enterprise-ai-risk-strategy/review.png)

## Who makes the call?

The business owns performance and remediation. Finance verifies capacity estimates. Independent Risk selects test cases, challenges results and records dissent. The executive committee decides whether to expand or restart. The [12-month roadmap](brief.md) assigns owners, stop conditions and review dates.

The model separates the original investment decision from the later evidence review. Only the second stage uses simulated pilot results. Changing the budget replays the investment choice against the same illustrative evidence.

```mermaid
flowchart TD
  A[Three proposals] --> B[Exclude unresolved customer risk]
  B --> C[Compare affordable groups of up to two pilots]
  C --> D[Recommend funding or keep manual process]
  D --> E[Review simulated results for funded pilots]
  E --> F[Hold and retest]
  E --> G[Consider limited expansion]
```

## Reproduce the analysis

Use Python 3.11–3.13. The model and local dashboard build use the standard library.

```bash
python -m unittest -v
python strategy.py
python -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open [localhost](http://127.0.0.1:8000/). Edit [case.json](case.json) and rebuild to explore different assumptions. The tests and narrative use the original case.

- [Decision model](strategy.py) compares feasible combinations, including funding nothing. It maximizes positive net value and favors lower setup spend on ties.
- [Unit tests](test_strategy.py) check the budget, risk exclusion, missing evidence and review thresholds.
- [Browser tests](demo.py) exercise all 12 scenarios, verify an export, check mobile width and capture the walkthrough. The [workflow](.github/workflows/strategy.yml) publishes the static site and media on successful main builds.

All names, costs, outcomes and thresholds are illustrative. The model assumes independent benefits, a constant hourly value and a full year at the selected realization rate. It excludes implementation delays and shared staffing constraints. The scorecard supports human decisions. It runs no live AI models and contains no employer data.
