# Interview script

Ask one question at a time. Use the exact wording below or close to it. Each number has a fallback when the owner doesn't know it.

## Opening

> "I'll ask you about 20 quick questions about your business. Rough numbers are fine; we'll check them against each other. At the end you'll get an interactive plan showing where your profit can grow and what to do first. Ready?"

## A. Context

1. **"What's your business called, and what do you sell to whom?"**
2. **"Sounds like you're a [type]. Is that right?"** Map to:
   - `agency`: marketing, design, web, content, PR, video
   - `consulting`: consultants, coaches, advisors, trainers
   - `professional_firm`: accounting, bookkeeping, legal, architecture, engineering, insurance
   - `home_trades`: HVAC, plumbing, electrical, roofing, cleaning, landscaping, pest control, auto repair
   - `personal_care`: salon, barber, spa, fitness, yoga, med spa, massage, wellness
   - `other`: anything else; note the specific industry for research
3. **"Roughly what was your revenue over the last 12 months?"** A range is fine. Use the midpoint.
4. **"How many people work in the business, including you?"**

## B. The five numbers

### 5. Leads
> "Over the last 12 months, about how many people asked about working with you? Count every inquiry, call, quote request or booking request, plus past clients who came back asking for more."

Fallbacks:
- "About how many a week or a month?" Multiply to a year.
- Count booked calls or quotes sent if they don't track inquiries.

### 6. Clients and conversion
> "How many of those became paying clients?"

Conversion = clients ÷ leads. Say it back: "So about 1 in 4, or 25%."

Fallback: "Out of 10 people who ask about your services, how many usually buy?"

### 7. Purchases per client
> "On average, how many times does a client pay you in a year? A monthly retainer is 12. A one-off project is 1."

Fallback: total invoices or appointments in 12 months ÷ clients.

### 8. Average sale
> "What's the average amount of each invoice or visit?"

Fallback: revenue ÷ total invoices or visits.

### 9. Profit margin
> "After all costs, including paying yourself a fair salary, what share of revenue is left as profit?"

Fallbacks:
- "Roughly what did you keep as profit last year?" Margin = profit ÷ revenue.
- If they pay themselves nothing, subtract a fair market salary for their role before calculating. Say why: "Otherwise the margin looks better than the business really is."

### Reconcile

Calculate leads × conversion × purchases × average sale and compare with question 3.

> "Your numbers multiply to about $X in revenue. You said about $Y. That's close, so we're good."

or

> "Your numbers multiply to $X, but you said $Y. Usually it's the purchases-per-client or average-sale number. Which feels least certain?"

Adjust the least-certain number until it's within 15%.

## C. Diagnostics

10. **"Where do most of your leads come from? And which source brings your best clients?"**
11. **"When someone reaches out, how fast do you usually get back to them?"**
12. **"How do you sell? Quotes, sales calls, proposals, online booking, walk-ins?"**
13. **"When did you last raise your prices?"** Record months as `months_since_price_increase`.
14. **"Do you offer any packages, retainers, memberships or maintenance plans?"**
15. **"What brings clients back? Rebooking, reminders, retainers, or nothing yet?"**
16. **"How full is your calendar right now: under 70%, 70-90%, or over 90% booked?"** Record as `capacity_used` (use 0.6, 0.8 or 0.95).
17. **"What are your biggest costs? And is there anything you've tried that didn't work?"** Map tried tactics to strategy IDs and record them in `already_doing`.

## D. Goal and constraints

18. **"What profit would you like to make over the next 12 months?"** Record as `goal.target_profit`.
19. **"How much could you spend each month on growth: under $500, $500 to $2,500, or more?"** Record `$`, `$$` or `$$$`.
20. **"How many hours a week can you give to this?"** Under 3 hours: only low-effort strategies.

## Recap

Show a table before analyzing:

| | Your number |
|---|---|
| Leads | 120 |
| Conversion rate | 18% |
| Clients | 22 |
| Purchases per client | 2.5 |
| Average sale | $6,500 |
| Revenue | $351,000 |
| Profit margin | 11% |
| Profit | $38,610 |

> "Is this right? Anything to change before I build your plan?"
