"""
orders.py
---------
Sits between the CLI and the BinanceClient.

Responsibility:
  1. Call the client to place an order.
  2. Parse the response into a clean, human-readable summary.
  3. Print that summary to the terminal in a friendly format.

Why not put this in client.py?
  client.py only knows how to TALK to Binance.
  orders.py knows what to DO with the response.
  Separating them keeps each file focused on one job.
"""

from __future__ import annotations

from typing import Any

from .client import BinanceClient, BinanceClientError
from .logging_config import setup_logger
from .validators import ValidationError, validate_all

logger = setup_logger("orders")


# ── ANSI colour helpers (makes terminal output look 🔥 professional) ─────────

class Color:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    GREEN  = "\033[92m"
    RED    = "\033[91m"
    CYAN   = "\033[96m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    DIM    = "\033[2m"


def _c(text: str, *codes: str) -> str:
    """Wrap text in ANSI colour codes."""
    return "".join(codes) + str(text) + Color.RESET


# ── Pretty-print helpers ──────────────────────────────────────────────────────

def _print_divider(char: str = "─", width: int = 60) -> None:
    print(_c(char * width, Color.DIM))


def _print_section(title: str) -> None:
    _print_divider()
    print(_c(f"  {title}", Color.BOLD, Color.CYAN))
    _print_divider()


def _print_row(label: str, value: Any, colour: str = "") -> None:
    label_str = f"  {label:<22}"          # left-align label in 22 chars
    value_str = _c(str(value), colour) if colour else str(value)
    print(f"{label_str} {value_str}")


def print_order_summary(params: dict) -> None:
    """
    Print a human-readable summary of what the bot is ABOUT TO DO.

    Called BEFORE the API request so the user can see the intent.
    """
    _print_section("📋  ORDER REQUEST SUMMARY")
    _print_row("Symbol",     params["symbol"],     Color.BOLD)
    _print_row("Side",       params["side"],
               Color.GREEN if params["side"] == "BUY" else Color.RED)
    _print_row("Order Type", params["order_type"], Color.YELLOW)
    _print_row("Quantity",   params["quantity"])
    if params.get("price"):
        _print_row("Limit Price", f"${params['price']:,.2f}")
    if params.get("stop_price"):
        _print_row("Stop Price",  f"${params['stop_price']:,.2f}")
    _print_divider()
    print()


def print_order_result(response: dict) -> None:
    """
    Print the Binance API response in a clean, readable format.

    Interesting fields from Binance response:
        orderId      – unique ID for this order
        status       – NEW, FILLED, PARTIALLY_FILLED, CANCELLED
        executedQty  – how much was actually traded
        avgPrice     – the average price it was filled at (MARKET orders)
        price        – the limit price (LIMIT orders)
        origQty      – the original quantity requested
    """
    _print_section("✅  ORDER RESPONSE")

    status = response.get("status", "UNKNOWN")
    status_colour = Color.GREEN if status in ("FILLED", "NEW") else Color.YELLOW

    _print_row("Order ID",       response.get("orderId", "—"))
    _print_row("Status",         status, status_colour)
    _print_row("Symbol",         response.get("symbol", "—"))
    _print_row("Side",           response.get("side", "—"))
    _print_row("Type",           response.get("type", "—"))
    _print_row("Orig Quantity",  response.get("origQty", "—"))
    _print_row("Executed Qty",   response.get("executedQty", "0"))

    avg_price = response.get("avgPrice")
    if avg_price and float(avg_price) > 0:
        _print_row("Avg Fill Price", f"${float(avg_price):,.2f}", Color.CYAN)

    limit_price = response.get("price")
    if limit_price and float(limit_price) > 0:
        _print_row("Limit Price",    f"${float(limit_price):,.2f}", Color.CYAN)

    _print_row("Time in Force",  response.get("timeInForce", "—"))
    _print_row("Created At",     response.get("updateTime", "—"))
    _print_divider()


def print_success(message: str) -> None:
    print(_c(f"\n  🎉  {message}\n", Color.GREEN, Color.BOLD))


def print_failure(message: str) -> None:
    print(_c(f"\n  ❌  {message}\n", Color.RED, Color.BOLD))


# ── Core order placement function ─────────────────────────────────────────────

def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
    stop_price: float | str | None = None,
) -> dict[str, Any] | None:
    """
    Validate inputs, print a summary, place the order, and display results.

    This is the MAIN function called by cli.py.

    Returns:
        The raw Binance response dict on success, or None on failure.
    """
    # ── Step 1: Validate all user inputs ─────────────────────────────────────
    logger.info("Validating order inputs…")
    try:
        clean = validate_all(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print_failure(str(exc))
        return None

    # Add stop_price to the clean dict for display purposes
    clean_stop = None
    if stop_price is not None:
        try:
            clean_stop = float(stop_price)
            if clean_stop <= 0:
                raise ValueError
        except (ValueError, TypeError):
            print_failure(f"Invalid stop price '{stop_price}'. Must be a positive number.")
            return None
        clean["stop_price"] = clean_stop

    # ── Step 2: Print what we are about to do ─────────────────────────────────
    print_order_summary(clean)

    # ── Step 3: Send the order to Binance ─────────────────────────────────────
    logger.info(
        "Sending order: %s %s %s qty=%s",
        clean["side"], clean["order_type"], clean["symbol"], clean["quantity"],
    )
    try:
        response = client.place_order(
            symbol=clean["symbol"],
            side=clean["side"],
            order_type=clean["order_type"],
            quantity=clean["quantity"],
            price=clean.get("price"),
            stop_price=clean_stop,
        )
    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        print_failure(f"Order failed: {exc}")
        return None

    # ── Step 4: Display the result ─────────────────────────────────────────────
    logger.info("Order response: %s", response)
    print_order_result(response)
    print_success(
        f"Order placed successfully! ID: {response.get('orderId')} | Status: {response.get('status')}"
    )

    return response
