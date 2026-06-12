"""
cli.py
------
The program's entry point — what you actually run from the terminal.

This file:
  1. Reads your API credentials from environment variables (safe — no hardcoding!)
  2. Parses command-line arguments (what the user typed)
  3. Connects to Binance
  4. Calls orders.place_order() to do the real work

Usage examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500

  # Stop-Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000

  # Interactive menu (no arguments needed)
  python cli.py --interactive
"""

from __future__ import annotations

import argparse
import os
import sys
from dotenv import load_dotenv
load_dotenv()

# Add the project root to the Python path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import (
    Color,
    _c,
    _print_divider,
    _print_section,
    place_order,
)

logger = setup_logger("cli")

# ── Banner ─────────────────────────────────────────────────────────────────────

BANNER = f"""
{Color.CYAN}{Color.BOLD}
  ╔══════════════════════════════════════════╗
  ║     🚀  Binance Futures Trading Bot      ║
  ║         Testnet (USDT-M)                 ║
  ╚══════════════════════════════════════════╝
{Color.RESET}"""


# ── Credential loader ──────────────────────────────────────────────────────────

def load_credentials() -> tuple[str, str]:
    """
    Load API credentials from environment variables.

    WHY environment variables?
      Hardcoding secrets in source code is dangerous:
        ✘  They end up in git history forever.
        ✘  Anyone who reads your code sees them.
      Environment variables stay on YOUR machine only.

    How to set them (once, before running):
      Linux/macOS (add to ~/.bashrc or ~/.zshrc for persistence):
        export BINANCE_API_KEY="your_key_here"
        export BINANCE_API_SECRET="your_secret_here"

      Windows Command Prompt:
        set BINANCE_API_KEY=your_key_here
        set BINANCE_API_SECRET=your_secret_here

      Windows PowerShell:
        $env:BINANCE_API_KEY="your_key_here"
        $env:BINANCE_API_SECRET="your_secret_here"
    """
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print(_c(
            "\n  ❌  Error: BINANCE_API_KEY and BINANCE_API_SECRET environment "
            "variables are not set.\n"
            "     See README.md → 'Setup' for instructions.\n",
            Color.RED, Color.BOLD,
        ))
        sys.exit(1)

    return api_key, api_secret


# ── Interactive menu ──────────────────────────────────────────────────────────

def interactive_mode(client: BinanceClient) -> None:
    """
    A friendly guided prompt for users who prefer menus over flags.

    Bonus feature: enhanced CLI UX with menus, prompts, and validation messages.
    """
    print(_c("\n  📟  Interactive Order Entry\n", Color.CYAN, Color.BOLD))

    def prompt(label: str, options: list[str] | None = None, default: str = "") -> str:
        """Ask the user for input with optional choice list and default."""
        if options:
            choices = " / ".join(_c(o, Color.YELLOW) for o in options)
            hint = f"  [{choices}]"
        else:
            hint = f"  [default: {default}]" if default else ""

        while True:
            value = input(f"  {label}{hint}: ").strip()
            if not value and default:
                return default
            if options and value.upper() not in [o.upper() for o in options]:
                print(_c(f"  ⚠  Please enter one of: {', '.join(options)}", Color.YELLOW))
                continue
            if value:
                return value.upper() if options else value
            print(_c("  ⚠  This field is required.", Color.YELLOW))

    symbol     = prompt("Symbol (e.g. BTCUSDT)").upper()
    side       = prompt("Side",       options=["BUY", "SELL"])
    order_type = prompt("Order Type", options=["MARKET", "LIMIT", "STOP_MARKET"])
    quantity   = prompt("Quantity (e.g. 0.01)")

    price      = None
    stop_price = None

    if order_type == "LIMIT":
        price = prompt("Limit Price (e.g. 30000)")
    elif order_type == "STOP_MARKET":
        stop_price = prompt("Stop Price (e.g. 65000)")

    print()
    place_order(
        client=client,
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """
    Define all command-line flags the user can pass.

    argparse is Python's built-in argument parser.
    It automatically generates help text (run with --help to see it).
    """
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Binance Futures Testnet Trading Bot — place orders from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500

  Stop-Market BUY (Bonus):
    python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000

  Interactive mode:
    python cli.py --interactive
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        type=str,
        help="Trading pair symbol, e.g. BTCUSDT, ETHUSDT.",
    )
    parser.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL"],
        help="Order direction: BUY or SELL.",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        type=str,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET.",
    )
    parser.add_argument(
        "--quantity", "-q",
        type=float,
        help="Quantity to trade (e.g. 0.01 for 0.01 BTC).",
    )
    parser.add_argument(
        "--price", "-p",
        type=float,
        default=None,
        help="Limit price (required for LIMIT orders).",
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        dest="stop_price",
        help="Stop trigger price (required for STOP_MARKET orders).",
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Launch interactive menu mode (guided prompts).",
    )
    parser.add_argument(
        "--ping",
        action="store_true",
        help="Ping Binance Testnet to check connectivity, then exit.",
    )

    return parser


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    print(BANNER)

    # Load credentials (exits with a helpful message if not set)
    api_key, api_secret = load_credentials()

    # Connect to Binance
    logger.info("Initialising Binance client…")
    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
    except ValueError as exc:
        print(_c(f"\n  ❌  {exc}\n", Color.RED))
        sys.exit(1)

    # Parse what the user typed
    parser = build_parser()
    args   = parser.parse_args()

    # ── --ping mode ───────────────────────────────────────────────────────────
    if args.ping:
        ok = client.ping()
        if ok:
            print(_c("  ✅  Binance Testnet is reachable.\n", Color.GREEN, Color.BOLD))
        else:
            print(_c("  ❌  Could not reach Binance Testnet. Check your connection.\n", Color.RED))
        sys.exit(0 if ok else 1)

    # ── --interactive mode ────────────────────────────────────────────────────
    if args.interactive:
        interactive_mode(client)
        sys.exit(0)

    # ── Direct flag mode ──────────────────────────────────────────────────────
    # All four core flags are required when not in interactive mode
    required = {"symbol": args.symbol, "side": args.side,
                "order_type": args.order_type, "quantity": args.quantity}
    missing = [name for name, val in required.items() if val is None]

    if missing:
        print(_c(
            f"\n  ❌  Missing required argument(s): {', '.join('--' + m.replace('_', '-') for m in missing)}\n"
            "     Run  python cli.py --help  for usage.\n"
            "     Or use  python cli.py --interactive  for guided mode.\n",
            Color.RED,
        ))
        sys.exit(1)

    place_order(
        client=client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
    )


if __name__ == "__main__":
    main()
