"""Rounding to one decimal for labels and texts: halves go up (189.45 -> 189.5).

Python's own "%.1f" rounds the binary value of the number, so 189.45 becomes 189.4 but
61.85 becomes 61.9. This function rounds the decimal number as it is written (decision D24).
"""

from decimal import ROUND_HALF_UP, Decimal


def one_decimal(value):
    return str(Decimal(str(float(value))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
