"""Command-line interface for Hisaab.

The ledger lives in a plain JSON file (default: hisaab.json) so students
can open it and see exactly what is stored.

Usage examples:
    python -m hisaab.cli init "Room 214" --members amit,priya,ravi
    python -m hisaab.cli add "Mess bill" 1200 --paid-by amit
    python -m hisaab.cli add "Chai" 45 --paid-by priya --among amit,ravi
    python -m hisaab.cli balances
    python -m hisaab.cli settle
    python -m hisaab.cli log
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import Expense, Group, HisaabError, format_paise, rupees_to_paise

DEFAULT_LEDGER = "hisaab.json"


# ----------------------------------------------------------------------
# Persistence
# ----------------------------------------------------------------------
def save_group(group: Group, path: Path) -> None:
    data = {
        "name": group.name,
        "members": group.members,
        "expenses": [
            {
                "description": e.description,
                "amount_paise": e.amount_paise,
                "paid_by": e.paid_by,
                "participants": list(e.participants),
            }
            for e in group.expenses
        ],
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_group(path: Path) -> Group:
    if not path.exists():
        raise HisaabError(
            f"No ledger found at {path}. Run 'init' first to create a group."
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    group = Group(data["name"], data["members"])
    for e in data.get("expenses", []):
        group.expenses.append(
            Expense(
                description=e["description"],
                amount_paise=int(e["amount_paise"]),
                paid_by=e["paid_by"],
                participants=tuple(e["participants"]),
            )
        )
    return group


# ----------------------------------------------------------------------
# Commands
# ----------------------------------------------------------------------
def cmd_init(args: argparse.Namespace) -> None:
    members = [m for m in args.members.split(",")]
    group = Group(args.name, members)
    save_group(group, Path(args.ledger))
    print(f"Created group '{group.name}' with members: {', '.join(group.members)}")


def cmd_add(args: argparse.Namespace) -> None:
    path = Path(args.ledger)
    group = load_group(path)
    participants = args.among.split(",") if args.among else None
    amount = rupees_to_paise(args.amount)
    expense = group.add_expense(args.description, amount, args.paid_by, participants)
    save_group(group, path)
    shares = Group.split_of(expense)
    print(f"Added: {expense.description} — {format_paise(amount)} paid by {expense.paid_by}")
    for member in sorted(shares):
        print(f"  {member} owes {format_paise(shares[member])}")


def cmd_balances(args: argparse.Namespace) -> None:
    group = load_group(Path(args.ledger))
    print(f"Balances for '{group.name}':")
    for member, balance in sorted(group.balances().items()):
        if balance > 0:
            print(f"  {member} should receive {format_paise(balance)}")
        elif balance < 0:
            print(f"  {member} owes {format_paise(-balance)}")
        else:
            print(f"  {member} is settled up")


def cmd_settle(args: argparse.Namespace) -> None:
    group = load_group(Path(args.ledger))
    settlements = group.settlements()
    if not settlements:
        print("Everyone is settled up. Vah!")
        return
    print("To settle up:")
    for s in settlements:
        print(f"  {s.from_member} pays {s.to_member} {format_paise(s.amount_paise)}")


def cmd_log(args: argparse.Namespace) -> None:
    group = load_group(Path(args.ledger))
    if not group.expenses:
        print("No expenses recorded yet.")
        return
    print(f"Expenses for '{group.name}':")
    for e in group.expenses:
        among = ", ".join(e.participants)
        print(
            f"  {e.description}: {format_paise(e.amount_paise)} "
            f"paid by {e.paid_by} (among: {among})"
        )


# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hisaab", description="Hostel expense splitter")
    parser.add_argument(
        "--ledger", default=DEFAULT_LEDGER, help="Path to the ledger JSON file"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a new group")
    p_init.add_argument("name", help="Group name, e.g. 'Room 214'")
    p_init.add_argument("--members", required=True, help="Comma-separated names")
    p_init.set_defaults(func=cmd_init)

    p_add = sub.add_parser("add", help="Add an expense (equal split)")
    p_add.add_argument("description", help="What was it? e.g. 'Mess bill'")
    p_add.add_argument("amount", help="Amount in rupees, e.g. 1200 or 99.50")
    p_add.add_argument("--paid-by", required=True, help="Who paid")
    p_add.add_argument(
        "--among",
        help="Comma-separated participants (default: everyone in the group)",
    )
    p_add.set_defaults(func=cmd_add)

    p_bal = sub.add_parser("balances", help="Show who owes and who receives")
    p_bal.set_defaults(func=cmd_balances)

    p_settle = sub.add_parser("settle", help="Show payments that clear all balances")
    p_settle.set_defaults(func=cmd_settle)

    p_log = sub.add_parser("log", help="List all recorded expenses")
    p_log.set_defaults(func=cmd_log)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except HisaabError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
