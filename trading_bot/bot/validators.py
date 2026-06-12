"""
validators.py
-------------
All user-input validation lives here.
"""

from __future__ import annotations
import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,20}$")


class ValidationError(ValueError):
    """Raised when any user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Use uppercase letters only, e.g. BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str | float) -> float:
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number, e.g. 0.01."
        )
    if qty <= 0:
        raise ValidationError(
            f"Quantity must be greater than zero. Got: {qty}."
        )
    return qty


def validate_price(price: str | float | None, order_type: str) -> float | None:
    """
    Validate the limit price field.

    Rules:
    - MARKET orders:     price not needed, ignored.
    - STOP_MARKET orders: price is optional (stop-price is used as the limit price).
    - LIMIT orders:      price is REQUIRED and must be > 0.
    """
    # For MARKET and STOP_MARKET, price is not required
    if order_type in ("MARKET", "STOP_MARKET"):
        if price is None or str(price).strip() == "":
            return None

    # For LIMIT, price is required
    if price is None or str(price).strip() == "":
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid price '{price}'. Must be a positive number, e.g. 30000.50."
        )

    if p <= 0:
        raise ValidationError(
            f"Price must be greater than zero. Got: {p}."
        )

    return p


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
) -> dict:
    """Run all validators and return clean normalised values."""
    errors: list[str] = []
    results: dict = {}

    for field, validator, args in [
        ("symbol",     validate_symbol,     (symbol,)),
        ("side",       validate_side,       (side,)),
        ("order_type", validate_order_type, (order_type,)),
        ("quantity",   validate_quantity,   (quantity,)),
    ]:
        try:
            results[field] = validator(*args)
        except ValidationError as exc:
            errors.append(f"  • {field}: {exc}")

    clean_order_type = results.get("order_type", order_type)
    try:
        results["price"] = validate_price(price, clean_order_type)
    except ValidationError as exc:
        errors.append(f"  • price: {exc}")

    if errors:
        raise ValidationError("Input validation failed:\n" + "\n".join(errors))

    return results