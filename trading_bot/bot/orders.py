import logging

from trading_bot.bot.client import BinanceClient
from trading_bot.bot.exceptions import ValidationError

logger = logging.getLogger("trading_bot.orders")

ORDER_ENDPOINT = "/fapi/v1/order"


class OrderManager:
    ORDER_ENDPOINT: str = ORDER_ENDPOINT

    def __init__(self, client: BinanceClient) -> None:
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        stop_price: str | None = None,
    ) -> dict:
        if order_type == "MARKET":
            if not symbol:
                raise ValidationError("symbol is required for MARKET orders.")
            if not side:
                raise ValidationError("side is required for MARKET orders.")
            if not quantity:
                raise ValidationError("quantity is required for MARKET orders.")

            payload = {
                "symbol": symbol,
                "side": side,
                "type": "MARKET",
                "quantity": quantity,
            }

        elif order_type == "LIMIT":
            if not symbol:
                raise ValidationError("symbol is required for LIMIT orders.")
            if not side:
                raise ValidationError("side is required for LIMIT orders.")
            if not quantity:
                raise ValidationError("quantity is required for LIMIT orders.")
            if not price:
                raise ValidationError("price is required and must be a positive value for LIMIT orders.")

            payload = {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "quantity": quantity,
                "price": price,
                "timeInForce": "GTC",
            }

        elif order_type == "STOP_MARKET":
            if not symbol:
                raise ValidationError("symbol is required for STOP_MARKET orders.")
            if not side:
                raise ValidationError("side is required for STOP_MARKET orders.")
            if not quantity:
                raise ValidationError("quantity is required for STOP_MARKET orders.")
            if not stop_price:
                raise ValidationError("stop_price is required and must be a positive value for STOP_MARKET orders.")

            payload = {
                "symbol": symbol,
                "side": side,
                "type": "STOP_MARKET",
                "quantity": quantity,
                "stopPrice": stop_price,
                "timeInForce": "GTC",
            }

        else:
            raise ValidationError(
                f"Unknown order_type '{order_type}'. Accepted values are: MARKET, LIMIT, STOP_MARKET."
            )

        logger.debug("Constructed order payload: %s", payload)
        return self.client.post(self.ORDER_ENDPOINT, payload)
