"""Money and rounding.

All money inside the engine is an ``int`` number of **tenths of a credit** ("deci-credits"), so cash, debt and
trade totals are exact and conservation can be checked with ``==``. The public API reports credits as numbers
with at most one decimal (``to_credits``) and accepts credit amounts that are exact multiples of 0.1.

Rounding is half-up everywhere (never Python's banker's ``round``) and is done with ``decimal.Decimal`` when a
rate is involved, so results do not depend on float representation of the rate.
"""
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP
from fractions import Fraction
import math

TENTHS = 10


def to_credits(tenths):
    """deci-credits (int) -> credits (float with at most one decimal)."""
    return tenths / TENTHS


def from_credits(value):
    """credits (int/float/str) -> deci-credits. Raises ValueError unless the value is an exact multiple of 0.1."""
    if isinstance(value, bool):
        raise ValueError("amount must be a number")
    d = Decimal(str(value)) * TENTHS
    if d != d.to_integral_value():
        raise ValueError(f"amount {value} is not a multiple of 0.1 credit")
    return int(d)


def half_up(x):
    """Round a Decimal/Fraction/int to the nearest int, ties away from zero for positives (half-up)."""
    if isinstance(x, Fraction):
        x = Decimal(x.numerator) / Decimal(x.denominator)
    return int(Decimal(x).to_integral_value(rounding=ROUND_HALF_UP))


def floor_dec(x):
    return int(Decimal(x).to_integral_value(rounding=ROUND_FLOOR))


def dec(rate):
    """Exact decimal of a configured rate (via its shortest repr)."""
    return Decimal(repr(rate)) if isinstance(rate, float) else Decimal(rate)


def mul_rate(tenths, rate):
    """tenths x rate, rounded half-up to tenths."""
    return half_up(Decimal(tenths) * dec(rate))


def round_price(value, rule):
    """Round a positive float local price to deci-credits using the configured rule (OP-ECON-08, provisional).

    rule = {"threshold": 100, "step_below": 0.1, "step_at_or_above": 1}. Half-up on the step.
    """
    if not (value > 0 and math.isfinite(value)):
        raise ValueError(f"non-positive or non-finite price {value!r}")
    step = rule["step_below"] if value < rule["threshold"] else rule["step_at_or_above"]
    step_t = from_credits(step)
    units = half_up(Decimal(repr(value)) * TENTHS / step_t)
    return max(step_t, units * step_t)
