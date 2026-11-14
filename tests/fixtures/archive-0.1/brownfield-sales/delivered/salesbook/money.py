"""Money is always an int number of cents. Never use float for amounts (rounding bugs in 0.1.0)."""
from decimal import Decimal, ROUND_HALF_UP


def to_cents(text: str) -> int:
    """'12.50', '12,50', '€12.50', '1,234.50' -> 1250 / 123450. Empty -> 0."""
    t = (text or "").strip().replace("€", "").replace("$", "").replace("£", "").replace(" ", "")
    if not t:
        return 0
    if "," in t and "." in t:
        t = t.replace(",", "")          # 1,234.50
    elif "," in t:
        t = t.replace(",", ".")         # 12,50 (EU decimal comma)
    return int((Decimal(t) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fmt(cents: int) -> str:
    return f"{cents / 100:.2f}"


def to_eur_cents(native_cents: int, units_per_eur: Decimal) -> int:
    """Native cents / units_per_eur, rounded once, half up, to whole EUR cents (NFR-001).

    970 at 0.80 -> 1213 (1212.5); 612 at 1.25 -> 490 (489.6).
    """
    return int((Decimal(native_cents) / units_per_eur).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
