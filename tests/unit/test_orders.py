import pytest
from unittest.mock import MagicMock
from trading_bot.bot.orders import OrderManager
from trading_bot.bot.exceptions import ValidationError, OrderError


@pytest.fixture
def mock_client():
    client = MagicMock()
    client.post.return_value = {
        "orderId": 1,
        "status": "FILLED",
        "executedQty": "0.001",
        "avgPrice": "67000.00",
    }
    return client


@pytest.fixture
def order_manager(mock_client):
    return OrderManager(mock_client)


# --- MARKET order ---

def test_market_order_payload(mock_client, order_manager):
    order_manager.place_order("BTCUSDT", "BUY", "MARKET", "0.001")
    payload = mock_client.post.call_args[0][1]
    assert payload["symbol"] == "BTCUSDT"
    assert payload["side"] == "BUY"
    assert payload["type"] == "MARKET"
    assert payload["quantity"] == "0.001"
    assert "price" not in payload
    assert "stopPrice" not in payload
    assert "timeInForce" not in payload


def test_market_order_returns_response(mock_client, order_manager):
    response = order_manager.place_order("BTCUSDT", "BUY", "MARKET", "0.001")
    assert response["orderId"] == 1
    assert response["status"] == "FILLED"


def test_market_order_missing_symbol(order_manager):
    with pytest.raises(ValidationError, match="symbol"):
        order_manager.place_order("", "BUY", "MARKET", "0.001")


def test_market_order_missing_quantity(order_manager):
    with pytest.raises(ValidationError, match="quantity"):
        order_manager.place_order("BTCUSDT", "BUY", "MARKET", "")


# --- LIMIT order ---

def test_limit_order_payload(mock_client, order_manager):
    order_manager.place_order("BTCUSDT", "BUY", "LIMIT", "0.001", price="60000")
    payload = mock_client.post.call_args[0][1]
    assert payload["type"] == "LIMIT"
    assert payload["price"] == "60000"
    assert payload["timeInForce"] == "GTC"
    assert "stopPrice" not in payload


def test_limit_order_missing_price(order_manager):
    with pytest.raises(ValidationError, match="price"):
        order_manager.place_order("BTCUSDT", "BUY", "LIMIT", "0.001")


def test_limit_order_returns_response(mock_client, order_manager):
    response = order_manager.place_order("BTCUSDT", "BUY", "LIMIT", "0.001", price="60000")
    assert response["status"] == "FILLED"


# --- STOP_MARKET order ---

def test_stop_market_order_payload(mock_client, order_manager):
    order_manager.place_order("BTCUSDT", "SELL", "STOP_MARKET", "0.001", stop_price="55000")
    payload = mock_client.post.call_args[0][1]
    assert payload["type"] == "STOP_MARKET"
    assert payload["stopPrice"] == "55000"
    assert payload["timeInForce"] == "GTC"
    assert "price" not in payload


def test_stop_market_missing_stop_price(order_manager):
    with pytest.raises(ValidationError, match="stop_price"):
        order_manager.place_order("BTCUSDT", "SELL", "STOP_MARKET", "0.001")


# --- unknown order type ---

def test_unknown_order_type_raises(order_manager):
    with pytest.raises(ValidationError, match="order_type"):
        order_manager.place_order("BTCUSDT", "BUY", "UNKNOWN", "0.001")


# --- API errors propagate ---

def test_order_error_propagates(mock_client, order_manager):
    mock_client.post.side_effect = OrderError(400, "Invalid symbol.")
    with pytest.raises(OrderError):
        order_manager.place_order("BTCUSDT", "BUY", "MARKET", "0.001")


# --- correct endpoint used ---

def test_correct_endpoint_called(mock_client, order_manager):
    order_manager.place_order("BTCUSDT", "BUY", "MARKET", "0.001")
    endpoint = mock_client.post.call_args[0][0]
    assert endpoint == "/fapi/v1/order"
