# Homework Issues — build your portfolio piece

**For students:** fork the repo, pick ONE issue, write your own AI-ready
brief (steal `docs/brief-template.md`), build it with your agent, run
`python -m pytest`, push your fork, and share the link on the WhatsApp
group. Reference solution for Issue #7 is on the `solution/issue-7`
branch — compare before you start.

**For the team:** copy each section below into a new GitHub Issue.
Label all of them `homework`; difficulty as marked.

---

## Issue #8 — Percentage splits
**Labels:** homework · enhancement · ⭐ starter

### The problem
Shares (Issue #7) work for thalis. But the Diu trip budget was agreed
in percentages: Amit pays 40%, the other three pay 20% each. Nobody
wants to convert percentages into share ratios by hand.

### What we want
```
add "Hotel" 4000 --paid-by amit --percent amit=40,priya=20,ravi=20,meera=20
→ amit owes ₹1600, everyone else owes ₹800
```

### Acceptance criteria
1. Percentages are positive whole numbers that sum to exactly 100 —
   anything else raises `HisaabError` with a clear message.
2. The shares of the expense sum EXACTLY to the amount (invariant test
   required). Leftover paise follow the paisa rule.
3. `--percent`, `--shares`, and `--among` are mutually exclusive.
4. All existing tests still pass. No floats near money. Stdlib only.

### Definition of done
`python -m pytest` green, including a test for ₹100 at 33/33/34.

---

## Issue #9 — Undo the last expense
**Labels:** homework · enhancement · ⭐ starter

### The problem
Priya added the mess bill twice. Right now the only fix is editing
`hisaab.json` by hand like a caveman.

### What we want
```
python -m hisaab.cli undo
→ Removed: Mess bill — ₹1200.00 paid by amit
```

### Acceptance criteria
1. `undo` removes the most recent expense and prints what it removed.
2. On an empty ledger, it refuses politely (`HisaabError`, no
   traceback).
3. Balances after `undo` equal balances as if the expense never
   existed — write the test that proves it.
4. Ledger file is saved after the undo. All existing tests pass.

### Definition of done
`python -m pytest` green, including the add-then-undo round-trip test.

---

## Issue #10 — Export balances to CSV
**Labels:** homework · enhancement · ⭐⭐ intermediate

### The problem
The hostel warden wants "the hisaab in Excel." Of course he does.

### What we want
```
python -m hisaab.cli balances --csv out.csv
```
Producing:
```
member,balance_rupees,status
amit,777.50,receives
priya,-355.00,owes
ravi,-422.50,owes
```

### Acceptance criteria
1. Amounts in rupees with exactly two decimals; internally everything
   stays integer paise (formatting only at the boundary — no floats).
2. Members sorted alphabetically; `status` is `receives`, `owes`, or
   `settled`.
3. Without `--csv`, the `balances` command behaves exactly as before.
4. Use only the stdlib `csv` module. Test reads the file back and
   asserts the rows AND that the balance column sums to zero.

### Definition of done
`python -m pytest` green, including the read-back test.

---

## Issue #11 — Fewest-payments settlement (stretch)
**Labels:** homework · enhancement · ⭐⭐⭐ stretch

### The problem
`settle` uses a greedy algorithm. It's correct, but is it minimal? For
some ledgers, fewer payments exist. Your DSA course just became useful.

### What we want
Analysis first, code second: write `docs/settlement-notes.md` showing a
ledger where greedy is NOT minimal (or argue why it always is for
groups ≤ 4). Then, optionally, implement `settle --minimal`.

### Acceptance criteria
1. The notes file contains a concrete worked example with numbers.
2. If implemented: `--minimal` never produces more payments than the
   greedy version, and a test proves all balances clear to zero.
3. Do NOT change the default `settle` behaviour.

### Definition of done
The notes file exists and is honest. Code is a bonus, not a
requirement — the analysis IS the deliverable.
