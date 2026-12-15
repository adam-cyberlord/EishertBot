"""
EISHERT BOT — Risk Engine Tests
Tests position sizing, risk checks, daily limits and rejection conditions.
Run: cd backend && pytest tests/test_risk_engine.py -v
"""
import pytest
from app.trading.risk_engine import (
    RiskEngine,
    RiskCheckInput,
    calculate_position_size,
    _round_down_to_step,
)
from uuid import uuid4


# ── Position sizing unit tests ────────────────────────────────

def test_basic_position_sizing():
    result = calculate_position_size(
        account_equity=10_000.0,
        risk_pct=1.5,
        entry_price=50_000.0,
        stop_loss_price=48_750.0,   # 2.5% SL
        taker_fee_pct=0.1,
    )
    assert "error" not in result
    assert result["qty"] > 0
    assert result["usdt_value"] > 0
    assert result["sl_distance_pct"] == pytest.approx(2.5, abs=0.01)
    # Risk amount should be approximately 1.5% of 10,000 = $150
    assert result["amount_at_risk_usdt"] == pytest.approx(150.0, rel=0.05)


def test_position_sizing_zero_sl_distance():
    result = calculate_position_size(
        account_equity=10_000.0,
        risk_pct=1.5,
        entry_price=50_000.0,
        stop_loss_price=50_000.0,   # Same as entry — invalid
    )
    assert "error" in result


def test_position_sizing_negative_prices():
    result = calculate_position_size(
        account_equity=10_000.0,
        risk_pct=1.5,
        entry_price=-100.0,
        stop_loss_price=-90.0,
    )
    assert "error" in result


def test_position_sizing_respects_qty_step():
    result = calculate_position_size(
        account_equity=10_000.0,
        risk_pct=2.0,
        entry_price=100.0,
        stop_loss_price=97.5,
        qty_step=0.001,
    )
    assert "error" not in result
    # Qty should be a multiple of 0.001
    qty = result["qty"]
    remainder = round(qty % 0.001, 8)
    assert remainder == pytest.approx(0.0, abs=1e-7)


def test_round_down_to_step():
    assert _round_down_to_step(1.2345, 0.001) == pytest.approx(1.234)
    assert _round_down_to_step(0.0987, 0.01)  == pytest.approx(0.09)
    assert _round_down_to_step(5.0, 0.0)      == 5.0   # step=0 → no rounding


def test_position_sizing_with_small_balance():
    """$2 USDT account should produce tiny positions or fail minimum checks."""
    result = calculate_position_size(
        account_equity=2.0,
        risk_pct=1.5,
        entry_price=50_000.0,
        stop_loss_price=49_000.0,
    )
    # Should compute but produce a very tiny quantity
    assert "error" not in result
    assert result["qty"] < 0.001   # less than 1 dollar at $50k BTC price


# ── Accounting unit tests ──────────────────────────────────────

def test_realised_pnl_long_profit():
    from app.trading.accounting import calculate_realised_pnl
    pnl = calculate_realised_pnl(
        side="buy",
        quantity=0.1,
        entry_price=40_000.0,
        exit_price=45_000.0,
        total_fees=10.0,
    )
    # Gross: (45000 - 40000) * 0.1 = 500; Net: 500 - 10 = 490
    assert pnl == pytest.approx(490.0, abs=0.01)


def test_realised_pnl_long_loss():
    from app.trading.accounting import calculate_realised_pnl
    pnl = calculate_realised_pnl(
        side="long",
        quantity=0.1,
        entry_price=40_000.0,
        exit_price=38_000.0,
        total_fees=8.0,
    )
    # Gross: (38000 - 40000) * 0.1 = -200; Net: -200 - 8 = -208
    assert pnl == pytest.approx(-208.0, abs=0.01)


