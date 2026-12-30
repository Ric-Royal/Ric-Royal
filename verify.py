"""A small public companion to PressureML. All prices are fictional."""

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class Quote:
    ref: str
    item: str
    market: str
    unit: str
    day: date
    price: Decimal


def check(start: Quote, end: Quote, claimed: str) -> dict:
    """Verify the signed percentage using the precision printed by the writer."""
    refs = [start.ref, end.ref]
    if (start.item, start.market, start.unit) != (end.item, end.market, end.unit):
        return {"status": "hold", "refs": refs, "reason": "Incompatible price series"}
    if not (start.price.is_finite() and end.price.is_finite()
            and start.price > 0 and end.price >= 0 and start.day < end.day):
        return {"status": "hold", "refs": refs, "reason": "Check dates and price data"}
    stated = Decimal(claimed)
    if not stated.is_finite() or not -6 <= stated.as_tuple().exponent <= 0:
        raise ValueError("Expected a signed percentage with up to six decimal places")
    actual = (end.price - start.price) * 100 / start.price
    rounded = actual.quantize(stated, rounding=ROUND_HALF_UP)
    # A slight decline and a slight rise may both round to zero.
    same_direction = stated.is_signed() == actual.is_signed() or actual == 0
    return {"status": "match" if rounded == stated and same_direction else "review",
            "refs": refs, "printed_pct": claimed, "computed_pct": str(rounded),
            "calculation": f"({end.price} - {start.price}) x 100 / {start.price}",
            "direction": "fall" if actual < 0 else "rise" if actual > 0 else "flat"}


A = Quote("M01", "maize", "North", "KES/kg", date(2025, 1, 1), Decimal("40"))
B = Quote("M02", "maize", "North", "KES/kg", date(2025, 2, 1), Decimal("48"))
C = Quote("M03", "maize", "South", "KES/kg", date(2025, 2, 1), Decimal("44"))

if __name__ == "__main__":
    print(json.dumps([check(A, B, "10"), check(A, B, "20"), check(A, C, "10")], indent=2))
