from collections import defaultdict
from pathlib import Path

from app.expenses.categorizer import categorize
from app.expenses.parser import parse_notes

FIXTURE = Path(__file__).parent / "fixtures" / "november_2026.txt"


def test_delivery_platform_beats_food_word():
    assert categorize("Andra Pulao-Chicken curry Zomato") == ("Food delivery", False)


def test_fixed_items():
    assert categorize("November Room Rent") == ("Rent", True)
    assert categorize("Education Loan Emi") == ("Loan EMI", True)


def test_whole_word_matching():
    assert categorize("Premium plan") == ("Other", False)


def test_unknown_falls_back_to_other():
    assert categorize("Fevikick") == ("Other", False)


def test_custom_rules_override_defaults():
    from app.expenses.categorizer import Rule

    rules = [Rule("sting", "Energy drinks")]
    assert categorize("sting", rules) == ("Energy drinks", False)


def test_november_category_totals():
    result = parse_notes(FIXTURE.read_text(encoding="utf-8"), year=2026)
    totals: dict[str, int] = defaultdict(int)
    for e in result.expenses:
        totals[categorize(e.description)[0]] += e.amount
    assert totals["Other"] == 293
    assert totals["Food delivery"] == 2220
    assert totals["Rent"] == 6000