import sys
import pytest
from unittest.mock import patch, MagicMock

from trading_bot.bot.exceptions import ValidationError, OrderError, NetworkError


def run_cli(args, env=None):
    default_env = {
        "BINANCE_API_KEY": "test_key",
        "BINANCE_API_SECRET": "test_secret",
    }
    env = {**default_env, **(env or {})}

    with patch.dict("os.environ", env, clear=False), \
         patch("trading_bot.cli.load_dotenv"):
        with patch("sys.argv", ["cli"] + args):
            try:
                from trading_bot import cli
                import importlib
                importlib.reload(cli)
                cli.main()
            except SystemExit as e:
                return e.code
    return 0


@pytest.fixture
def mock_order_success():
    with patch("trading_bot.cli.BinanceClient"), \
         patch("trading_bot.cli.OrderManager") as mock_om, \
         patch("trading_bot.cli.Validator") as mock_v:

        mock_v.return_value.validate.return_value = (
            "BTCUSDT", "BUY", "MARKET", "0.001", None, None
        )
        mock_om.return_value.place_order.return_value = {
            "orderId": 999,
            "status": "FILLED",
            "executedQty": "0.001",
            "avgPrice": "67000.00",
        }
        yield mock_om


def test_success_exit_code(mock_order_success, capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "k", "BINANCE_API_SECRET": "s"}), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"):
        with pytest.raises(SystemExit) as exc:
            from trading_bot.cli import main
            main()
    assert exc.value.code == 0


def test_success_output_contains_fields(mock_order_success, capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "k", "BINANCE_API_SECRET": "s"}), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"):
        with pytest.raises(SystemExit):
            from trading_bot.cli import main
            main()

    captured = capsys.readouterr()
    assert "999" in captured.out
    assert "FILLED" in captured.out
    assert "SUCCESS" in captured.out


def test_validation_error_exits_1(capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "k", "BINANCE_API_SECRET": "s"}), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"), \
         patch("trading_bot.cli.Validator") as mock_v, \
         patch("trading_bot.cli.BinanceClient"):
        mock_v.return_value.validate.side_effect = ValidationError("bad symbol")
        with pytest.raises(SystemExit) as exc:
            from trading_bot.cli import main
            main()

    assert exc.value.code == 1
    assert "FAILURE" in capsys.readouterr().err


def test_order_error_exits_2(capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "k", "BINANCE_API_SECRET": "s"}), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"), \
         patch("trading_bot.cli.Validator") as mock_v, \
         patch("trading_bot.cli.BinanceClient"), \
         patch("trading_bot.cli.OrderManager") as mock_om:
        mock_v.return_value.validate.return_value = ("BTCUSDT", "BUY", "MARKET", "0.001", None, None)
        mock_om.return_value.place_order.side_effect = OrderError(400, "Invalid symbol.")
        with pytest.raises(SystemExit) as exc:
            from trading_bot.cli import main
            main()

    assert exc.value.code == 2
    assert "FAILURE" in capsys.readouterr().err


def test_network_error_exits_3(capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "k", "BINANCE_API_SECRET": "s"}), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"), \
         patch("trading_bot.cli.Validator") as mock_v, \
         patch("trading_bot.cli.BinanceClient"), \
         patch("trading_bot.cli.OrderManager") as mock_om:
        mock_v.return_value.validate.return_value = ("BTCUSDT", "BUY", "MARKET", "0.001", None, None)
        mock_om.return_value.place_order.side_effect = NetworkError("timeout")
        with pytest.raises(SystemExit) as exc:
            from trading_bot.cli import main
            main()

    assert exc.value.code == 3
    assert "FAILURE" in capsys.readouterr().err


def test_missing_credentials_exits_1(capsys):
    with patch("sys.argv", ["cli", "--symbol", "BTCUSDT", "--side", "BUY",
                             "--order-type", "MARKET", "--quantity", "0.001"]), \
         patch.dict("os.environ", {"BINANCE_API_KEY": "", "BINANCE_API_SECRET": ""}, clear=False), \
         patch("trading_bot.cli.load_dotenv"), \
         patch("trading_bot.cli.setup_logging"):
        with pytest.raises(SystemExit) as exc:
            from trading_bot.cli import main
            main()

    assert exc.value.code == 1
