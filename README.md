# Hisaab 🧾

A tiny command-line expense splitter for hostel rooms, mess bills, and
trips. Built as a teaching codebase for the **AI-Native Engineer**
workshop by AI Guru.

"Hisaab" (હિસાબ / हिसाब) = the accounts. Who paid, who owes, settle up.

## What it does

- Create a group (your room, your Diu trip batch)
- Record expenses — equal split among everyone, or among a subset
- See balances: who should receive, who owes
- Get a minimal list of payments that settles everyone up

## Quick start

```bash
pip install pytest            # only dependency, and only for tests

python -m hisaab.cli init "Room 214" --members amit,priya,ravi
python -m hisaab.cli add "Mess bill" 1200 --paid-by amit
python -m hisaab.cli add "Chai" 45 --paid-by priya --among amit,ravi
python -m hisaab.cli balances
python -m hisaab.cli settle
```

The ledger is stored in a plain `hisaab.json` file — open it and look.

## Architecture

```
hisaab/
  core.py    # domain logic: Group, Expense, splits, balances, settlements
  cli.py     # argparse CLI + JSON persistence (load/save)
tests/
  test_core.py
```

`core.py` knows nothing about files or the CLI. `cli.py` knows nothing
about splitting math. Keep it that way.

## The two invariants

1. **The shares of any expense sum exactly to the expense amount.**
   ₹100 among 3 people is 33.34 + 33.33 + 33.33 — never 33.33 × 3.
2. **All balances always sum to exactly zero.**

Money is stored as **integer paise**. There is not a single float in
this codebase, and there never will be. See `CLAUDE.md` / `GEMINI.md`
(identical rules — one per coding agent) for the full engineering
conventions.

## Running tests

```bash
python -m pytest
```

## License

MIT. Use it, break it, fix it, put it on your GitHub.
