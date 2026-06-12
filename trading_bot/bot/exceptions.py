class TradingBotError(Exception):
    pass


class ValidationError(TradingBotError):
    pass


class OrderError(TradingBotError):
    def __init__(self, status_code: int, api_message: str) -> None:
        self.status_code = status_code
        self.api_message = api_message
        super().__init__(f"HTTP {status_code}: {api_message}")


class NetworkError(TradingBotError):
    pass
