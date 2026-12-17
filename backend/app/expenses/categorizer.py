import re
from dataclasses import dataclass

FALLBACK = "Other"


@dataclass(frozen=True)
class Rule:
    keyword: str
    category: str
    is_fixed: bool = False


# Order matters: the first matching rule wins.
DEFAULT_RULES: list[Rule] = [
    # Fixed / recurring
    Rule("rent", "Rent", True),
    Rule("emi", "Loan EMI", True),
    Rule("sip", "Investment", True),
    Rule("gym", "Health & fitness", True),
    Rule("recharge", "Bills", True),
    Rule("electricity", "Bills", True),
    # Money sent to people
    Rule("phonepe", "Transfers"),
    Rule("gpay", "Transfers"),
    Rule("debit card", "Transfers"),
    # Platforms that mean delivered food (before generic food words)
    Rule("zomato", "Food delivery"),
    Rule("swiggy", "Food delivery"),
    # Transport
    Rule("ticket", "Transport"),
    Rule("petrol", "Transport"),
    Rule("rapido", "Transport"),
    Rule("uber", "Transport"),
    Rule("auto", "Transport"),
    Rule("bike washing", "Transport"),
    # Personal care (before shopping platforms like Zepto)
    Rule("haircut", "Personal care"),
    Rule("soap", "Personal care"),
    Rule("perfume", "Personal care"),
    Rule("toothpaste", "Personal care"),
    # Shopping
    Rule("flipkart", "Shopping"),
    Rule("zepto", "Shopping"),
    Rule("mobile", "Shopping"),
    Rule("bedsheet", "Shopping"),
    # Drinks and snacks
    Rule("sting", "Drinks & snacks"),
    Rule("soda", "Drinks & snacks"),
    Rule("juice", "Drinks & snacks"),
    Rule("spirit", "Drinks & snacks"),
    Rule("mountain deu", "Drinks & snacks"),
    Rule("bislery", "Drinks & snacks"),
    Rule("milkshake", "Drinks & snacks"),
    Rule("coffee", "Drinks & snacks"),
    Rule("chips", "Drinks & snacks"),
    Rule("icecream", "Drinks & snacks"),
    Rule("samosa", "Drinks & snacks"),
    # Eating out
    Rule("thali", "Eating out"),
    Rule("biryani", "Eating out"),
    Rule("pulao", "Eating out"),
    Rule("noodles", "Eating out"),
    Rule("momos", "Eating out"),
    Rule("dosa", "Eating out"),
    Rule("paav", "Eating out"),
    Rule("daal bati", "Eating out"),
    Rule("rice", "Eating out"),
    Rule("paratha", "Eating out"),
    Rule("halim", "Eating out"),
    Rule("puri bhaji", "Eating out"),
    Rule("chapati", "Eating out"),
    Rule("pohe", "Eating out"),
    Rule("kabab", "Eating out"),
    Rule("subway", "Eating out"),
]


def categorize(description: str, rules: list[Rule] | None = None) -> tuple[str, bool]:
    """Return (category, is_fixed) for an expense description. Pure function."""
    text = description.lower()
    for rule in rules if rules is not None else DEFAULT_RULES:
        if re.search(rf"\b{re.escape(rule.keyword)}\b", text):
            return rule.category, rule.is_fixed
    return FALLBACK, False
