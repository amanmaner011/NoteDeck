import re
from dataclasses import dataclass, field
from datetime import date

MONTHS = {
    name: number
    for number, name in enumerate(
        [
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december",
        ],
        start=1,
    )
}

HEADER_RE = re.compile(r"^(\d{1,2})\s+([A-Za-z]+)(?:\s+[A-Za-z]+)?$")
EXPENSE_RE = re.compile(r"^(\d+)\s*rs\s+(.+)$", re.IGNORECASE)
SUMMARY_RE = re.compile(r"^--\s*(\d+(?:\s*\+\s*\d+)*)\s*$")

ROUNDING_TOLERANCE = 5  # rupees; daily totals in the notes are often rounded


@dataclass
class Expense:
    date: date
    amount: int
    description: str
    line_number: int


@dataclass
class DaySummary:
    date: date
    parts: list[int]

    @property
    def total(self) -> int:
        return sum(self.parts)


@dataclass
class UnparsedLine:
    line_number: int
    text: str


@dataclass
class Mismatch:
    date: date
    computed: int
    noted: int


@dataclass
class ParseResult:
    expenses: list[Expense] = field(default_factory=list)
    summaries: list[DaySummary] = field(default_factory=list)
    unparsed: list[UnparsedLine] = field(default_factory=list)
    mismatches: list[Mismatch] = field(default_factory=list)


def _parse_header(line: str, year: int) -> date | None:
    match = HEADER_RE.match(line)
    if not match:
        return None
    month = MONTHS.get(match.group(2).lower())
    if month is None:
        return None
    try:
        return date(year, month, int(match.group(1)))
    except ValueError:
        return None


def _find_mismatches(result: ParseResult) -> list[Mismatch]:
    totals: dict[date, int] = {}
    for expense in result.expenses:
        totals[expense.date] = totals.get(expense.date, 0) + expense.amount
    return [
        Mismatch(s.date, totals.get(s.date, 0), s.total)
        for s in result.summaries
        if abs(totals.get(s.date, 0) - s.total) > ROUNDING_TOLERANCE
    ]


def parse_notes(text: str, year: int) -> ParseResult:
    """Turn a Keep expense note into structured data. Pure function: no I/O."""
    result = ParseResult()
    current: date | None = None

    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue

        header = _parse_header(line, year)
        if header:
            current = header
            continue
        if current is None:
            continue  # title or text before the first date

        summary = SUMMARY_RE.match(line)
        if summary:
            parts = [int(p) for p in summary.group(1).split("+")]
            result.summaries.append(DaySummary(current, parts))
            continue

        match = EXPENSE_RE.match(line)
        if match:
            result.expenses.append(
                Expense(current, int(match.group(1)), match.group(2).strip(), line_number)
            )
        else:
            result.unparsed.append(UnparsedLine(line_number, line))

    result.mismatches = _find_mismatches(result)
    return result