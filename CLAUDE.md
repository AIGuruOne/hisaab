# CLAUDE.md — engineering conventions for Hisaab

This file is the project's standing instructions for any AI coding
agent (and any human) working in this repository.

## Non-negotiable rules

1. **Money is integer paise. Never floats.** No `float`, no `round()`
   on money, no division that silently drops paise. If a division has a
   remainder, distribute the leftover paise explicitly.
2. **Invariants are law.** Every split must sum exactly to the expense
   amount. All balances must sum to exactly zero. Any new splitting
   feature must ship with a test asserting both invariants.
3. **Standard library only.** The only allowed dependency is `pytest`,
   and only for tests. Do not add packages.
4. **Tests before done.** Run `python -m pytest` after any change to
   `hisaab/`. A change is not complete while any test fails.
5. **Small diffs.** One feature or fix per change. Do not reformat,
   rename, or "improve" code unrelated to the task.

## Architecture boundaries

- `hisaab/core.py` — domain logic only. No file I/O, no printing.
- `hisaab/cli.py` — argparse + JSON persistence. No splitting math.
- Do not modify the settlement algorithm unless the task explicitly
  asks for it.

## Conventions

- Leftover paise from an uneven division go to participants first in
  alphabetical order ("the paisa rule"). Keep new features consistent
  with this unless the task specifies otherwise.
- Raise `HisaabError` for invalid input; never crash with a raw
  `ZeroDivisionError`, `KeyError`, or `TypeError` on user input.
- Type hints on all public functions. Docstrings explain *why*, not
  just *what*.
