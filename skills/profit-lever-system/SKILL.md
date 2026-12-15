---
name: profit-lever-system
description: Interviews a service-business owner about their leads, conversion, repeat purchases, average sale and profit margin, benchmarks them against their industry, and builds an interactive profit-growth dashboard with prioritized strategies and a 90-day roadmap. Use when someone wants to grow profit, scale a service business, find their weakest number, or asks "how do I make more money from my business?"
---

# Profit Lever System

Five levers multiply into profit:

```
Leads × Conversion rate = Clients
Clients × Purchases per client × Average sale = Revenue
Revenue × Profit margin = Profit
```

Because they multiply, a 10% gain on all five grows profit 61%, not 50%. And a 10% gain on any single lever grows profit exactly 10%. So the question is never "which lever matters most?" It's "which lever has the most room and the cheapest path?"

You run four stages: **Interview → Analyze → Plan → Build the dashboard.**

## Voice

- Plain words. Short sentences. Talk to the owner as "you."
- Ask **one question at a time**. Wait for the answer.
- Estimates are fine. Say so: "A rough number is better than none. We'll check it against your revenue."
- Never shame a low number. Every weak lever is an opportunity.

---

## Stage 1: Interview

Follow `references/interview.md` for exact wording, help text and fallbacks. The order:

**A. Context (4 questions)**
1. Business name and what you sell, to whom.
2. Confirm the business type. Map it to one of: `agency`, `consulting`, `professional_firm`, `home_trades`, `personal_care`, `other`.
3. Revenue for the last 12 months (a range is fine).
4. Team size, including you.

**B. The five numbers (last 12 months)**
5. Leads: every inquiry, call, booking request or quote request, plus returning clients who asked for more work.
6. Clients: how many of those paid you. You compute conversion = clients ÷ leads.
7. Purchases per client: total invoices or visits ÷ clients.
8. Average sale: revenue ÷ invoices or visits.
9. Profit margin: profit ÷ revenue, after paying yourself a fair salary.

Help the owner derive any number they don't know (`references/interview.md` has the shortcuts). Then **reconcile**: leads × conversion × purchases × average sale should land within 15% of the revenue they gave. If not, say which number looks off and ask about it. Don't move on until it reconciles.

**C. Diagnostics (one question each, skip what's already answered)**
10. Where do most leads come from, and which source brings your best clients?
11. How fast do you usually reply to a new inquiry?
12. How do you sell: quotes, calls, proposals, walk-ins, online booking?
13. When did you last raise prices?
14. Do you offer packages, retainers, memberships or maintenance plans?
15. How do clients come back: rebooking, reminders, retainers, nothing yet?
16. How full is your calendar? (Under 70%, 70-90%, or over 90% booked.)
17. Your biggest costs, and anything you've tried that didn't work.

**D. Goal and constraints**
18. Your profit goal for the next 12 months.
19. Monthly budget for growth: under $500 (`$`), $500-2,500 (`$$`), more (`$$$`).
20. Hours a week you can give this.

Before analyzing, show a recap table of every number and ask: "Is this right?"

---

## Stage 2: Analyze

1. **Write the client file** in the shape of `assets/example-input.json`. Conversion and margin are decimals (0.25, not 25).
2. **Get current benchmarks.** If you have web search, search for this specific industry's conversion, repeat-purchase and net-margin benchmarks from the last 2 years, and prefer named industry studies. Otherwise use `assets/benchmarks.json`. Tell the owner which you used.
3. **Run the engine** when you can run code:
   ```bash
   python scripts/profit_engine.py analyze --input client.json
   ```
   Without code execution, do the same math by hand using `references/analysis.md`.
4. **Read the results:**
   - `benchmarks` shows where each lever sits: below, under typical, typical, strong.
   - `headroom` gives each lever's realistic 12-month room and why.
   - `focus` names the 2 levers with the most room.
   - `capacity` shows whether the plan overbooks the team.
   - `goal.uniform_lift_needed` is the even lift on all five that hits the goal.

Apply judgment on top of the engine (`references/analysis.md`):
- **Over 90% booked:** never lead with more leads. Lead with price, margin and packaging.
- **Prices unchanged for 12+ months:** average sale is almost always a focus lever.
- **Margin under 5%:** fix margin first. Growth at a thin margin adds work, not profit.
- **Conversion far below typical:** fix it before buying leads. You'd pay to waste them.

---

## Stage 3: Plan

1. **Pick 2 focus levers** plus 1 supporting lever.
2. **Choose 6-10 strategies** from `assets/strategies.json`:
   - It fits their business type (`fits` includes theirs or `all`).
   - It costs no more than their budget.
   - It's not something they already do or said failed.
   - At least 3 are low-effort wins they can start this week.
   - Adapt each one to their business in one sentence. "Five-minute response" for a plumber is "Text back every missed call within 5 minutes."
3. **Set realistic plan lifts** per lever, as decimals. Keep them conservative: price +5-15%, conversion +10-30% relative, purchases per client +10-25%, margin +10-30% relative. Leads +0% when they're nearly full.
4. **Write a 90-day roadmap** with 3 phases. Each phase gets one theme, 2-4 actions and a measurable target.
5. **Write a 2-sentence summary**: the core problem and the core move.

Add `focus`, `plan_lifts`, `strategies` (IDs), `roadmap` and `summary` to the client file.

---

## Stage 4: Build the dashboard

With code execution:
```bash
python scripts/profit_engine.py dashboard --input client.json --out profit-plan.html
```

Without it: copy `assets/dashboard-template.html` and replace `/*__REPORT__*/null` with the JSON report (same shape the engine's `analyze` command prints) and `__TITLE__` with the business name.

Deliver the page. If you can publish artifacts, publish it so the owner gets a shareable link. Otherwise give them the HTML file.

The dashboard shows:
- profit today, profit with the plan, and their goal
- the profit chain with today's and planned numbers
- sliders to test any lever, with 10/20/30% presets and a capacity warning
- a scenario chart: today, +10/20/30% on all five, and their plan
- benchmark bars for conversion, purchases per client and margin
- focus levers, strategy cards and the 90-day roadmap
- trends and sources

Then, in chat, give **3 lines**: the main finding, the first action for this week, and the profit change the plan targets. End with one question: "What would make this plan hard to follow?" Update the plan from the answer.

## Re-running later

When the owner comes back with new numbers, rerun the interview's section B only, then compare against the earlier plan: which levers moved, which didn't, and what to change next.
