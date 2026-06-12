import re
from decimal import Decimal, InvalidOperation

from trading_bot.bot.exceptions import ValidationError


class Validator:
    SYMBOL_PATTERN = re.compile(r'^[A-Z]{2,10}USDT$')
    VALID_SIDES = {"BUY", "SELL"}
    VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
    MAX_NUMERIC = Decimal("999999999.99")

    def validate(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        stop_price: str | None = None,
    ) -> tuple:
        symbol = symbol.upper() if isinstance(symbol, str) else symbol
        if not self.SYMBOL_PATTERN.match(symbol):
            raise ValidationError(
                f"Invalid field 'symbol': expected pattern [A-Z]{{2,10}}USDT, got {symbol!r}"
            )

        side = side.upper() if isinstance(side, str) else side
        if side not in self.VALID_SIDES:
            raise ValidationError(
                f"Invalid field 'side': expected one of {sorted(self.VALID_SIDES)}, got {side!r}"
            )

        order_type = order_type.upper() if isinstance(order_type, str) else order_type
        if order_type not in self.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid field 'order_type': expected one of {sorted(self.VALID_ORDER_TYPES)}, got {order_type!r}"
            )

        quantity_dec = self._validate_numeric("quantity", quantity)
        quantity_str = str(quantity_dec)

        price_str: str | None = None
        if order_type == "LIMIT":
            if price is None:
                raise ValidationError(
                    "Invalid field 'price': required for LIMIT orders; "
                    "expected a numeric value in range (0, 999999999.99]"
                )
            price_dec = self._validate_numeric("price", price)
            price_str = str(price_dec)
        elif order_type == "MARKET":
            price_str = None

        stop_price_str: str | None = None
        if order_type == "STOP_MARKET":
            if stop_price is None:
                raise ValidationError(
                    "Invalid field 'stop_price': required for STOP_MARKET orders; "
                    "expected a numeric value in range (0, 999999999.99]"
                )
            stop_price_dec = self._validate_numeric("stop_price", stop_price)
            stop_price_str = str(stop_price_dec)

        return (symbol, side, order_type, quantity_str, price_str, stop_price_str)

    def _validate_numeric(self, field_name: str, value: str) -> Decimal:
        try:
            dec = Decimal(str(value))
        except InvalidOperation:
            raise ValidationError(
                f"Invalid field {field_name!r}: expected a numeric value in "
                f"range (0, 999999999.99], got {value!r}"
            )

        if dec <= Decimal("0"):
            raise ValidationError(
                f"Invalid field {field_name!r}: value must be greater than 0, got {value!r}"
            )
        if dec > self.MAX_NUMERIC:
            raise ValidationError(
                f"Invalid field {field_name!r}: value must not exceed 999999999.99, got {value!r}"
            )

        return dec
