import argparse
import logging
import os
import sys

from dotenv import load_dotenv

from trading_bot.bot.client import BinanceClient
from trading_bot.bot.exceptions import NetworkError, OrderError, ValidationError
from trading_bot.bot.logging_config import setup_logging
from trading_bot.bot.orders import OrderManager
from trading_bot.bot.validators import Validator

logger = logging.getLogger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place USDT-M perpetual futures orders on the Binance Futures Testnet."
    )
    parser.add_argument("--symbol", type=str, required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", type=str, required=True, help="Order side: BUY or SELL")
    parser.add_argument("--order-type", type=str, required=True, dest="order_type", help="Order type: MARKET, LIMIT, or STOP_MARKET")
    parser.add_argument("--quantity", type=float, required=True, help="Contract quantity (positive number)")
    parser.add_argument("--price", type=float, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price", help="Stop trigger price (required for STOP_MARKET orders)")
    return parser


def main() -> None:
    setup_logging()
    load_dotenv()

    for var in ("BINANCE_API_KEY", "BINANCE_API_SECRET"):
        if not os.getenv(var, "").strip():
            print(f"ERROR: environment variable '{var}' is missing or empty", file=sys.stderr)
            sys.exit(1)

    args = build_parser().parse_args()

    try:
        validator = Validator()
        client = BinanceClient()
        order_manager = OrderManager(client)

        symbol, side, order_type, quantity, price, stop_price = validator.validate(
            args.symbol,
            args.side,
            args.order_type,
            str(args.quantity),
            str(args.price) if args.price is not None else None,
            str(args.stop_price) if args.stop_price is not None else None,
        )

        summary = (
            f"Order Request:\n"
            f"  Symbol: {symbol}\n"
            f"  Side: {side}\n"
            f"  Order Type: {order_type}\n"
            f"  Quantity: {quantity}"
        )
        if price is not None:
            summary += f"\n  Price: {price}"
        if stop_price is not None:
            summary += f"\n  Stop Price: {stop_price}"
        print(summary)

        response = order_manager.place_order(symbol, side, order_type, quantity, price, stop_price)

        print(f"orderId: {response['orderId']}")
        print(f"status: {response['status']}")
        print(f"executedQty: {response['executedQty']}")

        avg_price = response.get("avgPrice")
        if avg_price is not None and avg_price != "" and float(avg_price) != 0:
            print(f"avgPrice: {avg_price}")

        print("SUCCESS")
        sys.exit(0)

    except ValidationError as e:
        logger.error("ValidationError: %s", e, exc_info=True)
        print(f"FAILURE: {e}", file=sys.stderr)
        sys.exit(1)
    except OrderError as e:
        logger.error("OrderError: %s", e, exc_info=True)
        print(f"FAILURE: {e}", file=sys.stderr)
        sys.exit(2)
    except NetworkError as e:
        logger.error("NetworkError: %s", e, exc_info=True)
        print(f"FAILURE: {e}", file=sys.stderr)
        sys.exit(3)
    except Exception as e:
        logger.error("Unexpected error: %s", e, exc_info=True)
        print(f"FAILURE: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(4)


if __name__ == "__main__":
    main()
