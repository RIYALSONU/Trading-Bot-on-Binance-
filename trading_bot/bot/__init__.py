"""
bot/__init__.py
---------------
Makes the /bot directory a Python package.

This file can be empty, but we use it to expose a clean public API
so other files can import like:
    from bot import BinanceClient
instead of:
    from bot.client import BinanceClient
"""

from .client import BinanceClient, BinanceClientError
from .orders import place_order
from .validators import ValidationError, validate_all

__all__ = [
    "BinanceClient",
    "BinanceClientError",
    "ValidationError",
    "place_order",
    "validate_all",
]
