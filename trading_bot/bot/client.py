import hashlib
import hmac
import logging
import os
import time
import urllib.parse

import requests
import requests.exceptions

from trading_bot.bot.exceptions import NetworkError, OrderError

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    BASE_URL: str = BASE_URL

    def __init__(self) -> None:
        api_key = os.environ.get("BINANCE_API_KEY", "")
        api_secret = os.environ.get("BINANCE_API_SECRET", "")

        if not api_key or not api_key.strip():
            raise NetworkError("Credentials not configured: BINANCE_API_KEY is absent or empty.")
        if not api_secret or not api_secret.strip():
            raise NetworkError("Credentials not configured: BINANCE_API_SECRET is absent or empty.")

        self._api_key: str = api_key
        self._api_secret: str = api_secret

    def _get_server_time(self) -> int:
        try:
            response = requests.get(self.BASE_URL + "/fapi/v1/time", timeout=5)
            if response.status_code == 200:
                return response.json()["serverTime"]
        except Exception:
            pass
        logger.warning("Could not fetch server time; falling back to local clock.")
        return int(time.time() * 1000)

    def _sign_params(self, params: dict) -> dict:
        signed = dict(params)
        signed["timestamp"] = self._get_server_time()
        signed["recvWindow"] = 10000

        query_string = urllib.parse.urlencode(signed)
        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        signed["signature"] = signature
        return signed

    def post(self, path: str, params: dict) -> dict:
        signed_params = self._sign_params(params)

        sanitised = {
            k: ("***REDACTED***" if str(v) == self._api_secret else v)
            for k, v in signed_params.items()
        }
        logger.info("POST %s | params: %s", path, sanitised)

        headers = {"X-MBX-APIKEY": self._api_key}
        url = self.BASE_URL + path

        try:
            response = requests.post(url, data=signed_params, headers=headers)
        except requests.exceptions.Timeout:
            raise NetworkError(f"Request to {path} timed out.")
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection error while reaching {path}: {exc}")

        body = response.text
        if len(body) > 1024:
            body = body[:1024] + "...[truncated]"
        logger.info("Response %d | %s", response.status_code, body)

        if response.status_code == 200:
            return response.json()

        try:
            api_message = response.json().get("msg", response.text)
        except Exception:
            api_message = response.text

        raise OrderError(response.status_code, api_message)
