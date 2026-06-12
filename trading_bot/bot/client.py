"""
client.py
---------
The ONLY file that talks directly to Binance's API.

Configured for Binance SPOT Testnet (testnet.binance.vision)
as a fallback for regions where the Futures Testnet is inaccessible.
The logic is identical — only the base URL and endpoints differ.
"""

from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any

import requests

from .logging_config import setup_logger

logger = setup_logger("client")

# ── Binance Spot Testnet base URL ─────────────────────────────────────────────
BASE_URL = "https://testnet.binance.vision"


class BinanceClientError(Exception):
    """Raised when Binance returns an error response (4xx / 5xx)."""


class BinanceClient:
    """
    A thin wrapper around Binance Spot Testnet REST API.
    """

    def __init__(self, api_key: str, api_secret: str) -> None:
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self._api_key = api_key
        self._api_secret = api_secret

        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/json",
            }
        )
        logger.info("BinanceClient initialised (Testnet: %s)", BASE_URL)

    def _sign(self, params: dict) -> dict:
        """Add timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(self, endpoint: str, params: dict) -> dict[str, Any]:
        """Sign params, send POST, return parsed JSON."""
        signed_params = self._sign(params)
        url = f"{BASE_URL}{endpoint}"

        logger.debug("POST %s | params: %s", url,
                     {k: v for k, v in signed_params.items() if k != "signature"})

        try:
            response = self._session.post(url, params=signed_params, timeout=10)
        except requests.exceptions.ConnectionError:
            raise BinanceClientError(
                "Network error: Could not reach Binance Testnet. Check your internet connection."
            )
        except requests.exceptions.Timeout:
            raise BinanceClientError(
                "Request timed out. Binance Testnet did not respond within 10 seconds."
            )

        logger.debug("Response HTTP %s: %s", response.status_code, response.text[:500])

        try:
            data = response.json()
        except ValueError:
            raise BinanceClientError(
                f"Binance returned non-JSON response (HTTP {response.status_code}): {response.text[:200]}"
            )

        if not response.ok:
            code = data.get("code", response.status_code)
            msg  = data.get("msg", "Unknown error")
            logger.error("Binance API error %s: %s", code, msg)
            raise BinanceClientError(f"Binance API error [{code}]: {msg}")

        return data

    def _get(self, endpoint: str, params: dict | None = None) -> dict[str, Any]:
        """Send an unsigned GET request."""
        url = f"{BASE_URL}{endpoint}"
        logger.debug("GET %s | params: %s", url, params)

        try:
            response = self._session.get(url, params=params or {}, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as exc:
            raise BinanceClientError(f"Network error on GET {endpoint}: {exc}") from exc

    def ping(self) -> bool:
        """Check if Binance Testnet is reachable."""
        try:
            self._get("/api/v3/ping")
            logger.info("Binance Testnet ping: OK ✓")
            return True
        except BinanceClientError:
            logger.warning("Binance Testnet ping: FAILED")
            return False

    def get_server_time(self) -> int:
        """Return Binance server time in milliseconds."""
        data = self._get("/api/v3/time")
        return data["serverTime"]

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """
        Place an order on Binance Spot Testnet.

        Spot testnet supports: MARKET, LIMIT, STOP_LOSS_LIMIT
        """
        # Spot API uses 'STOP_LOSS_LIMIT' instead of 'STOP_MARKET'
        api_order_type = order_type
        if order_type == "STOP_MARKET":
            api_order_type = "STOP_LOSS_LIMIT"

        params: dict[str, Any] = {
            "symbol":   symbol,
            "side":     side,
            "type":     api_order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise BinanceClientError("LIMIT orders require a price.")
            params["price"]       = price
            params["timeInForce"] = time_in_force

        elif order_type == "STOP_MARKET":
            if stop_price is None:
                raise BinanceClientError("STOP_MARKET orders require a stopPrice.")
            if price is None:
                price = stop_price  # use stop as limit price if not provided
            params["price"]       = price
            params["stopPrice"]   = stop_price
            params["timeInForce"] = time_in_force

        logger.info(
            "Placing %s %s order → %s qty=%s price=%s",
            side, order_type, symbol, quantity, price or stop_price or "MARKET",
        )

        result = self._post("/api/v3/order", params)
        logger.info("Order placed successfully. orderId=%s status=%s",
                    result.get("orderId"), result.get("status"))
        return result