def test_unrealised_pnl_estimate():
    from app.trading.accounting import calculate_unrealised_pnl
    upnl = calculate_unrealised_pnl(
        side="buy",
        quantity=0.5,
        entry_price=3_000.0,
        current_price=3_200.0,
        fees_paid=3.0,
    )
    # Gross: (3200 - 3000) * 0.5 = 100; Net: 100 - 3 = 97
    assert upnl == pytest.approx(97.0, abs=0.01)


def test_pnl_zero_quantity():
    from app.trading.accounting import calculate_realised_pnl
    pnl = calculate_realised_pnl(
        side="buy",
        quantity=0.0,
        entry_price=1000.0,
        exit_price=1100.0,
        total_fees=0.0,
    )
    assert pnl == pytest.approx(0.0)


# ── Bybit client unit tests (no network) ──────────────────────

def test_client_order_id_uniqueness():
    from app.exchange.bybit import make_client_order_id
    ids = {make_client_order_id() for _ in range(100)}
    assert len(ids) == 100  # All unique


def test_bybit_client_sign_deterministic():
    """Same inputs must produce the same signature."""
    from app.exchange.bybit import BybitClient
    client = BybitClient("test_key", "test_secret", is_testnet=True)
    sig1 = client._sign("1700000000000", "symbol=BTCUSDT")
    sig2 = client._sign("1700000000000", "symbol=BTCUSDT")
    assert sig1 == sig2


def test_bybit_client_sign_different_timestamps():
    """Different timestamps must produce different signatures."""
    from app.exchange.bybit import BybitClient
    client = BybitClient("test_key", "test_secret", is_testnet=True)
    sig1 = client._sign("1700000000000", "symbol=BTCUSDT")
    sig2 = client._sign("1700000000001", "symbol=BTCUSDT")
    assert sig1 != sig2


# ── Address validation tests ──────────────────────────────────

def test_valid_trc20_address():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE", "TRC-20")
    assert valid is True
    assert err == ""


def test_invalid_trc20_address_too_short():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("TABC", "TRC-20")
    assert valid is False
    assert "34 characters" in err


def test_invalid_trc20_address_wrong_prefix():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("0x1234567890abcdef1234567890abcdef12345678", "TRC-20")
    assert valid is False


def test_valid_erc20_address():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("0x1234567890abcdef1234567890abcdef12345678", "ERC-20")
    assert valid is True


def test_invalid_erc20_address_no_prefix():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("1234567890abcdef1234567890abcdef12345678ab", "ERC-20")
    assert valid is False


def test_unsupported_network():
    from app.payments.wallet import validate_crypto_address
    valid, err = validate_crypto_address("someaddress", "MADE_UP")
    assert valid is False
    assert "Unsupported" in err


# ── Market data freshness tests ───────────────────────────────

def test_stale_data_detection():
    import time
    from app.exchange.market_data import _is_stale
    old_timestamp = time.time() - 120   # 2 minutes ago
    assert _is_stale(old_timestamp) is True


def test_fresh_data_not_stale():
    import time
    from app.exchange.market_data import _is_stale
    fresh_timestamp = time.time() - 5   # 5 seconds ago
    assert _is_stale(fresh_timestamp) is False


def test_validate_data_freshness_raises_on_stale():
    import time
    from app.exchange.market_data import validate_data_freshness
    with pytest.raises(ValueError, match="stale"):
        validate_data_freshness(time.time() - 200, context="test")


def test_bybit_klines_to_candles_ordering():
    """Bybit returns newest-first; we should reverse to chronological."""
    from app.exchange.market_data import bybit_klines_to_candles
    # Simulate 3 klines newest-first
    raw = [
        ["1700003000000", "103", "105", "101", "104", "300", "31200"],
        ["1700002000000", "102", "104", "100", "103", "200", "20600"],
        ["1700001000000", "100", "103", "99",  "102", "100", "10200"],
    ]
    candles = bybit_klines_to_candles(raw)
    assert len(candles) == 3
    # After reversal, oldest should be first
    assert candles[0].open == 100.0
    assert candles[2].open == 103.0
