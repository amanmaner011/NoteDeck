from datetime import date
from pathlib import Path

from app.expenses.parser import parse_notes

FIXTURE = Path(__file__).parent / "fixtures" / "november_2026.txt"

SAMPLE = """Expenses November 2026
01 November Sunday
1000 rs Monthly SIP
215 rs Train Ticket Daund - Kalyan
20 rs sting
15 rs Local Ticket Kalyan - Ghansoli
170 rs Fish bowl - Zomato
--420 + 1000
05 November Thursday
rs Chicken Fried Noodles, Lolipop, Spirit
280 rs Bangda Thali Torna Mutton Zomato
--280
07 November Saturday
--00
"""


def test_parses_expenses_with_dates():
    result = parse_notes(SAMPLE, year=2026)
    first = result.expenses[0]
    assert first.date == date(2026, 11, 1)
    assert first.amount == 1000
    assert first.description == "Monthly SIP"
    assert len(result.expenses) == 6


def test_summary_parts_and_total():
    result = parse_notes(SAMPLE, year=2026)
    nov1 = result.summaries[0]
    assert nov1.parts == [420, 1000]
    assert nov1.total == 1420


def test_line_without_amount_is_unparsed():
    result = parse_notes(SAMPLE, year=2026)
    assert len(result.unparsed) == 1
    assert "Chicken Fried Noodles" in result.unparsed[0].text


def test_empty_day():
    result = parse_notes(SAMPLE, year=2026)
    assert result.summaries[-1].date == date(2026, 11, 7)
    assert result.summaries[-1].total == 0


def test_matching_days_have_no_mismatch():
    assert parse_notes(SAMPLE, year=2026).mismatches == []


def test_mismatch_is_reported():
    text = "01 November Sunday\n100 rs Dosa\n--90\n"
    mismatches = parse_notes(text, year=2026).mismatches
    assert len(mismatches) == 1
    assert mismatches[0].computed == 100
    assert mismatches[0].noted == 90


def test_rounding_gap_is_not_a_mismatch():
    text = "01 November Sunday\n100 rs Dosa\n--103\n"
    assert parse_notes(text, year=2026).mismatches == []


def test_real_november_notes():
    result = parse_notes(FIXTURE.read_text(encoding="utf-8"), year=2026)
    assert len(result.expenses) == 171
    assert sum(e.amount for e in result.expenses) == 51501
    assert len(result.summaries) == 30
    assert [u.text for u in result.unparsed] == [
        "rs Chicken Fried Noodles, Lolipop, Spirit"
    ]
    assert [m.date for m in result.mismatches] == [date(2026, 11, 5)]