# Binance Futures Testnet Trading Bot

A production-quality Python command-line application built to place Futures orders (USDT-M) on the **Binance Futures Testnet**.

Built with a modular architecture, clean separation of concerns, robust input validation, comprehensive error handling, and structured file logging.

---

## Features

- **Order Types Supported**: `MARKET` and `LIMIT` (plus `STOP_LIMIT` bonus support).
- **Sides Supported**: `BUY` and `SELL`.
- **Validation**: Strict input validation for trading pair symbols, sides, order types, quantities, and limit prices with informative error feedback.
- **Logging**: Request, response, and error details logged to `logs/bot.log` with timestamp formatting. API secrets are strictly protected.
- **Clean Output**: Clear ASCII banners summarizing order requests and parsed responses (`orderId`, `status`, `executedQty`, `avgPrice`).
- **Error Handling**: Graceful error management for invalid CLI inputs, Binance API rejections, configuration issues, and network failures.

---

## Project Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance client wrapper (get_client)
│   ├── orders.py            # Business logic for order placement
│   ├── validators.py        # Input validation logic
│   ├── logging_config.py    # Centralized logging setup
│   ├── exceptions.py       # Custom exception hierarchy
│   └── utils.py             # CLI output formatting & helpers
│
├── logs/
│   └── bot.log              # Log file storing requests, responses, & errors
│
├── cli.py                   # Main CLI entry point
├── README.md                # Project documentation
├── requirements.txt         # Dependencies
├── .env.example             # Environment variable template
└── .gitignore               # Ignored files (.env, logs/*.log, etc.)
```

---

## Setup & Installation

### 1. Prerequisites

- Python 3.11 or higher (`python3 --version`)
- Active Binance Futures Testnet account (generate credentials at [https://testnet.binancefuture.com](https://testnet.binancefuture.com))

### 2. Clone Repository & Create Virtual Environment

```bash
git clone https://github.com/Jerry-britto/CLI-Trading-Bot.git
cd trading_bot

# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configuration

Create a `.env` file in the project root directory by copying `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` and insert your Binance Futures Testnet API key and secret:

```env
BINANCE_API_KEY=your_binance_testnet_api_key_here
BINANCE_API_SECRET=your_binance_testnet_api_secret_here
```

> **Note**: Never share or commit your `.env` file. It is excluded via `.gitignore`.

---

## Usage & Run Examples

### 1. Place a MARKET Order

Place a Market **BUY** order for 0.001 BTC:

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

**Output Example:**
```
==============================
ORDER REQUEST
==============================
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.001
==============================
==============================
ORDER RESPONSE
==============================
Order ID      : 23187291164
Status        : FILLED
Executed Qty  : 0.001
Average Price : 66508.50
==============================
```

---

### 2. Place a LIMIT Order

Place a Limit **SELL** order for 0.001 BTC at $110,000:

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 110000
```

**Output Example:**
```
==============================
ORDER REQUEST
==============================
Symbol   : BTCUSDT
Side     : SELL
Type     : LIMIT
Quantity : 0.001
Price    : 110000.0
==============================
==============================
ORDER RESPONSE
==============================
Order ID      : 23187300868
Status        : NEW
Executed Qty  : 0.0
Average Price : 110000.00
==============================
```

---

### 3. Error Handling Examples

#### Invalid Side Input
```bash
python cli.py --symbol BTCUSDT --side HOLD --type MARKET --quantity 0.001
```
**Output:**
```
Order Failed
Reason
Invalid order side 'HOLD'. Must be one of: BUY, SELL.
```

#### Missing Price for Limit Order
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001
```
**Output:**
```
Order Failed
Reason
Price is required for LIMIT orders.
```

---

## Logging

All order submissions, API responses, validation errors, and API failures are logged to `logs/bot.log`.

**Sample Log Entries (`logs/bot.log`):**
```
2026-07-21 22:23:32 | INFO | Initializing Binance Futures Client targeting Testnet (https://testnet.binancefuture.com)
2026-07-21 22:23:32 | INFO | Sending MARKET order
2026-07-21 22:23:32 | INFO | Symbol=BTCUSDT
2026-07-21 22:23:32 | INFO | Side=BUY
2026-07-21 22:23:32 | INFO | Type=MARKET
2026-07-21 22:23:32 | INFO | Quantity=0.001
2026-07-21 22:23:33 | INFO | Binance Response={'orderId': 23187291164, 'status': 'NEW', ...}
```

---

## Key Assumptions & Design Decisions

1. **Binance Futures Testnet Endpoint**: Base URL is configured as `https://testnet.binancefuture.com/fapi/v1` (`testnet=True`).
2. **USDT-M Futures**: All trading operations target USDT-margined contracts (e.g. `BTCUSDT`).
3. **API Credentials**: API Key and Secret are loaded strictly from `.env` or system environment variables. Missing credentials raise a `ConfigurationError`.
4. **Average Price Calculation**: For Market orders where `avgPrice` is pending in the initial placement response, the bot automatically retrieves filled order details from Binance to report the exact executed average price.
