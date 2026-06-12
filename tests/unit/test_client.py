import pytest
from unittest.mock import patch, MagicMock
import requests.exceptions

from trading_bot.bot.client import BinanceClient
from trading_bot.bot.exceptions import NetworkError, OrderError


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "test_key")
    monkeypatch.setenv("BINANCE_API_SECRET", "test_secret")
    return BinanceClient()


# --- credentials ---

def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("BINANCE_API_KEY", raising=False)
    monkeypatch.setenv("BINANCE_API_SECRET", "secret")
    with pytest.raises(NetworkError, match="BINANCE_API_KEY"):
        BinanceClient()


def test_missing_api_secret_raises(monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "key")
    monkeypatch.delenv("BINANCE_API_SECRET", raising=False)
    with pytest.raises(NetworkError, match="BINANCE_API_SECRET"):
        BinanceClient()


def test_empty_api_key_raises(monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "   ")
    monkeypatch.setenv("BINANCE_API_SECRET", "secret")
    with pytest.raises(NetworkError):
        BinanceClient()


# --- signing ---

def test_sign_params_adds_timestamp(client):
    signed = client._sign_params({"symbol": "BTCUSDT"})
    assert "timestamp" in signed
    assert isinstance(signed["timestamp"], int)
    assert signed["timestamp"] > 0


def test_sign_params_adds_recv_window(client):
    signed = client._sign_params({"symbol": "BTCUSDT"})
    assert signed["recvWindow"] == 10000


def test_sign_params_adds_signature(client):
    signed = client._sign_params({"symbol": "BTCUSDT"})
    assert "signature" in signed
    assert len(signed["signature"]) == 64


def test_sign_params_signature_is_last_key(client):
    signed = client._sign_params({"symbol": "BTCUSDT", "side": "BUY"})
    assert list(signed.keys())[-1] == "signature"


def test_sign_params_does_not_mutate_input(client):
    original = {"symbol": "BTCUSDT"}
    client._sign_params(original)
    assert original == {"symbol": "BTCUSDT"}


# --- POST success ---

def test_post_returns_json_on_200(client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"orderId": 1, "status": "FILLED"}
    mock_response.text = '{"orderId": 1}'

    with patch("requests.post", return_value=mock_response), \
         patch.object(client, "_get_server_time", return_value=1700000000000):
        result = client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})

    assert result["orderId"] == 1


def test_post_sends_api_key_header(client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}
    mock_response.text = "{}"

    with patch("requests.post", return_value=mock_response) as mock_post, \
         patch.object(client, "_get_server_time", return_value=1700000000000):
        client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})

    headers = mock_post.call_args[1]["headers"]
    assert headers["X-MBX-APIKEY"] == "test_key"


# --- POST errors ---

def test_post_raises_order_error_on_non_200(client):
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"msg": "Invalid symbol."}
    mock_response.text = '{"msg": "Invalid symbol."}'

    with patch("requests.post", return_value=mock_response), \
         patch.object(client, "_get_server_time", return_value=1700000000000):
        with pytest.raises(OrderError) as exc_info:
            client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})

    assert exc_info.value.status_code == 400
    assert "Invalid symbol." in str(exc_info.value)


def test_post_raises_network_error_on_timeout(client):
    with patch("requests.post", side_effect=requests.exceptions.Timeout()), \
         patch.object(client, "_get_server_time", return_value=1700000000000):
        with pytest.raises(NetworkError, match="/fapi/v1/order"):
            client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})


def test_post_raises_network_error_on_connection_error(client):
    with patch("requests.post", side_effect=requests.exceptions.ConnectionError()), \
         patch.object(client, "_get_server_time", return_value=1700000000000):
        with pytest.raises(NetworkError):
            client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})


# --- secret redaction in logs ---

def test_secret_not_in_logs(client, caplog):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}
    mock_response.text = "{}"

    import logging
    with patch("requests.post", return_value=mock_response), \
         patch.object(client, "_get_server_time", return_value=1700000000000), \
         caplog.at_level(logging.INFO, logger="trading_bot.client"):
        client.post("/fapi/v1/order", {"symbol": "BTCUSDT"})

    for record in caplog.records:
        assert "test_secret" not in record.getMessage()
