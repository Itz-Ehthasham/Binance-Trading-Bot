import os
import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_binance_client():
    client = MagicMock()
    client.post.return_value = {
        "orderId": 123456,
        "status": "FILLED",
        "executedQty": "0.001",
        "avgPrice": "67000.00",
    }
    return client


@pytest.fixture
def sample_market_order():
    return {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": "0.001",
    }


@pytest.fixture
def sample_limit_order():
    return {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "LIMIT",
        "quantity": "0.001",
        "price": "60000.00",
    }


@pytest.fixture
def env_with_credentials(monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "test_api_key")
    monkeypatch.setenv("BINANCE_API_SECRET", "test_api_secret")
