import pytest
from trading_bot.bot.validators import Validator
from trading_bot.bot.exceptions import ValidationError


@pytest.fixture
def validator():
    return Validator()


# --- symbol ---

def test_valid_symbol(validator):
    result = validator.validate("BTCUSDT", "BUY", "MARKET", "0.001")
    assert result[0] == "BTCUSDT"


def test_symbol_normalised_to_uppercase(validator):
    result = validator.validate("btcusdt", "BUY", "MARKET", "0.001")
    assert result[0] == "BTCUSDT"


def test_invalid_symbol_no_usdt_suffix(validator):
    with pytest.raises(ValidationError, match="symbol"):
        validator.validate("BTCEUR", "BUY", "MARKET", "0.001")


def test_invalid_symbol_too_short(validator):
    with pytest.raises(ValidationError, match="symbol"):
        validator.validate("AUSDT", "BUY", "MARKET", "0.001")


def test_invalid_symbol_too_long(validator):
    with pytest.raises(ValidationError, match="symbol"):
        validator.validate("ABCDEFGHIJKUSDT", "BUY", "MARKET", "0.001")


def test_invalid_symbol_empty(validator):
    with pytest.raises(ValidationError, match="symbol"):
        validator.validate("", "BUY", "MARKET", "0.001")


# --- side ---

def test_valid_side_buy(validator):
    result = validator.validate("BTCUSDT", "BUY", "MARKET", "0.001")
    assert result[1] == "BUY"


def test_valid_side_sell(validator):
    result = validator.validate("BTCUSDT", "SELL", "MARKET", "0.001")
    assert result[1] == "SELL"


def test_side_normalised_to_uppercase(validator):
    result = validator.validate("BTCUSDT", "buy", "MARKET", "0.001")
    assert result[1] == "BUY"


def test_invalid_side(validator):
    with pytest.raises(ValidationError, match="side"):
        validator.validate("BTCUSDT", "HOLD", "MARKET", "0.001")


# --- order_type ---

def test_valid_order_type_market(validator):
    result = validator.validate("BTCUSDT", "BUY", "MARKET", "0.001")
    assert result[2] == "MARKET"


def test_valid_order_type_limit(validator):
    result = validator.validate("BTCUSDT", "BUY", "LIMIT", "0.001", price="50000")
    assert result[2] == "LIMIT"


def test_valid_order_type_stop_market(validator):
    result = validator.validate("BTCUSDT", "BUY", "STOP_MARKET", "0.001", stop_price="50000")
    assert result[2] == "STOP_MARKET"


def test_order_type_normalised_to_uppercase(validator):
    result = validator.validate("BTCUSDT", "BUY", "market", "0.001")
    assert result[2] == "MARKET"


def test_invalid_order_type(validator):
    with pytest.raises(ValidationError, match="order_type"):
        validator.validate("BTCUSDT", "BUY", "FOO", "0.001")


# --- quantity ---

def test_valid_quantity(validator):
    result = validator.validate("BTCUSDT", "BUY", "MARKET", "1.5")
    assert result[3] == "1.5"


def test_zero_quantity_rejected(validator):
    with pytest.raises(ValidationError, match="quantity"):
        validator.validate("BTCUSDT", "BUY", "MARKET", "0")


def test_negative_quantity_rejected(validator):
    with pytest.raises(ValidationError, match="quantity"):
        validator.validate("BTCUSDT", "BUY", "MARKET", "-1")


def test_quantity_exceeds_max_rejected(validator):
    with pytest.raises(ValidationError, match="quantity"):
        validator.validate("BTCUSDT", "BUY", "MARKET", "9999999999")


def test_non_numeric_quantity_rejected(validator):
    with pytest.raises(ValidationError, match="quantity"):
        validator.validate("BTCUSDT", "BUY", "MARKET", "abc")


# --- price ---

def test_limit_order_requires_price(validator):
    with pytest.raises(ValidationError, match="price"):
        validator.validate("BTCUSDT", "BUY", "LIMIT", "0.001")


def test_limit_order_with_valid_price(validator):
    result = validator.validate("BTCUSDT", "BUY", "LIMIT", "0.001", price="50000")
    assert result[4] == "50000"


def test_market_order_ignores_price(validator):
    result = validator.validate("BTCUSDT", "BUY", "MARKET", "0.001", price="99999")
    assert result[4] is None


# --- stop_price ---

def test_stop_market_requires_stop_price(validator):
    with pytest.raises(ValidationError, match="stop_price"):
        validator.validate("BTCUSDT", "BUY", "STOP_MARKET", "0.001")


def test_stop_market_with_valid_stop_price(validator):
    result = validator.validate("BTCUSDT", "BUY", "STOP_MARKET", "0.001", stop_price="50000")
    assert result[5] == "50000"


# --- first-failure ordering ---

def test_symbol_checked_before_side(validator):
    with pytest.raises(ValidationError, match="symbol"):
        validator.validate("INVALID", "INVALID", "MARKET", "0.001")


def test_side_checked_before_order_type(validator):
    with pytest.raises(ValidationError, match="side"):
        validator.validate("BTCUSDT", "INVALID", "INVALID", "0.001")


def test_order_type_checked_before_quantity(validator):
    with pytest.raises(ValidationError, match="order_type"):
        validator.validate("BTCUSDT", "BUY", "INVALID", "-1")
