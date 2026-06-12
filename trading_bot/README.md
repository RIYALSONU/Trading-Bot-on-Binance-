# 🚀 Binance Futures Trading Bot (Testnet)

A clean, professional Python CLI application for placing Market, Limit, and Stop-Market orders on the **Binance Futures USDT-M Testnet** — with structured logging, robust validation, and a guided interactive mode.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py         # Makes /bot a Python package
│   ├── client.py           # Binance API client (HMAC auth + REST calls)
│   ├── orders.py           # Order logic + terminal output formatting
│   ├── validators.py       # Input validation (isolated and reusable)
│   └── logging_config.py   # Dual logging: terminal + file
├── logs/                   # Auto-created; holds dated .log files
├── cli.py                  # ← Entry point; run this
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv

# Activate it:
# macOS/Linux:
source .venv/bin/activate

# Windows (CMD):
.venv\Scripts\activate.bat

# Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Go to → [https://testnet.binance.vision]
2. Click **"Log In with GitHub"** (or create an account)
3. Navigate to **API Key** section
4. Click **"Generate HMAC_SHA256 Key"** and copy both the **API Key** and **Secret Key**

> ⚠️ The secret is shown **only once** — copy it immediately!

### 5. Set environment variables

> **Never hardcode your keys in source code.**

**macOS / Linux:**
```bash
export BINANCE_API_KEY="paste_your_api_key_here"
export BINANCE_API_SECRET="paste_your_secret_here"
```

**Windows (Command Prompt):**
```cmd
set BINANCE_API_KEY=paste_your_api_key_here
set BINANCE_API_SECRET=paste_your_secret_here
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="paste_your_api_key_here"
$env:BINANCE_API_SECRET="paste_your_secret_here"
```

---

## ▶️ How to Run

### Check connectivity first
```bash
python cli.py --ping
```

### Market BUY order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Market SELL order
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit BUY order
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 50000
```

### Limit SELL order
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500
```

### Stop-Market order (Bonus)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000
```

### Interactive / guided mode
```bash
python cli.py --interactive
```

### Help / all options
```bash
python cli.py --help
```

---

## 📊 Example Terminal Output

```
╔══════════════════════════════════════════╗
║     🚀  Binance Futures Trading Bot      ║
║         Testnet (USDT-M)                 ║
╚══════════════════════════════════════════╝

────────────────────────────────────────────────────────────
  📋  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol                 BTCUSDT
  Side                   BUY
  Order Type             MARKET
  Quantity               0.01
────────────────────────────────────────────────────────────

────────────────────────────────────────────────────────────
  ✅  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID               3270635778
  Status                 FILLED
  Symbol                 BTCUSDT
  Side                   BUY
  Type                   MARKET
  Orig Quantity          0.01
  Executed Qty           0.01
  Avg Fill Price         $65,432.10
────────────────────────────────────────────────────────────

  🎉  Order placed successfully! ID: 3270635778 | Status: FILLED
```

---

## 📝 Logs

Logs are saved to `logs/trading_bot_YYYYMMDD.log`.

Each line records:
- Timestamp
- Log level (DEBUG / INFO / WARNING / ERROR)
- File + line number
- Message

Example log output:
```
[2024-01-15 10:30:00] [INFO    ] logging_config.py:52 → Logger initialised.
[2024-01-15 10:30:00] [INFO    ] client.py:75 → BinanceClient initialised (Testnet)
[2024-01-15 10:30:01] [INFO    ] orders.py:120 → Sending order: BUY MARKET BTCUSDT qty=0.01
[2024-01-15 10:30:01] [DEBUG   ] client.py:103 → POST https://testnet.binancefuture.com/fapi/v1/order
[2024-01-15 10:30:02] [INFO    ] client.py:75 → Order placed successfully. orderId=3270635778 status=FILLED
```

---

## 🔒 Security Notes

- **Never commit your API keys** to git or share them publicly.
- The Testnet uses fake money — no real funds are at risk.
- API keys are read from environment variables, never hardcoded.

---

## 🛠️ Assumptions

1. Only USDT-M Futures Testnet is supported (not Spot or COIN-M).
2. The `timeInForce` for LIMIT orders defaults to `GTC` (Good Till Cancelled).
3. Quantity precision depends on the symbol; Binance will reject invalid precision with a descriptive error.
4. The bot does not manage positions or check margin balance — it only places orders.

---

## 📦 Dependencies

| Package    | Purpose                          |
|------------|----------------------------------|
| `requests` | HTTP client for Binance REST API |

No third-party Binance SDK used — all API calls are built from scratch using `requests` for full transparency and control.

---

*Built for Primetrade.ai Python Developer Internship Application*
