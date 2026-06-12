# Binance Futures Trading Bot

A Python 3.9+ CLI application for placing USDT-M perpetual futures orders on the **Binance Futures Testnet**. Supports MARKET, LIMIT, and STOP_MARKET order types with HMAC-SHA256 signed requests.

---

## Requirements

- Python **3.9+**
- A Binance Futures Testnet account with API credentials

---

## Binance Futures Testnet Setup

1. Go to [testnet.binancefuture.com](https://testnet.binancefuture.com) and sign in (or register).
2. Navigate to **API Management** and generate a new API key/secret pair.
3. Copy both values — you will need them in the Configuration step below.

> The testnet is completely separate from live Binance. No real funds are involved.

---

## Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd Binance-Trading-Bot

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your .env file from the template
copy .env.example .env        # Windows
cp .env.example .env          # macOS / Linux
```

Then open `.env` and fill in your credentials:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## Configuration

Credentials are read from environment variables (or a `.env` file in the working directory).

| Variable              | Required | Description                              |
|-----------------------|----------|------------------------------------------|
| `BINANCE_API_KEY`     | yes      | Testnet public API key                   |
| `BINANCE_API_SECRET`  | yes      | Testnet secret key used to sign requests |

The `.env` file is loaded automatically at startup. OS environment variables take precedence over `.env` values.

---

## Usage

Run the bot via the `trading_bot.cli` module:

```bash
python -m trading_bot.cli --symbol <SYMBOL> --side <BUY|SELL> --order-type <TYPE> --quantity <QTY> [--price <PRICE>] [--stop-price <STOP>]
```

### Example — MARKET order

```bash
python -m trading_bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001
```

**Sample output:**

```
Order Request:
  Symbol: BTCUSDT
  Side: BUY
  Order Type: MARKET
  Quantity: 0.001
orderId: 3942581
status: FILLED
executedQty: 0.001
avgPrice: 67432.10
SUCCESS
```

### Example — LIMIT order

```bash
python -m trading_bot.cli \
  --symbol ETHUSDT \
  --side SELL \
  --order-type LIMIT \
  --quantity 0.1 \
  --price 3500.00
```

**Sample output:**

```
Order Request:
  Symbol: ETHUSDT
  Side: SELL
  Order Type: LIMIT
  Quantity: 0.1
  Price: 3500.00
orderId: 3942582
status: NEW
executedQty: 0
SUCCESS
```

### Example — STOP_MARKET order

```bash
python -m trading_bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --order-type STOP_MARKET \
  --quantity 0.001 \
  --stop-price 65000.00
```

---

## CLI Arguments

| Flag            | Type  | Required | Description                                               |
|-----------------|-------|----------|-----------------------------------------------------------|
| `--symbol`      | str   | yes      | Trading pair symbol, e.g. `BTCUSDT`, `ETHUSDT`           |
| `--side`        | str   | yes      | Order side: `BUY` or `SELL`                              |
| `--order-type`  | str   | yes      | Order type: `MARKET`, `LIMIT`, or `STOP_MARKET`          |
| `--quantity`    | float | yes      | Contract quantity — must be positive, max `999999999.99` |
| `--price`       | float | no       | Limit price — required for `LIMIT` orders                |
| `--stop-price`  | float | no       | Stop trigger price — required for `STOP_MARKET` orders   |

---

## Exit Codes

| Code | Meaning                                             |
|------|-----------------------------------------------------|
| `0`  | Order placed successfully                           |
| `1`  | Missing credentials or validation error             |
| `2`  | API returned a non-200 response (OrderError)        |
| `3`  | Network timeout or connection failure (NetworkError)|
| `4`  | Unexpected exception                                |

On any non-zero exit, a `FAILURE: <reason>` line is printed to **stderr**.

---

## Logging

The bot writes structured UTC logs to `trading_bot.log` (rotating, max 5 MB, 3 backups) and mirrors `WARNING`+ messages to stderr.

```
2024-01-15T12:00:00.000Z  INFO      trading_bot.client  POST /fapi/v1/order | params: symbol=BTCUSDT ...
2024-01-15T12:00:00.123Z  INFO      trading_bot.client  Response 200 | {"orderId":3942581,"status":"FILLED",...}
```

The `BINANCE_API_SECRET` value is always redacted as `***REDACTED***` in logs.

---

## Running Tests

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

Run only unit tests:

```bash
pytest tests/unit
```

---

## Project Structure

```
Binance-Trading-Bot/
├── trading_bot/
│   ├── cli.py                  # CLI entry point (argparse + main())
│   └── bot/
│       ├── client.py           # BinanceClient — HTTP + HMAC signing
│       ├── orders.py           # OrderManager — payload construction
│       ├── validators.py       # Validator — input normalisation & validation
│       ├── exceptions.py       # Typed exceptions (ValidationError, OrderError, NetworkError)
│       └── logging_config.py   # Rotating file + stderr logger setup
├── tests/
│   ├── unit/                   # Unit tests per module
│   └── integration/            # End-to-end flow tests
├── .env.example                # Credentials template
├── requirements.txt            # Pinned dependencies
└── README.md
```
