#!/usr/bin/env python3
"""
profit_engine.py - the math behind the Profit Lever System.

Five levers multiply into profit:

    leads x conversion          = clients
    clients x transactions      = sales
    sales x average sale        = revenue
    revenue x margin            = profit

Because the levers multiply, a 10% lift on all five grows profit by 61%,
not 50%. This script turns a client's numbers into a full report:
scenarios, benchmark gaps, focus levers, a plan, and an interactive dashboard.

No dependencies. Python 3.9+.

Usage:
  python profit_engine.py analyze   --input client.json            # prints the report as JSON
  python profit_engine.py dashboard --input client.json --out x.html
  python profit_engine.py strategies --model agency --lever conversion
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

LEVERS = ["leads", "conversion", "transactions", "avg_sale", "margin"]
LABELS = {
    "leads": "Leads",
    "conversion": "Conversion rate",
    "transactions": "Purchases per client",
    "avg_sale": "Average sale",
    "margin": "Profit margin",
}
BENCHMARKED = ["conversion", "transactions", "margin"]

# Default ceilings for a 12-month plan, as relative lifts. Conservative on purpose.
PLAN_CAPS = {"leads": 0.30, "conversion": 0.30, "transactions": 0.25, "avg_sale": 0.15, "margin": 0.30}


# ------------------------------------------------------------------ data
def load_json(name: str) -> dict:
    return json.loads((ASSETS / name).read_text())


def benchmarks_for(model: str) -> dict:
    models = load_json("benchmarks.json")["models"]
    return models.get(model, models["other"])


# ------------------------------------------------------------------ core math
def chain(lv: dict) -> dict:
    """Run the five levers through the profit chain."""
    clients = lv["leads"] * lv["conversion"]
    sales = clients * lv["transactions"]
    revenue = sales * lv["avg_sale"]
    profit = revenue * lv["margin"]
    return {"clients": clients, "sales": sales, "revenue": revenue, "profit": profit}


def lift(lv: dict, lifts: dict) -> dict:
    """Apply relative lifts, e.g. {"avg_sale": 0.1} raises average sale by 10%."""
    out = dict(lv)
    for k, v in lifts.items():
        out[k] = lv[k] * (1 + v)
    out["conversion"] = min(out["conversion"], 1.0)
    out["margin"] = min(out["margin"], 0.95)
    return out


def uniform(lv: dict, pct: float) -> dict:
    return lift(lv, {k: pct for k in LEVERS})


def required_uniform_lift(lv: dict, target_profit: float) -> float:
    """Equal lift on every lever needed to reach a target profit."""
    base = chain(lv)["profit"]
    if base <= 0:
        raise ValueError("Current profit must be positive to solve for a target.")
    return (target_profit / base) ** (1 / len(LEVERS)) - 1


def validate(lv: dict) -> list[str]:
    errors = []
    for k in LEVERS:
        if k not in lv or lv[k] is None:
            errors.append(f"missing: {k}")
    if errors:
        return errors
    if lv["leads"] <= 0:
        errors.append("leads must be above 0")
    if not 0 < lv["conversion"] <= 1:
        errors.append("conversion must be between 0 and 1 (e.g. 0.25 for 25%)")
    if lv["transactions"] < 1:
        errors.append("transactions must be at least 1 per client")
    if lv["avg_sale"] <= 0:
        errors.append("avg_sale must be above 0")
    if not -1 < lv["margin"] < 1:
        errors.append("margin must be between -1 and 1 (e.g. 0.15 for 15%)")
    return errors


def reconcile(lv: dict, reported_revenue: float | None) -> dict | None:
    """Compare chain revenue with what the owner reported."""
    if not reported_revenue:
        return None
    calc = chain(lv)["revenue"]
    gap = calc / reported_revenue - 1
    return {"reported": reported_revenue, "calculated": calc, "gap": gap, "ok": abs(gap) <= 0.15}


# ------------------------------------------------------------------ diagnosis
def position(value: float, bm: dict) -> str:
    if value < bm["low"]:
        return "below"
    if value < bm["typical"]:
        return "under typical"
    if value < bm["strong"]:
        return "typical"
    return "strong"


def headroom(lv: dict, model: str, context: dict) -> dict:
    """Realistic 12-month room to grow on each lever, with the reason."""
    bms = benchmarks_for(model)
    out = {}
    for k in BENCHMARKED:
        bm, v = bms[k], lv[k]
        if v < bm["typical"]:
            room, why = bm["typical"] / v - 1, f"below the typical {fmt(k, bm['typical'])} for your industry"
        elif v < bm["strong"]:
            room, why = (bm["strong"] / v - 1) * 0.5, f"typical; strong performers reach {fmt(k, bm['strong'])}"
        else:
            room, why = 0.05, "already strong; protect it"
        out[k] = {"room": min(room, PLAN_CAPS[k]), "why": why}

    months = context.get("months_since_price_increase")
    room = 0.10 if months is None or months >= 12 else 0.05
    why = "prices not raised in 12+ months" if months is not None and months >= 12 else "room to package and add on"
    out["avg_sale"] = {"room": room, "why": why}

    cap = context.get("capacity_used")
    if cap is not None and cap >= 0.9:
        out["leads"] = {"room": 0.0, "why": "you're over 90% booked; more leads would only lengthen the wait"}
    elif cap is not None and cap >= 0.8:
        out["leads"] = {"room": 0.05, "why": "you're over 80% booked; add leads only after pricing and margin"}
    else:
        out["leads"] = {"room": 0.15, "why": "you have capacity for more clients"}
    return out


def focus_levers(room: dict, n: int = 2) -> list[str]:
    """Pick the levers with the most room. Every lever moves profit equally, so room decides."""
    ranked = sorted(room, key=lambda k: room[k]["room"], reverse=True)
    return [k for k in ranked if room[k]["room"] > 0][:n]


VOLUME = ["leads", "conversion", "transactions"]


def fit_to_capacity(lifts: dict, capacity_used: float | None, ceiling: float = 0.95) -> dict:
    """Scale back volume lifts (more clients, more visits) so the team stays under the ceiling.
    Price and margin lifts need no extra delivery time, so they stay."""
    if not capacity_used:
        return dict(lifts)
    allowed = ceiling / capacity_used

    def load(k: float) -> float:
        out = 1.0
        for v in VOLUME:
            out *= 1 + k * lifts.get(v, 0)
        return out

    if load(1.0) <= allowed:
        return dict(lifts)
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if load(mid) <= allowed else (lo, mid)
    return {k: (v * lo if k in VOLUME else v) for k, v in lifts.items()}


def capacity_check(lv: dict, plan_lv: dict, capacity_used: float | None) -> dict | None:
    if capacity_used is None:
        return None
    load = capacity_used * chain(plan_lv)["sales"] / chain(lv)["sales"]
    return {"current": capacity_used, "after_plan": load, "ok": load <= 1.0}


# ------------------------------------------------------------------ strategies
def pick_strategies(model: str, levers: list[str], budget: str = "$$", exclude: list[str] | None = None,
                    per_lever: int = 4) -> list[dict]:
    """Shortlist strategies that fit the business, budget and focus. Quick, cheap wins first."""
    order = {"$": 1, "$$": 2, "$$$": 3}
    effort = {"low": 1, "medium": 2, "high": 3}
    exclude = set(exclude or [])
    lib = load_json("strategies.json")["strategies"]
    picks = []
    for lever in levers:
        pool = [
            s for s in lib
            if s["lever"] == lever
            and s["id"] not in exclude
            and ("all" in s["fits"] or model in s["fits"])
            and order[s["cost"]] <= order[budget]
        ]
        pool.sort(key=lambda s: (effort[s["effort"]], order[s["cost"]], int(s["weeks_to_impact"].split("-")[0])))
        picks.extend(pool[:per_lever])
    return picks


# ------------------------------------------------------------------ report
def fmt(k: str, v: float) -> str:
    if k in ("conversion", "margin"):
        return f"{v:.0%}" if abs(v * 100 - round(v * 100)) < 0.05 else f"{v:.1%}"
    if k == "avg_sale":
        return f"${v:,.0f}"
    if k == "transactions":
        return f"{v:.1f}"
    return f"{v:,.0f}"


def analyze(data: dict) -> dict:
    lv = {k: float(data["levers"][k]) for k in LEVERS}
    errors = validate(lv)
    if errors:
        raise ValueError("; ".join(errors))
    biz = data.get("business", {})
    model = biz.get("model", "other")
    ctx = data.get("context", {})
    base = chain(lv)

    scenarios = []
    for pct in (0.10, 0.20, 0.30):
        r = chain(uniform(lv, pct))
        scenarios.append({"label": f"+{pct:.0%} on all five", "lift": pct, **r,
                          "profit_gain": r["profit"] - base["profit"], "profit_growth": r["profit"] / base["profit"] - 1})

    room = headroom(lv, model, ctx)
    focus = data.get("focus") or focus_levers(room)
    plan_lifts = data.get("plan_lifts") or {
        k: round(v, 3) for k, v in fit_to_capacity({k: room[k]["room"] for k in LEVERS}, ctx.get("capacity_used")).items()
    }
    plan_lv = lift(lv, plan_lifts)
    plan = chain(plan_lv)

    bms = benchmarks_for(model)
    gaps = {k: {"value": lv[k], **{x: bms[k][x] for x in ("low", "typical", "strong", "confidence", "note")},
                "position": position(lv[k], bms[k])} for k in BENCHMARKED}

    goal = data.get("goal", {})
    target = goal.get("target_profit")
    needed = required_uniform_lift(lv, target) if target else None

    lib = {s["id"]: s for s in load_json("strategies.json")["strategies"]}
    chosen = [lib[i] for i in data["strategies"] if i in lib] if data.get("strategies") else \
        pick_strategies(model, focus + [k for k in LEVERS if k not in focus][:1], ctx.get("budget", "$$"),
                        ctx.get("already_doing", []))

    return {
        "generated": data.get("date") or date.today().isoformat(),
        "business": {**biz, "model_label": bms["label"]},
        "levers": lv,
        "labels": LABELS,
        "current": base,
        "reconcile": reconcile(lv, biz.get("reported_revenue")),
        "scenarios": scenarios,
        "headroom": room,
        "focus": focus,
        "plan": {"lifts": plan_lifts, "levers": plan_lv, **plan,
                 "profit_gain": plan["profit"] - base["profit"], "profit_growth": plan["profit"] / base["profit"] - 1},
        "goal": {"target_profit": target, "uniform_lift_needed": needed,
                 "plan_hits_target": (plan["profit"] >= target) if target else None},
        "capacity": capacity_check(lv, plan_lv, ctx.get("capacity_used")),
        "benchmarks": gaps,
        "trends": load_json("benchmarks.json")["trends"],
        "strategies": chosen,
        "roadmap": data.get("roadmap", []),
        "summary": data.get("summary", ""),
        "sources": load_json("benchmarks.json")["sources"],
    }


def build_dashboard(report: dict, out: Path) -> Path:
    template = (ASSETS / "dashboard-template.html").read_text()
    payload = json.dumps(report).replace("</", "<\\/")
    title = report["business"].get("name", "Your business")
    html = template.replace("/*__REPORT__*/null", payload).replace("__TITLE__", title)
    out.write_text(html)
    return out


# ------------------------------------------------------------------ cli
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Profit Lever System engine")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--input", required=True)
    d = sub.add_parser("dashboard")
    d.add_argument("--input", required=True)
    d.add_argument("--out", required=True)
    s = sub.add_parser("strategies")
    s.add_argument("--model", default="other")
    s.add_argument("--lever", action="append", required=True, choices=LEVERS)
    s.add_argument("--budget", default="$$", choices=["$", "$$", "$$$"])
    args = p.parse_args(argv)

    if args.cmd == "strategies":
        print(json.dumps(pick_strategies(args.model, args.lever, args.budget), indent=2))
        return 0
    report = analyze(json.loads(Path(args.input).read_text()))
    if args.cmd == "analyze":
        print(json.dumps(report, indent=2))
    else:
        print(build_dashboard(report, Path(args.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
