"""
BusinessPulse 360: Formatting Utilities
Consistent representation of currency, percentages, counts, and dates.
"""

from typing import Optional, Union


def format_currency(value: Optional[Union[int, float]]) -> str:
    """Formats numeric value as US Dollar currency string."""
    if value is None or (isinstance(value, float) and (value != value)):  # NaN check
        return "$0.00"
    return f"${value:,.2f}"


def format_percent(value: Optional[Union[int, float]], show_sign: bool = False) -> str:
    """Formats numeric value as percentage string."""
    if value is None or (isinstance(value, float) and (value != value)):
        return "0.0%"
    sign = "+" if show_sign and value > 0 else ""
    return f"{sign}{value:.1f}%"


def format_number(value: Optional[Union[int, float]]) -> str:
    """Formats integer or float with thousand-separators."""
    if value is None or (isinstance(value, float) and (value != value)):
        return "0"
    return f"{value:,}"
