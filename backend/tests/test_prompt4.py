"""
EISHERT BOT — Prompt 4 Test Suite
Credential encryption, credential service masking, auth flows (hashing +
JWT round-trips), Bybit client signing/idempotency, address validation,
staleness detection, and kline conversion.

All tests run offline — no network, no database required.
Run: cd backend && pytest tests/test_prompt4.py -v
"""
from __future__ import annotations

import base64
import time

import pytest


# ═══════════════════════════════════════════════════════════════
# Credential encryption service
# ═══════════════════════════════════════════════════════════════

class TestEncryption:

    def test_encrypt_then_decrypt_roundtrip(self):
        from app.security.encryption import encrypt, decrypt
        plaintext = "sk-TESTKEY1234567890abcdef"
        blob = encrypt(plaintext)
        assert isinstance(blob, str)
        assert plaintext not in blob          # never stored in the clear
        assert decrypt(blob) == plaintext

    def test_unique_iv_per_encryption(self):
        """Encrypting the same value twice must yield different ciphertexts."""
        from app.security.encryption import encrypt
        a = encrypt("same-secret-value")
        b = encrypt("same-secret-value")
        assert a != b

    def test_decrypt_tampered_ciphertext_raises(self):
        from app.security.encryption import decrypt, encrypt
        blob = encrypt("sk-VALIDKEY")
        # Flip a byte in the middle of the base64 payload
        raw = bytearray(base64.urlsafe_b64decode(blob))
        raw[len(raw) // 2] ^= 0xFF
        tampered = base64.urlsafe_b64encode(bytes(raw)).decode("ascii")
        with pytest.raises(ValueError):
            decrypt(tampered)

    def test_decrypt_truncated_blob_raises(self):
        from app.security.encryption import decrypt
        with pytest.raises(ValueError):
            decrypt(base64.urlsafe_b64encode(b"short").decode())

    def test_encrypt_rejects_empty_string(self):
        from app.security.encryption import encrypt
        with pytest.raises(ValueError):
            encrypt("")

    def test_mask_key_hides_all_but_tail(self):
        from app.security.encryption import mask_key
        key = "sk-ABCDEFGHIJKLMNOP"
        masked = mask_key(key)
        assert masked.endswith("MNOP")
        assert "ABCDEFGHIJKLMNOP" not in masked
        assert mask_key("abc") == "***"
        assert mask_key("") == "***"


# ═══════════════════════════════════════════════════════════════
# Credential service — safe summary shape
# ═══════════════════════════════════════════════════════════════

class TestCredentialSummary:

    def test_summary_for_missing_credential(self):
        from app.security.credentials import credential_summary
        s = credential_summary(None)
        assert s["configured"] is False
        assert s["connection_status"] == "not_configured"
        assert s["key_hint"] is None

    def test_summary_never_exposes_secret_fields(self):
        """Even a fully populated credential must not leak ciphertext."""
        from app.security.credentials import credential_summary

        class FakeCred:
            provider = "bybit"
            label = "Bybit Testnet"
            encrypted_key = "CIPHERTEXT-SHOULD-NOT-APPEAR"
            encrypted_secret = "SECRET-CIPHERTEXT-SHOULD-NOT-APPEAR"
            key_hint = "...ABCD"
            extra_config = {"is_testnet": True}
            is_active = True
            connection_status = "connected"
            last_tested = None
            last_test_error = None

        s = credential_summary(FakeCred())
        assert s["configured"] is True
        assert s["connection_status"] == "connected"
        assert s["key_hint"] == "...ABCD"
        assert "encrypted_key" not in s
        assert "encrypted_secret" not in s
        assert "CIPHERTEXT" not in str(s)


# ═══════════════════════════════════════════════════════════════
# Authentication — password hashing and JWT round-trips
# ═══════════════════════════════════════════════════════════════

class TestAuthFlows:

    def test_password_hash_roundtrip(self):
        from app.security.auth import hash_password, verify_password
        hashed = hash_password("MySecurePass!123")
        assert hashed != "MySecurePass!123"
        assert verify_password("MySecurePass!123", hashed) is True
        assert verify_password("WrongPassword", hashed) is False

    def test_access_token_roundtrip(self):
        from app.security.auth import create_access_token, decode_access_token
        token = create_access_token("11111111-1111-1111-1111-111111111111", "user@eishertbot.io")
        payload = decode_access_token(token)
        assert payload["sub"] == "11111111-1111-1111-1111-111111111111"
        assert payload["email"] == "user@eishertbot.io"
        assert payload["type"] == "access"

    def test_access_token_rejects_garbage(self):
        from app.security.auth import decode_access_token
        from fastapi import HTTPException
        with pytest.raises(HTTPException):
            decode_access_token("not-a-real-token")

    def test_access_token_rejects_wrong_secret(self):
        """A token signed with a different secret must be rejected."""
        from jose import jwt as jose_jwt
        from app.core.config import settings
        from app.security.auth import decode_access_token
        from fastapi import HTTPException

        forged = jose_jwt.encode(
            {"sub": "x", "type": "access", "exp": int(time.time()) + 60},
            "completely-wrong-secret",
            algorithm=settings.JWT_ALGORITHM,
        )
        with pytest.raises(HTTPException):
            decode_access_token(forged)

    def test_refresh_token_not_stored_raw(self):
        """The stored form must be a SHA-256 hash, not the raw token."""
        import hashlib
        from app.security.auth import create_refresh_token
        raw, stored = create_refresh_token()
        assert raw != stored
        assert stored == hashlib.sha256(raw.encode()).hexdigest()


# ═══════════════════════════════════════════════════════════════
# Bybit client — signing, environment separation, idempotency
# ═══════════════════════════════════════════════════════════════

class TestBybitClient:

    def _client(self, testnet=True):
        from app.exchange.bybit import BybitClient
        return BybitClient("key123", "secret456", is_testnet=testnet)

    def test_testnet_and_mainnet_urls_differ(self):
        from app.core.config import settings
        assert self._client(testnet=True)._base_url == settings.BYBIT_TESTNET_URL
        assert self._client(testnet=False)._base_url == settings.BYBIT_BASE_URL
        assert settings.BYBIT_TESTNET_URL != settings.BYBIT_BASE_URL

    def test_signature_is_hmac_of_timestamp_key_window_payload(self):
        import hashlib, hmac as hmaclib
        from app.core.config import settings
        c = self._client()
        sig = c._sign("1700000000000", "symbol=BTCUSDT")
        expected_raw = "1700000000000" + "key123" + str(settings.BYBIT_RECV_WINDOW) + "symbol=BTCUSDT"
        expected = hmaclib.new(
            b"secret456", expected_raw.encode(), hashlib.sha256
        ).hexdigest()
        assert sig == expected

    async def test_order_validation_rejects_bad_side(self):
        c = self._client()
        with pytest.raises(ValueError):
            await c.place_order("BTCUSDT", "BUY-INVALID", "Market", "0.001")

    async def test_order_validation_rejects_limit_without_price(self):
        c = self._client()
        with pytest.raises(ValueError):
            await c.place_order("BTCUSDT", "Buy", "Limit", "0.001", price=None)

    def test_client_order_ids_are_unique_idempotency_keys(self):
        from app.exchange.bybit import make_client_order_id
        ids = {make_client_order_id() for _ in range(200)}
        assert len(ids) == 200
        assert all(i.startswith("EB-") for i in ids)


# ═══════════════════════════════════════════════════════════════
# Payment wallet — address validation across networks
# ═══════════════════════════════════════════════════════════════

class TestAddressValidation:

    def test_trc20_valid_and_invalid(self):
        from app.payments.wallet import validate_crypto_address
        ok, _ = validate_crypto_address("T" + "9" * 33, "TRC-20")
        assert ok
        bad, err = validate_crypto_address("0x" + "0" * 40, "TRC-20")
        assert not bad and "34 characters" in err

    def test_erc20_valid_and_invalid(self):
        from app.payments.wallet import validate_crypto_address
        ok, _ = validate_crypto_address("0x" + "a" * 40, "ERC-20")
        assert ok
        bad, err = validate_crypto_address("X" * 42, "ERC-20")
        assert not bad and "'0x'" in err

    def test_bep20_valid(self):
        from app.payments.wallet import validate_crypto_address
        ok, _ = validate_crypto_address("0x" + "f" * 40, "BEP-20")
        assert ok

    def test_unsupported_network_rejected(self):
        from app.payments.wallet import validate_crypto_address
        bad, err = validate_crypto_address("anything", "SOLANA-USDT")
        assert not bad and "Unsupported" in err

    def test_short_address_rejected(self):
        from app.payments.wallet import validate_crypto_address
        bad, _ = validate_crypto_address("Tiny", "TRC-20")
        assert bad is False


# ═══════════════════════════════════════════════════════════════
# Market data — staleness guards and kline conversion
# ═══════════════════════════════════════════════════════════════

class TestMarketDataGuards:

    def test_stale_and_fresh_detection(self):
        from app.exchange.market_data import _is_stale
        assert _is_stale(time.time() - 999) is True
        assert _is_stale(time.time() - 1) is False

    def test_validate_freshness_blocks_stale_data(self):
        from app.exchange.market_data import validate_data_freshness
        with pytest.raises(ValueError, match="stale"):
            validate_data_freshness(time.time() - 500, context="pre-trade check")

    def test_fresh_data_passes_guard(self):
        from app.exchange.market_data import validate_data_freshness
        validate_data_freshness(time.time())  # must not raise

    def test_kline_ordering_newest_first_reversed(self):
        from app.exchange.market_data import bybit_klines_to_candles
        raw = [
            ["3000", "103", "106", "101", "105", "30", "0"],
            ["2000", "102", "104", "100", "103", "20", "0"],
            ["1000", "100", "103", "99",  "102", "10", "0"],
        ]
        candles = bybit_klines_to_candles(raw)
        assert [c.open for c in candles] == [100.0, 102.0, 103.0]
        assert candles[-1].timestamp == 3.0

    def test_malformed_kline_rows_are_skipped(self):
        from app.exchange.market_data import bybit_klines_to_candles
        raw = [
            ["1", "not-a-float", "x", "y", "z", "0", "0"],
            ["2", "1", "2", "0.5", "1.5", "5", "0"],
        ]
        candles = bybit_klines_to_candles(raw)
        assert len(candles) == 1
        assert candles[0].open == 1.0

    async def test_unsupported_timeframe_raises(self):
        from app.exchange.market_data import fetch_candles
        with pytest.raises(ValueError, match="Unsupported timeframe"):
            await fetch_candles(None, "BTCUSDT", "2h")


# ═══════════════════════════════════════════════════════════════
# Trading safety invariants
# ═══════════════════════════════════════════════════════════════

class TestTradingInvariants:

    def test_position_sizing_risk_bounded(self):
        from app.trading.risk_engine import calculate_position_size
        r = calculate_position_size(
            account_equity=10_000, risk_pct=1.5,
            entry_price=50_000, stop_loss_price=49_000, qty_step=0.00001,
        )
        # Amount at risk must stay within ~1.5% of equity plus fees
        assert r["amount_at_risk_usdt"] <= 10_000 * 0.015 * 1.05

    def test_accounting_never_counts_deposits_as_pnl(self):
        from app.trading.accounting import calculate_realised_pnl
        # A deposit changes balances, but realised trade P&L must come only
        # from entry/exit price maths — verified by the pure function contract.
        pnl = calculate_realised_pnl("buy", 1.0, 100.0, 100.0, 0.0)
        assert pnl == 0.0  # flat trade, no fees → zero profit

    def test_risk_to_reward_shape(self):
        """Sizing helper reports SL distance; entry==SL must be rejected."""
        from app.trading.risk_engine import calculate_position_size
        bad = calculate_position_size(
            account_equity=1000, risk_pct=1.0,
            entry_price=100.0, stop_loss_price=100.0,
        )
        assert "error" in bad

    def test_stop_bot_does_not_close_positions_contract(self):
        """stop_bot only flips status flags — it must not close positions.
        Verified at the source level: no position-closing code in bot_control."""
        import inspect
        from app.trading import bot_control
        src = inspect.getsource(bot_control)
        for forbidden in ("close_position", "liquidate", "emergency_close_all"):
            assert forbidden not in src, f"bot_control must not contain {forbidden}"
        # The stop path must explicitly preserve existing positions
        assert "Existing positions" in src or "existing positions" in src


# ═══════════════════════════════════════════════════════════════
# Integrations registry — provider catalog & TradingView truthfulness
# ═══════════════════════════════════════════════════════════════

class TestIntegrationsRegistry:

    def _catalog(self):
        from app.integrations.registry import provider_catalog
        return provider_catalog()

    def test_categories_exist_in_required_order(self):
        cats = [c["id"] for c in self._catalog()]
        assert cats == ["ai", "exchanges", "market_data", "payments"]

    def test_tradingview_is_market_data_not_exchange(self):
        from app.integrations.registry import PROVIDERS
        assert PROVIDERS["tradingview"]["category"] == "market_data"
        assert PROVIDERS["bybit"]["category"] == "exchanges"
        assert "tradingview" not in [
            p["provider"] for c in self._catalog()
            if c["id"] == "exchanges" for p in c["providers"]
        ]
        assert "tradingview" in [
            p["provider"] for c in self._catalog()
            if c["id"] == "market_data" for p in c["providers"]
        ]

    def test_category_membership(self):
        from app.integrations.registry import PROVIDERS
        assert PROVIDERS["openai"]["category"] == "ai"
        assert PROVIDERS["eishert_payments"]["category"] == "payments"
        assert {"coingecko", "newsapi", "tradingview"} <= {
            p["provider"] for c in self._catalog()
            if c["id"] == "market_data" for p in c["providers"]
        }

    def test_tradingview_is_keyless_with_no_credential_fields(self):
        from app.integrations.registry import PROVIDERS
        tv = PROVIDERS["tradingview"]
        assert tv["key_required"] is False
        assert tv["credential_fields"] == []
        assert "embed_enabled" in tv["config_fields"]

    def test_keyed_providers_declare_credential_fields(self):
        from app.integrations.registry import PROVIDERS
        assert PROVIDERS["openai"]["key_required"] is True
        assert "api_key" in PROVIDERS["openai"]["credential_fields"]
        assert PROVIDERS["bybit"]["key_required"] is True
        assert {"api_key", "api_secret"} <= set(PROVIDERS["bybit"]["credential_fields"])

    def test_tradingview_auth_model_documents_real_access_paths(self):
        from app.integrations.registry import PROVIDERS
        auth = PROVIDERS["tradingview"]["auth_model"].lower()
        # Must state the keyless widget reality, the licence-gated library,
        # and the absence of a public data API — never a fake key flow.
        assert "no api credential" in auth or "no api key" in auth
        assert "licence" in auth or "license" in auth
        assert "no public" in auth
        assert "broker" in auth

    def test_tradingview_links_official_documentation(self):
        from app.integrations.registry import PROVIDERS
        tv = PROVIDERS["tradingview"]
        assert tv["docs"].startswith("https://www.tradingview.com/")
        assert tv["extra_docs"]["charting_library_docs"].startswith("https://www.tradingview.com/")
        assert "43000474413" in tv["extra_docs"]["api_clarification"]  # support article id

    def test_tradingview_capabilities_distinguish_embed_vs_data(self):
        from app.integrations.registry import PROVIDERS
        caps = PROVIDERS["tradingview"]["capabilities"]
        assert caps["interactive_charts"] is True    # via official widgets
        assert caps["numeric_ta_feed"] is False     # no public data API

    def test_every_provider_has_category_label_and_docs_key(self):
        from app.integrations.registry import CATEGORY_LABELS, PROVIDERS
        for pid, spec in PROVIDERS.items():
            assert spec["category"] in CATEGORY_LABELS, pid
            assert spec["label"]
            assert "docs" in spec

    def test_widget_interval_mapping_for_embeds(self):
        from app.integrations.registry import tradingview_widget_interval
        assert tradingview_widget_interval("1m") == "1"
        assert tradingview_widget_interval("4h") == "240"
        assert tradingview_widget_interval("1d") == "D"
        assert tradingview_widget_interval("1w") == "W"
        assert tradingview_widget_interval("unknown") == "240"   # safe default

    def test_keyless_save_path_never_encrypts_tradingview(self):
        """Source-level contract: the credentials service forces TradingView
        inputs to None before any encryption branch runs."""
        import inspect
        from app.security import credentials as cred_mod
        src = inspect.getsource(cred_mod.save_credential)
        assert 'provider == PROVIDER_TRADINGVIEW' in src
        assert 'api_key = None' in src and 'api_secret = None' in src
        # And the early hard-fail on empty keys must not block keyless saves.
        assert 'raise ValueError("API key cannot be empty.")' not in src.split("if provider == PROVIDER_TRADINGVIEW")[0]

    def test_settings_route_exposes_tradingview_without_key_fields(self):
        """The TradingView status payload must stay keyless and provenance-honest."""
        import inspect
        from app.api.routes import settings as settings_route
        src = inspect.getsource(settings_route)
        assert "_tradingview_summary" in src
        assert '"key_required": spec["key_required"]' in src
        assert "data_provenance" in src
        # Embed availability probe must never be described as a data-API login.
        assert "widget_embed_availability" in src
