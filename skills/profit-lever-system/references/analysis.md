# Analysis rules

Use this when you can't run `scripts/profit_engine.py`, and as the judgment layer when you can.

## The math

```
clients  = leads × conversion
sales    = clients × purchases per client
revenue  = sales × average sale
profit   = revenue × margin
```

- Even lift on all five by p: profit × (1 + p)^5. +10% → +61%, +20% → +149%, +30% → +271%.
- Even lift needed to reach a target: (target ÷ profit)^(1/5) − 1.
- A lift of p on any single lever: profit × (1 + p).

## Benchmark position

For conversion, purchases per client and margin, compare with the industry's low, typical and strong values:

| Position | Rule |
|---|---|
| below | value < low |
| under typical | low ≤ value < typical |
| typical | typical ≤ value < strong |
| strong | value ≥ strong |

## Headroom (realistic 12-month room)

| Lever | Room |
|---|---|
| Conversion, purchases, margin | Below typical: typical ÷ value − 1. Typical: half of strong ÷ value − 1. Strong: 5%. |
| Average sale | 10% if prices haven't risen in 12+ months, else 5%. |
| Leads | 15% with spare capacity; 5% if 80-90% booked; 0% if over 90% booked. |

Cap each lever: leads 30%, conversion 30%, purchases 25%, average sale 15%, margin 30%.

**Focus levers** = the 2 levers with the most room.

## Capacity

Delivery load after the plan = today's load × (1 + leads lift) × (1 + conversion lift) × (1 + purchases lift).

Keep it under 95%. If it's over, scale back the three volume lifts together. Price and margin lifts add no delivery time, so they stay.

## Judgment overrides

Apply these on top of the numbers:

1. **Margin under 5%:** margin is a focus lever, whatever the room says. Growth at a thin margin adds work, not profit.
2. **Conversion below the industry low:** fix conversion before adding leads.
3. **Over 90% booked:** no lead-generation strategies. Lead with price, packaging and margin, or plan a hire.
4. **No repeat mechanism (Q15 = nothing):** add one purchases-per-client strategy even if it isn't a focus lever. It's the cheapest growth there is.
5. **Fewer than 3 hours a week:** low-effort strategies only.
6. **Leads from one source over 70%:** add one new lead source as a risk hedge.

## Picking strategies

From `assets/strategies.json`, keep strategies where:
- `fits` includes the business type or `all`
- `cost` is at or under the budget (`$` < `$$` < `$$$`)
- the ID isn't in `already_doing`

Sort by effort (low first), then cost, then speed. Take 3-4 per focus lever and 1-2 for the supporting lever.
