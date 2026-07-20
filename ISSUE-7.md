# Issue #7 — Support unequal splits (shares)

**Labels:** enhancement, good first issue
**Reported by:** priya

## The problem

Right now every expense splits equally, but real life isn't equal:

- At dinner, Amit ate **2 thalis**, everyone else had 1. Equal split
  means we all subsidise Amit. Again.
- On the Diu trip, Priya joined for **2 nights** but the rest stayed
  **3 nights**. The hotel bill shouldn't split equally.

## What we want

A way to record an expense where participants carry different
**shares** (whole-number weights), e.g.:

```
Dinner ₹500, paid by ravi, shares: amit=2, priya=1, ravi=1, meera=1
→ amit owes ₹200, everyone else owes ₹100
```

Equal split should keep working exactly as it does today.

## Notes

- Probably needs a CLI flag, something like
  `--shares amit=2,priya=1,ravi=1`
- Shares are positive whole numbers

*(That's all priya wrote. If something important is missing from this
issue... that's the point. See the workshop.)*
