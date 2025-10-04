# Trading Calculator

Professional desktop application for calculating stop loss, take profit, and position sizing for trading.

## Features

- ✅ Elegant dark theme interface
- ✅ Automatic calculation with ATR or manual setup
- ✅ Real-time price fetching (CCXT + fallbacks)
- ✅ Support for spot and futures with leverage
- ✅ CSV export and clipboard copy functionality
- ✅ Complete validations and error handling
- ✅ Calculation history logging

## Installation

1. **Clone/download** this project
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python trading_calculator_english.py
   ```

## Create executable (.exe)

### Option 1: Basic PyInstaller
```bash
pyinstaller --onefile --windowed --name="TradingCalculator" trading_calculator_english.py
```

### Option 2: Advanced PyInstaller
```bash
pyinstaller --onefile --windowed --name="TradingCalculator" --icon=assets/icon.ico --add-data "assets;assets" trading_calculator_english.py
```

### Option 3: Use .spec file (included)
```bash
pyinstaller TradingCalculator.spec
```

The executable will be generated in the `dist/` folder.

## Usage

### Main fields:
- **Account Balance**: Your account capital in USD
- **Risk**: Percentage you're willing to lose (0.5%, 1%, 1.5%, 2% or custom)
- **Asset**: Select BTC/USDT, ETH/USDT or enter custom symbol
- **Direction**: Long (buy) or Short (sell)
- **Entry**: Use current market price or enter manual price
- **SL Mode**: 
  - **Auto (ATR)**: Calculate stop loss using Average True Range
  - **Manual**: Define distance in $ or %
- **R:R**: Risk:Reward ratio (1:1, 1:2, 1:3 or custom)
- **Leverage**: For futures only (default: 1 for spot)

### Calculation example:
- Balance: $1000
- Risk: 1% ($10)
- BTC/USDT at $117,500
- ATR: 800, Multiplier: 0.5
- Stop Loss: $117,100 (distance: $400)
- Position Size: 0.025 BTC ($10 ÷ $400)
- Take Profit (1:2): $118,300

## Formulas used

### Dollar risk:
```
dollar_risk = account_balance × (risk_percent / 100)
```

### Stop Loss (ATR):
```
stop_distance = ATR × multiplier
stop_price = entry_price ± stop_distance
```

### Position size:
```
risk_per_unit = |entry_price - stop_price|
position_size = dollar_risk / risk_per_unit

// For futures:
position_size = (dollar_risk × leverage) / risk_per_unit
```

### Take Profit:
```
tp_distance = risk_per_unit × reward_ratio
tp_price = entry_price ± tp_distance
```

## Project structure

```
TradingCalculator/
├── trading_calculator_english.py  # Main application (English)
├── main_tkinter.py               # Alternative Tkinter version
├── main.py                       # PySimpleGUI version (requires special install)
├── requirements.txt              # Project dependencies
├── TradingCalculator.spec       # PyInstaller configuration
├── README.md                    # This file
├── utils/
│   ├── __init__.py
│   ├── pricing.py               # Price fetching (CCXT, yfinance, CoinGecko)
│   └── math.py                 # Position and risk calculations
├── tests/
│   ├── __init__.py
│   ├── test_pricing.py          # Price and ATR tests
│   └── test_math.py            # Mathematical calculation tests
└── assets/
    └── icon.ico                # Application icon (optional)
```

## Tests

Run unit tests:
```bash
pytest tests/
```

## Data sources

1. **CCXT**: Binance, Coinbase, Kraken
2. **yfinance**: Fallback for historical data
3. **CoinGecko API**: Fallback for current prices

## Limitations and disclaimers

- ⚠️ **This tool is for educational purposes only**
- ⚠️ **I am not a financial advisor**
- ⚠️ **Use orders at your own risk**
- ⚠️ **Always verify calculations before trading**

## Troubleshooting

### Error "Cannot fetch price"
- Check your internet connection
- Try a different symbol
- Symbol must be in "BASE/QUOTE" format (e.g., BTC/USDT)

### Error "Division by zero"
- Make sure stop loss is not equal to entry price
- For LONG: stop loss must be lower than entry
- For SHORT: stop loss must be higher than entry

### Executable doesn't work
- Install Microsoft Visual C++ Redistributable
- Run from terminal to see errors: `TradingCalculator.exe`

## Development

To contribute or modify:

1. Fork the project
2. Create branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Create Pull Request

## License

MIT License - see LICENSE file for details.