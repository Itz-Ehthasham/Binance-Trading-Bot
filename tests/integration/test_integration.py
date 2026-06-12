import ast
import pytest
from unittest.mock import patch, MagicMock
import requests.exceptions

from trading_bot.bot.exceptions import ValidationError, NetworkError, OrderError


SUCCESSFUL_RESPONSE = {
    "orderId": 123456,
    "status": "FILLED",
    "executedQty": "0.001",
    "avgPrice": "67000.00",
}


def invoke_main(args):
    with patch("sys.argv", ["cli"] + args), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"):
        from trading_bot.cli import main
        with pytest.raises(SystemExit) as exc:
            main()
        return exc.value.code


@pytest.fixture(autouse=True)
def set_credentials(monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "test_key")
    monkeypatch.setenv("BINANCE_API_SECRET", "test_secret")


# --- full flow tests ---

def test_full_market_order_flow(capsys):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = SUCCESSFUL_RESPONSE
    mock_resp.text = str(SUCCESSFUL_RESPONSE)

    with patch("requests.get") as mock_get, patch("requests.post", return_value=mock_resp):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"serverTime": 1700000000000}
        code = invoke_main(["--symbol", "BTCUSDT", "--side", "BUY",
                            "--order-type", "MARKET", "--quantity", "0.001"])

    assert code == 0
    assert "SUCCESS" in capsys.readouterr().out


def test_full_limit_order_flow(capsys):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {**SUCCESSFUL_RESPONSE, "status": "NEW"}
    mock_resp.text = "{}"

    with patch("requests.get") as mock_get, patch("requests.post", return_value=mock_resp):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"serverTime": 1700000000000}
        code = invoke_main(["--symbol", "ETHUSDT", "--side", "BUY",
                            "--order-type", "LIMIT", "--quantity", "0.1",
                            "--price", "3000"])

    assert code == 0
    assert "SUCCESS" in capsys.readouterr().out


def test_validation_error_exits_nonzero(capsys):
    code = invoke_main(["--symbol", "INVALID", "--side", "BUY",
                        "--order-type", "MARKET", "--quantity", "0.001"])
    assert code != 0
    assert "FAILURE" in capsys.readouterr().err


def test_network_error_exits_nonzero(capsys):
    with patch("requests.get") as mock_get, \
         patch("requests.post", side_effect=requests.exceptions.Timeout()):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"serverTime": 1700000000000}
        code = invoke_main(["--symbol", "BTCUSDT", "--side", "BUY",
                            "--order-type", "MARKET", "--quantity", "0.001"])

    assert code != 0
    assert "FAILURE" in capsys.readouterr().err


def test_order_error_exits_nonzero(capsys):
    mock_resp = MagicMock()
    mock_resp.status_code = 400
    mock_resp.json.return_value = {"msg": "Invalid symbol."}
    mock_resp.text = '{"msg": "Invalid symbol."}'

    with patch("requests.get") as mock_get, patch("requests.post", return_value=mock_resp):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"serverTime": 1700000000000}
        code = invoke_main(["--symbol", "BTCUSDT", "--side", "BUY",
                            "--order-type", "MARKET", "--quantity", "0.001"])

    assert code != 0
    assert "FAILURE" in capsys.readouterr().err


# --- layer separation (AST checks) ---

def test_orders_does_not_import_requests():
    with open("trading_bot/bot/orders.py") as f:
        tree = ast.parse(f.read())
    imports = [
        node.names[0].name if isinstance(node, ast.Import) else node.module
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    assert "requests" not in imports
    assert "httpx" not in imports


def test_client_does_not_import_argparse():
    with open("trading_bot/bot/client.py") as f:
        tree = ast.parse(f.read())
    imports = [
        node.names[0].name if isinstance(node, ast.Import) else node.module
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    assert "argparse" not in imports


def test_orders_does_not_import_argparse():
    with open("trading_bot/bot/orders.py") as f:
        tree = ast.parse(f.read())
    imports = [
        node.names[0].name if isinstance(node, ast.Import) else node.module
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    assert "argparse" not in imports
