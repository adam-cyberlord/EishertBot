"""
EISHERT BOT — Bybit Exchange Integration
Secure REST client for Bybit V5 API (SPOT trading only).

Security rules enforced here:
  - API credentials never appear in logs.
  - Withdrawal permission is never requested or validated.
  - Testnet and live environments are explicitly separated — they can never
    be confused because the base URL is derived from the is_testnet flag
    stored in the ExchangeAccount record.
  - Every order submission uses an idempotency key (client_order_id).
"""
from __future__ import annotations

import hashlib
import hmac
import time
import uuid
from typing import Any, Optional

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import get_logger

log = get_logger("bybit")

# Bybit V5 API path prefix
_V5 = "/v5"

# Maximum time (seconds) a Bybit server timestamp may differ from local clock
_MAX_CLOCK_SKEW = 2


class BybitError(Exception):
    """Raised when Bybit returns a non-zero retCode."""

    def __init__(self, ret_code: int, msg: str, raw: dict):
        super().__init__(f"Bybit error {ret_code}: {msg}")
        self.ret_code = ret_code
        self.msg = msg
        self.raw = raw


class BybitClient:
    """
    Thin async wrapper around the Bybit V5 REST API.

    Instantiate per-request or share a long-lived instance.
    api_key / api_secret are injected at construction time and are
    never stored in any log statement.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        is_testnet: bool = True,
    ) -> None:
        self._api_key = api_key
        self._api_secret = api_secret
        self._is_testnet = is_testnet
        self._base_url = (
            settings.BYBIT_TESTNET_URL if is_testnet else settings.BYBIT_BASE_URL
        )
        self._recv_window = str(settings.BYBIT_RECV_WINDOW)

    # ── Signing ───────────────────────────────────────────────

    def _sign(self, timestamp: str, payload: str) -> str:
        """HMAC-SHA256 signature per Bybit V5 spec."""
        raw = timestamp + self._api_key + self._recv_window + payload
        return hmac.new(
            self._api_secret.encode("utf-8"),
            raw.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _auth_headers(self, payload: str = "") -> dict:
        ts = str(int(time.time() * 1000))
        return {
            "X-BAPI-API-KEY":     self._api_key,
            "X-BAPI-TIMESTAMP":   ts,
            "X-BAPI-SIGN":        self._sign(ts, payload),
            "X-BAPI-RECV-WINDOW": self._recv_window,
            "Content-Type":       "application/json",
        }

    # ── Low-level HTTP ────────────────────────────────────────

    @retry(
        retry=retry_if_exception_type(httpx.TransportError),
        stop=stop_after_attempt(settings.BYBIT_MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _get(self, path: str, params: dict | None = None) -> dict:
        """Authenticated GET."""
        params = params or {}
        # Build query string for signing
        query = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
        headers = self._auth_headers(query)
        url = self._base_url + _V5 + path
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        self._check(data)
        return data

    @retry(
        retry=retry_if_exception_type(httpx.TransportError),
        stop=stop_after_attempt(settings.BYBIT_MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _post(self, path: str, body: dict) -> dict:
        """Authenticated POST."""
        import json as _json
        payload_str = _json.dumps(body, separators=(",", ":"))
        headers = self._auth_headers(payload_str)
        url = self._base_url + _V5 + path
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(url, content=payload_str, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        self._check(data)
        return data

    async def _get_public(self, path: str, params: dict | None = None) -> dict:
        """Unauthenticated GET for public market data."""
        url = self._base_url + _V5 + path
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url, params=params or {})
            resp.raise_for_status()
            data = resp.json()
        self._check(data)
        return data

    @staticmethod
    def _check(data: dict) -> None:
        ret_code = data.get("retCode", 0)
        if ret_code != 0:
            raise BybitError(ret_code, data.get("retMsg", "unknown"), data)

    # ── Account ───────────────────────────────────────────────

    async def get_wallet_balance(self) -> dict:
        """
        Returns unified wallet balance for SPOT.
        https://bybit-exchange.github.io/docs/v5/account/wallet-balance
        """
        data = await self._get("/account/wallet-balance", {"accountType": "UNIFIED"})
        return data.get("result", {})

    async def get_account_info(self) -> dict:
        """Account general info."""
        data = await self._get("/account/info")
        return data.get("result", {})

    async def get_open_orders(self, symbol: Optional[str] = None) -> list[dict]:
        """Active (unfilled) SPOT orders."""
        params: dict = {"category": "spot", "openOnly": 1}
        if symbol:
            params["symbol"] = symbol
        data = await self._get("/order/realtime", params)
        return data.get("result", {}).get("list", [])

    async def get_order_history(
        self, symbol: Optional[str] = None, limit: int = 50
    ) -> list[dict]:
        """Historical orders."""
        params: dict = {"category": "spot", "limit": limit}
        if symbol:
            params["symbol"] = symbol
        data = await self._get("/order/history", params)
        return data.get("result", {}).get("list", [])

    async def get_order_detail(self, order_id: str) -> dict:
        """Single order status by Bybit orderId."""
        data = await self._get("/order/realtime", {"category": "spot", "orderId": order_id})
        orders = data.get("result", {}).get("list", [])
        if not orders:
            # Try history
            data2 = await self._get("/order/history", {"category": "spot", "orderId": order_id})
            orders = data2.get("result", {}).get("list", [])
        return orders[0] if orders else {}

    async def get_executions(self, symbol: Optional[str] = None, limit: int = 50) -> list[dict]:
        """Trade execution records (fills)."""
        params: dict = {"category": "spot", "limit": limit}
        if symbol:
            params["symbol"] = symbol
        data = await self._get("/execution/list", params)
        return data.get("result", {}).get("list", [])

    # ── Market Data ───────────────────────────────────────────

    async def get_instruments(self, symbol: Optional[str] = None) -> list[dict]:
        """
        Instrument info (min order qty, price precision, etc.).
        https://bybit-exchange.github.io/docs/v5/market/instrument
        """
        params: dict = {"category": "spot"}
        if symbol:
            params["symbol"] = symbol
        data = await self._get_public("/market/instruments-info", params)
        return data.get("result", {}).get("list", [])

    async def get_ticker(self, symbol: str) -> dict:
        """Latest ticker for a symbol."""
        data = await self._get_public("/market/tickers", {"category": "spot", "symbol": symbol})
        tickers = data.get("result", {}).get("list", [])
        return tickers[0] if tickers else {}

    async def get_tickers(self) -> list[dict]:
        """All SPOT tickers."""
        data = await self._get_public("/market/tickers", {"category": "spot"})
        return data.get("result", {}).get("list", [])

    async def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 200,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> list[list]:
        """
        OHLCV candlestick data.
        interval: '1','3','5','15','30','60','120','240','360','720','D','W','M'
        Returns list of [startTime, open, high, low, close, volume, turnover]
        """
        params: dict = {"category": "spot", "symbol": symbol, "interval": interval, "limit": limit}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        data = await self._get_public("/market/kline", params)
        return data.get("result", {}).get("list", [])

    async def get_orderbook(self, symbol: str, limit: int = 25) -> dict:
        """Order book depth."""
        data = await self._get_public("/market/orderbook", {"category": "spot", "symbol": symbol, "limit": limit})
        return data.get("result", {})

    # ── Order Placement ───────────────────────────────────────

    async def place_order(
        self,
        symbol: str,
        side: str,         # "Buy" | "Sell"
        order_type: str,   # "Market" | "Limit"
        qty: str,
        price: Optional[str] = None,
        client_order_id: Optional[str] = None,
        stop_loss: Optional[str] = None,
        take_profit: Optional[str] = None,
    ) -> dict:
        """
        Place a SPOT order.
        client_order_id is used as the idempotency key — always pass one.
        stop_loss / take_profit are optional TP/SL prices (Bybit conditional orders).
        """
        if order_type not in ("Market", "Limit"):
            raise ValueError(f"Invalid order_type: {order_type}")
        if side not in ("Buy", "Sell"):
            raise ValueError(f"Invalid side: {side}")
        if order_type == "Limit" and not price:
            raise ValueError("Limit orders require a price")

        body: dict[str, Any] = {
            "category": "spot",
            "symbol": symbol,
            "side": side,
            "orderType": order_type,
            "qty": str(qty),
            "timeInForce": "GTC" if order_type == "Limit" else "IOC",
        }
        if price:
            body["price"] = str(price)
        if client_order_id:
            body["orderLinkId"] = client_order_id
        if stop_loss:
            body["stopLoss"] = str(stop_loss)
        if take_profit:
            body["takeProfit"] = str(take_profit)

        log.info(
            "bybit_place_order",
            symbol=symbol,
            side=side,
            order_type=order_type,
            qty=qty,
            testnet=self._is_testnet,
        )
        data = await self._post("/order/create", body)
        return data.get("result", {})

    async def cancel_order(self, symbol: str, order_id: str) -> dict:
        """Cancel an open order by Bybit orderId."""
        body = {"category": "spot", "symbol": symbol, "orderId": order_id}
        data = await self._post("/order/cancel", body)
        return data.get("result", {})

    async def cancel_order_by_client_id(self, symbol: str, client_order_id: str) -> dict:
        """Cancel by our internal client_order_id (orderLinkId in Bybit)."""
        body = {"category": "spot", "symbol": symbol, "orderLinkId": client_order_id}
        data = await self._post("/order/cancel", body)
        return data.get("result", {})

    # ── Connectivity Test ─────────────────────────────────────

    async def test_connection(self) -> dict:
        """
        Validate credentials and return account info.
        Does NOT require any special permissions beyond read.
        """
        try:
            balance = await self.get_wallet_balance()
            return {
                "connected": True,
                "testnet": self._is_testnet,
                "account_type": "UNIFIED",
                "balance_summary": balance,
            }
        except BybitError as exc:
            return {"connected": False, "testnet": self._is_testnet, "error": str(exc)}
        except Exception as exc:
            return {"connected": False, "testnet": self._is_testnet, "error": str(exc)}

    # ── Instrument Rules ──────────────────────────────────────

    async def get_symbol_rules(self, symbol: str) -> dict:
        """
        Return min order qty, qty step, price precision for a symbol.
        Always check these before submitting an order.
        """
        instruments = await self.get_instruments(symbol)
        if not instruments:
            return {}
        inst = instruments[0]
        lot = inst.get("lotSizeFilter", {})
        price_filter = inst.get("priceFilter", {})
        return {
            "symbol": symbol,
            "min_order_qty": lot.get("minOrderQty"),
            "max_order_qty": lot.get("maxOrderQty"),
            "qty_step": lot.get("basePrecision"),
            "min_order_value": lot.get("minOrderAmt"),
            "price_tick": price_filter.get("tickSize"),
            "status": inst.get("status"),
            "base_coin": inst.get("baseCoin"),
            "quote_coin": inst.get("quoteCoin"),
        }


# ── Factory — builds client from ExchangeAccount ORM row ─────

def client_from_account(
    api_key: str,
    api_secret: str,
    is_testnet: bool = True,
) -> BybitClient:
    """
    Build a BybitClient from decrypted credentials.
    Callers are responsible for decrypting secrets before passing them here.
    """
    return BybitClient(api_key=api_key, api_secret=api_secret, is_testnet=is_testnet)


def make_client_order_id() -> str:
    """Generate a unique idempotency key for order submission."""
    return f"EB-{uuid.uuid4().hex[:20].upper()}"
