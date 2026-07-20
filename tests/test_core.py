"""Tests for hisaab.core.

The two invariants this project lives by:
  1. The shares of any expense sum EXACTLY to the expense amount.
  2. All balances always sum to exactly zero.
"""

import pytest

from hisaab.core import Group, HisaabError, format_paise, rupees_to_paise


@pytest.fixture
def room() -> Group:
    return Group("Room 214", ["amit", "priya", "ravi"])


# ----------------------------------------------------------------------
# Splitting
# ----------------------------------------------------------------------
def test_equal_split_shares_sum_to_total(room: Group) -> None:
    # ₹100 among 3 people does not divide evenly — no paisa may vanish.
    expense = room.add_expense("Auto to station", 10000, "amit")
    shares = Group.split_of(expense)
    assert sum(shares.values()) == 10000


def test_leftover_paise_go_alphabetically_first(room: Group) -> None:
    # ₹100.00 / 3 = ₹33.33 base with 1 paisa left over -> amit gets it.
    expense = room.add_expense("Auto to station", 10000, "amit")
    shares = Group.split_of(expense)
    assert shares == {"amit": 3334, "priya": 3333, "ravi": 3333}


def test_split_among_subset_only(room: Group) -> None:
    # Priya pays for chai for amit and ravi only; she is not a participant.
    expense = room.add_expense("Chai", 3000, "priya", ["amit", "ravi"])
    shares = Group.split_of(expense)
    assert shares == {"amit": 1500, "ravi": 1500}
    assert "priya" not in shares


# ----------------------------------------------------------------------
# Balances
# ----------------------------------------------------------------------
def test_balances_sum_to_zero(room: Group) -> None:
    room.add_expense("Mess bill", 120000, "amit")
    room.add_expense("Chai", 4500, "priya", ["amit", "ravi"])
    room.add_expense("Movie", 75000, "ravi")
    assert sum(room.balances().values()) == 0


def test_payer_for_others_is_owed_full_amount(room: Group) -> None:
    room.add_expense("Chai", 3000, "priya", ["amit", "ravi"])
    balances = room.balances()
    assert balances["priya"] == 3000
    assert balances["amit"] == -1500
    assert balances["ravi"] == -1500


# ----------------------------------------------------------------------
# Settlements
# ----------------------------------------------------------------------
def test_settlements_clear_all_balances(room: Group) -> None:
    room.add_expense("Mess bill", 120000, "amit")
    room.add_expense("Snacks", 30000, "priya")
    balances = room.balances()
    for s in room.settlements():
        balances[s.from_member] += s.amount_paise
        balances[s.to_member] -= s.amount_paise
    assert all(b == 0 for b in balances.values())


def test_settlements_empty_when_already_settled(room: Group) -> None:
    assert room.settlements() == []


# ----------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------
def test_unknown_payer_rejected(room: Group) -> None:
    with pytest.raises(HisaabError):
        room.add_expense("Chai", 1000, "kiran")


def test_unknown_participant_rejected(room: Group) -> None:
    with pytest.raises(HisaabError):
        room.add_expense("Chai", 1000, "amit", ["kiran"])


def test_non_positive_amount_rejected(room: Group) -> None:
    with pytest.raises(HisaabError):
        room.add_expense("Chai", 0, "amit")


def test_group_needs_two_members() -> None:
    with pytest.raises(HisaabError):
        Group("Solo", ["amit"])


# ----------------------------------------------------------------------
# Money parsing / formatting
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "text,expected",
    [("120", 12000), ("120.5", 12050), ("120.50", 12050), ("₹99.99", 9999), ("0.01", 1)],
)
def test_rupees_to_paise(text: str, expected: int) -> None:
    assert rupees_to_paise(text) == expected


def test_rupees_to_paise_rejects_junk() -> None:
    with pytest.raises(HisaabError):
        rupees_to_paise("12.345")
    with pytest.raises(HisaabError):
        rupees_to_paise("abc")


def test_format_paise() -> None:
    assert format_paise(12050) == "₹120.50"
    assert format_paise(-99) == "-₹0.99"
