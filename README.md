# Profit Lever System

**A Claude skill that interviews a service-business owner, benchmarks their numbers against their industry, and builds an interactive plan to grow profit.**

![tests](https://github.com/myblackguard/profit-lever-system/actions/workflows/tests.yml/badge.svg) ![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![License: MIT](https://img.shields.io/badge/License-MIT-green)

### [▶ See a sample plan: Brightpath Design Co. (sample)](https://myblackguard.github.io/profit-lever-system/)

## The idea

Every service business runs on five numbers:

```
Leads × Conversion rate = Clients
Clients × Purchases per client × Average sale = Revenue
Revenue × Profit margin = Profit
```

They multiply. So a 10% gain on all five grows profit by **61%**, not 50%.

That changes the question. Raising any one lever 10% grows profit exactly 10%, so no lever is "most important." The real question is: **which lever has the most room, and the cheapest path to move it?** This skill answers that for one specific business.

## What it does

1. **Interviews the owner** with about 20 plain-language questions, one at a time. It helps them work out numbers they don't track, then checks that the five numbers multiply back to their real revenue.
2. **Benchmarks** conversion, repeat purchases and profit margin against their industry: agencies, consultants, professional firms, home and trade services, personal care and wellness.
3. **Finds the focus levers** using room-to-grow, capacity and judgment rules. A team that's 95% booked never gets told to buy more leads.
4. **Picks strategies** from a library of 93 tactics written for service businesses, filtered by business type, budget and what they've already tried.
5. **Builds an interactive dashboard** with:
   - profit today vs. with the plan vs. their goal
   - the profit chain, with today's and planned numbers
   - sliders to test any lever, plus 10/20/30% presets and a capacity warning
   - scenario and benchmark charts
   - strategy cards and a 90-day roadmap

## Try it

**Claude.ai:** download this repo as a zip, upload `skills/profit-lever-system` in your skills settings, then say:

> "Help me grow profit in my business."

**Claude Code:**

```bash
git clone https://github.com/myblackguard/profit-lever-system.git
cp -r profit-lever-system/skills/profit-lever-system ~/.claude/skills/
```

**Run the engine directly:**

```bash
cd skills/profit-lever-system
python scripts/profit_engine.py analyze   --input assets/example-input.json
python scripts/profit_engine.py dashboard --input assets/example-input.json --out plan.html
python scripts/profit_engine.py strategies --model home_trades --lever margin --budget '$'
```

No dependencies. Python 3.9+.

## What makes the advice specific

| Rule | Why |
|---|---|
| Revenue must reconcile within 15% | Catches guessed numbers before they skew the plan |
| Over 90% booked → no lead generation | More leads would only lengthen the wait |
| Prices unchanged 12+ months → average sale is a focus | Usually the cheapest profit there is |
| Margin under 5% → fix margin first | Growth at a thin margin adds work, not profit |
| Plans are capacity-checked | Volume growth scales back so the team stays under 95% booked |
| Benchmarks are refreshed live | With web search, Claude pulls current benchmarks for the exact industry |

## Benchmarks built in

| Business type | Net margin (typical) | Source |
|---|---|---|
| Agency | 13% | Promethean Research, 2026 |
| Professional firm (A&E) | 16.7% | Deltek Clarity |
| Home and trade services | 6.3% median, 11.9% top quartile | CFMA |

Conversion and repeat-purchase ranges for every type, plus 2026 trends: speed-to-lead, flat-rate pricing, recurring revenue and AI adoption. Each is marked **published** or **planning range**. Full list with sources: [`benchmarks.json`](skills/profit-lever-system/assets/benchmarks.json).

## Repo layout

```
skills/profit-lever-system/
  SKILL.md                    the 4-stage flow Claude follows
  references/interview.md     every question, with fallbacks
  references/analysis.md      the math and judgment rules
  scripts/profit_engine.py    chain, scenarios, benchmarks, focus, capacity, dashboard
  assets/strategies.json      93 service-business strategies
  assets/benchmarks.json      industry ranges, trends, sources
  assets/dashboard-template.html
examples/                     a full sample business and its dashboard
tests/                        20 unit tests, run on every push
```

## Built by

**Michael Burks Jr.** I build AI agents, Claude skills and operator dashboards for small businesses.
More work: [github.com/myblackguard](https://github.com/myblackguard)

Which of your five numbers have you never measured?

## License

MIT. Benchmarks are planning ranges, not guarantees. Revisit your plan every quarter.
