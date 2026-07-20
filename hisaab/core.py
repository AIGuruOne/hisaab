"""Hisaab — a hostel expense splitter.

Core rules of this codebase (see CLAUDE.md):
  * Money is ALWAYS stored as integer paise. Never floats.
  * Every split must sum EXACTLY to the expense amount. No paisa is
    ever created or lost.
  * Leftover paise from an uneven division go to participants first in
    alphabetical order ("the paisa rule").
"""

from __future__ import annotations

from dataclasses import dataclass


class HisaabError(ValueError):
    """Raised for any invalid input to the ledger."""


@dataclass(frozen=True)
class Expense:
    """A single expense paid by one member on behalf of participants."""

    description: str
    amount_paise: int
    paid_by: str
    participants: tuple[str, ...]


@dataclass(frozen=True)
class Settlement:
    """A payment that helps clear the group's balances."""

    from_member: str
    to_member: str
    amount_paise: int


class Group:
    """A group of members sharing expenses (a hostel room, a trip)."""

    def __init__(self, name: str, members: list[str]):
        if not name.strip():
            raise HisaabError("Group name cannot be empty.")
        cleaned = [m.strip() for m in members if m.strip()]
        if len(cleaned) < 2:
            raise HisaabError("A group needs at least 2 members.")
        if len(set(cleaned)) != len(cleaned):
            raise HisaabError("Member names must be unique.")
        self.name = name.strip()
        self.members = cleaned
        self.expenses: list[Expense] = []

    # ------------------------------------------------------------------
    # Recording expenses
    # ------------------------------------------------------------------
    def add_expense(
        self,
        description: str,
        amount_paise: int,
        paid_by: str,
        participants: list[str] | None = None,
    ) -> Expense:
        """Record an expense, split equally among ``participants``.

        If ``participants`` is None, the expense is shared by all members.
        The payer may or may not be a participant (e.g. Amit pays for
        everyone else's chai but skips his own).
        """
        if not isinstance(amount_paise, int) or isinstance(amount_paise, bool):
            raise HisaabError("Amount must be an integer number of paise.")
        if amount_paise <= 0:
            raise HisaabError("Amount must be positive.")
        if paid_by not in self.members:
            raise HisaabError(f"Unknown member: {paid_by!r}")

        if participants is None:
            participants = list(self.members)
        participants = sorted(set(participants))
        if not participants:
            raise HisaabError("An expense needs at least one participant.")
        for p in participants:
            if p not in self.members:
                raise HisaabError(f"Unknown participant: {p!r}")

        expense = Expense(
            description=description.strip() or "(no description)",
            amount_paise=amount_paise,
            paid_by=paid_by,
            participants=tuple(participants),
        )
        self.expenses.append(expense)
        return expense

    # ------------------------------------------------------------------
    # Splitting logic
    # ------------------------------------------------------------------
    @staticmethod
    def split_of(expense: Expense) -> dict[str, int]:
        """Return each participant's share of an expense, in paise.

        Invariant: the shares sum EXACTLY to ``expense.amount_paise``.
        Leftover paise go to participants first in alphabetical order.
        """
        n = len(expense.participants)
        base = expense.amount_paise // n
        leftover = expense.amount_paise % n
        shares: dict[str, int] = {}
        for i, member in enumerate(sorted(expense.participants)):
            shares[member] = base + (1 if i < leftover else 0)
        return shares

    # ------------------------------------------------------------------
    # Balances and settlement
    # ------------------------------------------------------------------
    def balances(self) -> dict[str, int]:
        """Net position of each member in paise.

        Positive = should receive money. Negative = owes money.
        Invariant: all balances sum to exactly zero.
        """
        balances = {m: 0 for m in self.members}
        for expense in self.expenses:
            balances[expense.paid_by] += expense.amount_paise
            for member, share in self.split_of(expense).items():
                balances[member] -= share
        return balances

    def settlements(self) -> list[Settlement]:
        """A simple list of payments that clears all balances.

        Greedy approach: the biggest debtor pays the biggest creditor,
        repeat until everyone is at zero. Ties break alphabetically so
        the output is deterministic.
        """
        balances = self.balances()
        creditors = sorted(
            ((m, b) for m, b in balances.items() if b > 0),
            key=lambda x: (-x[1], x[0]),
        )
        debtors = sorted(
            ((m, -b) for m, b in balances.items() if b < 0),
            key=lambda x: (-x[1], x[0]),
        )
        settlements: list[Settlement] = []
        ci, di = 0, 0
        creditors = [[m, b] for m, b in creditors]
        debtors = [[m, b] for m, b in debtors]
        while ci < len(creditors) and di < len(debtors):
            creditor, owed = creditors[ci]
            debtor, owes = debtors[di]
            paid = min(owed, owes)
            settlements.append(
                Settlement(from_member=debtor, to_member=creditor, amount_paise=paid)
            )
            creditors[ci][1] -= paid
            debtors[di][1] -= paid
            if creditors[ci][1] == 0:
                ci += 1
            if debtors[di][1] == 0:
                di += 1
        return settlements


# ----------------------------------------------------------------------
# Money helpers (string <-> paise). No floats, ever.
# ----------------------------------------------------------------------
def rupees_to_paise(text: str) -> int:
    """Parse a rupee string like '120', '120.5' or '120.50' into paise."""
    text = text.strip().replace(",", "").lstrip("₹")
    if not text:
        raise HisaabError("Empty amount.")
    negative = text.startswith("-")
    if negative:
        raise HisaabError("Amount must be positive.")
    parts = text.split(".")
    if len(parts) > 2 or not all(p.isdigit() for p in parts if p != ""):
        raise HisaabError(f"Could not parse amount: {text!r}")
    whole = int(parts[0] or 0)
    frac = parts[1] if len(parts) == 2 else "0"
    if len(frac) > 2:
        raise HisaabError("Amounts cannot be smaller than one paisa.")
    frac_paise = int(frac.ljust(2, "0") or 0)
    return whole * 100 + frac_paise


def format_paise(paise: int) -> str:
    """Format paise as a rupee string, e.g. 12050 -> '₹120.50'."""
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    return f"{sign}₹{paise // 100}.{paise % 100:02d}"
