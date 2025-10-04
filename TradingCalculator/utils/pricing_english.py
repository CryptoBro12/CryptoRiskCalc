"""
English Version - Real-time Price Data Fetching
Multi-exchange support with fallback mechanisms
All text and variable names translated to English
"""

import ccxt
import yfinance as yf
import requests
import pandas as pd
from typing import Optional, Dict, Any, List, Tuple
import time
from datetime import datetime, timedelta


# Exchange configuration with English naming
EXCHANGE_CONFIG = {
    'binance': {
        'class': ccxt.binance,
        'name': 'Binance',
        'supports_futures': True,
        'rate_limit': 1200  # requests per minute
    },
    'coinbase': {
        'class': ccxt.coinbasepro,
        'name': 'Coinbase Pro', 
        'supports_futures': False,
        'rate_limit': 10  # requests per second
    },
    'kraken': {
        'class': ccxt.kraken,
        'name': 'Kraken',
        'supports_futures': True,
        'rate_limit': 1  # request per second
    },
    'okx': {
        'class': ccxt.okx,
        'name': 'OKX',
        'supports_futures': True,
        'rate_limit': 20  # requests per second
    }
}

# Tick size mapping for common symbols
TICK_SIZES = {
    'BTC/USDT': 0.01,
    'ETH/USDT': 0.01,
    'BNB/USDT': 0.001,
    'ADA/USDT': 0.0001,
    'SOL/USDT': 0.001,
    'XRP/USDT': 0.0001,
    'DOGE/USDT': 0.00001,
    'MATIC/USDT': 0.0001,
    'DOT/USDT': 0.001,
    'AVAX/USDT': 0.001,
    'default': 0.00001
}


class PriceDataFetcher:
    """
    Multi-source price data fetcher with English interface
    Supports CCXT exchanges, Yahoo Finance, and CoinGecko
    """
    
    def __init__(self):
        """Initialize fetcher with exchange connections"""
        self.exchanges = {}
        self.last_request_time = {}
        self.error_count = {}
        
        # Initialize available exchanges
        self._initialize_exchanges()
        
    def _initialize_exchanges(self):
        """Initialize exchange connections"""
        for exchange_id, config in EXCHANGE_CONFIG.items():
            try:
                exchange = config['class']({
                    'apiKey': '',  # Add your API keys here if needed
                    'secret': '',
                    'timeout': 30000,
                    'enableRateLimit': True,
                })
                
                # Test connection
                exchange.load_markets()
                self.exchanges[exchange_id] = exchange
                self.error_count[exchange_id] = 0
                print(f"✅ {config['name']} connected successfully")
                
            except Exception as e:
                print(f"❌ Failed to connect to {config['name']}: {e}")
                self.error_count[exchange_id] = 999  # Mark as unavailable
    
    def get_market_price(self, symbol: str, preferred_exchange: str = 'binance') -> Optional[float]:
        """
        Get current market price for a trading pair
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            preferred_exchange: Preferred exchange to try first
            
        Returns:
            Current market price or None if failed
        """
        # Standardize symbol format
        symbol = self._standardize_symbol(symbol)
        
        # Try preferred exchange first
        if preferred_exchange in self.exchanges:
            price = self._get_price_from_exchange(symbol, preferred_exchange)
            if price:
                return price
        
        # Try other exchanges as fallback
        for exchange_id in self.exchanges:
            if exchange_id != preferred_exchange:
                price = self._get_price_from_exchange(symbol, exchange_id)
                if price:
                    return price
        
        # Try alternative data sources
        return self._get_price_from_alternatives(symbol)
    
    def _get_price_from_exchange(self, symbol: str, exchange_id: str) -> Optional[float]:
        """Get price from specific exchange"""
        try:
            exchange = self.exchanges[exchange_id]
            
            # Check rate limiting
            if self._is_rate_limited(exchange_id):
                return None
            
            # Fetch ticker
            ticker = exchange.fetch_ticker(symbol)
            price = ticker['last']  # Last traded price
            
            if price and price > 0:
                self.last_request_time[exchange_id] = time.time()
                return float(price)
                
        except Exception as e:
            self.error_count[exchange_id] += 1
            print(f"Error fetching {symbol} from {exchange_id}: {e}")
            
        return None
    
    def _get_price_from_alternatives(self, symbol: str) -> Optional[float]:
        """Get price from alternative sources (Yahoo Finance, CoinGecko)"""
        
        # Try Yahoo Finance for crypto
        try:
            price = self._get_yahoo_price(symbol)
            if price:
                return price
        except Exception as e:
            print(f"Yahoo Finance error: {e}")
        
        # Try CoinGecko
        try:
            price = self._get_coingecko_price(symbol)
            if price:
                return price
        except Exception as e:
            print(f"CoinGecko error: {e}")
            
        return None
    
    def _get_yahoo_price(self, symbol: str) -> Optional[float]:
        """Get price from Yahoo Finance"""
        # Convert symbol format for Yahoo (BTC/USDT -> BTC-USD)
        yahoo_symbol = symbol.replace('/USDT', '-USD').replace('/USD', '-USD')
        
        try:
            ticker = yf.Ticker(yahoo_symbol)
            data = ticker.history(period='1d', interval='1m')
            
            if not data.empty:
                return float(data['Close'].iloc[-1])
                
        except Exception:
            pass
            
        return None
    
    def _get_coingecko_price(self, symbol: str) -> Optional[float]:
        """Get price from CoinGecko API"""
        try:
            # Extract base currency (BTC from BTC/USDT)
            base_currency = symbol.split('/')[0].lower()
            
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': f'{base_currency}',
                'vs_currencies': 'usd'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if base_currency in data and 'usd' in data[base_currency]:
                return float(data[base_currency]['usd'])
                
        except Exception:
            pass
            
        return None
    
    def get_atr_data(self, symbol: str, period: int = 14, timeframe: str = '1h',
                     exchange: str = 'binance') -> Optional[float]:
        """
        Calculate ATR (Average True Range) for given symbol
        
        Args:
            symbol: Trading pair
            period: ATR period (default 14)
            timeframe: Candlestick timeframe ('1m', '5m', '1h', '1d')
            exchange: Exchange to fetch data from
            
        Returns:
            ATR value or None if failed
        """
        try:
            symbol = self._standardize_symbol(symbol)
            
            if exchange not in self.exchanges:
                return None
            
            exchange_obj = self.exchanges[exchange]
            
            # Fetch OHLCV data
            limit = period + 50  # Extra candles for stability
            ohlcv = exchange_obj.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            if len(ohlcv) < period:
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # Calculate ATR
            atr_value = self._calculate_atr(df, period)
            return atr_value
            
        except Exception as e:
            print(f"Error calculating ATR for {symbol}: {e}")
            return None
    
    def _calculate_atr(self, df: pd.DataFrame, period: int) -> float:
        """Calculate Average True Range"""
        # Calculate True Range components
        df['high_low'] = df['high'] - df['low']
        df['high_close'] = abs(df['high'] - df['close'].shift(1))
        df['low_close'] = abs(df['low'] - df['close'].shift(1))
        
        # True Range is the maximum of the three
        df['true_range'] = df[['high_low', 'high_close', 'low_close']].max(axis=1)
        
        # ATR is the rolling average of True Range
        atr_value = df['true_range'].rolling(window=period).mean().iloc[-1]
        
        return float(atr_value)
    
    def get_symbol_info(self, symbol: str, exchange: str = 'binance') -> Dict[str, Any]:
        """
        Get detailed symbol information
        
        Args:
            symbol: Trading pair
            exchange: Exchange to query
            
        Returns:
            Dictionary with symbol details
        """
        try:
            symbol = self._standardize_symbol(symbol)
            
            if exchange not in self.exchanges:
                return {}
            
            exchange_obj = self.exchanges[exchange]
            markets = exchange_obj.load_markets()
            
            if symbol in markets:
                market = markets[symbol]
                return {
                    'symbol': symbol,
                    'base_currency': market['base'],
                    'quote_currency': market['quote'],
                    'min_amount': market['limits']['amount']['min'],
                    'max_amount': market['limits']['amount']['max'],
                    'min_price': market['limits']['price']['min'],
                    'max_price': market['limits']['price']['max'],
                    'tick_size': market['precision']['price'],
                    'lot_size': market['precision']['amount'],
                    'active': market['active']
                }
        except Exception as e:
            print(f"Error getting symbol info: {e}")
            
        return {}
    
    def _standardize_symbol(self, symbol: str) -> str:
        """Standardize symbol format"""
        # Remove spaces and convert to uppercase
        symbol = symbol.replace(' ', '').upper()
        
        # Ensure proper format (BASE/QUOTE)
        if '/' not in symbol:
            # Try to add /USDT for common cryptos
            if symbol in ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'XRP', 'DOGE']:
                symbol = f"{symbol}/USDT"
        
        return symbol
    
    def _is_rate_limited(self, exchange_id: str) -> bool:
        """Check if exchange is rate limited"""
        if exchange_id not in self.last_request_time:
            return False
        
        config = EXCHANGE_CONFIG[exchange_id]
        time_since_last = time.time() - self.last_request_time[exchange_id]
        min_interval = 60 / config['rate_limit']  # Minimum seconds between requests
        
        return time_since_last < min_interval
    
    def get_available_exchanges(self) -> List[str]:
        """Get list of available exchanges"""
        return [ex_id for ex_id, exchange in self.exchanges.items() 
                if self.error_count[ex_id] < 5]
    
    def get_exchange_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all exchanges"""
        status = {}
        
        for exchange_id, config in EXCHANGE_CONFIG.items():
            is_connected = exchange_id in self.exchanges
            error_count = self.error_count.get(exchange_id, 0)
            
            status[exchange_id] = {
                'name': config['name'],
                'connected': is_connected,
                'errors': error_count,
                'available': is_connected and error_count < 5,
                'supports_futures': config['supports_futures']
            }
        
        return status


# Utility functions
def validate_price_data(price: float, symbol: str, 
                       min_price: float = 0.00001, max_price: float = 1000000) -> bool:
    """
    Validate that price data is reasonable
    
    Args:
        price: Price to validate
        symbol: Trading symbol for context
        min_price: Minimum reasonable price
        max_price: Maximum reasonable price
        
    Returns:
        True if price seems valid
    """
    if not price or price <= 0:
        return False
    
    if price < min_price or price > max_price:
        return False
    
    # Additional symbol-specific checks
    if 'BTC' in symbol and price < 1000:  # BTC shouldn't be under $1000
        return False
    
    if 'ETH' in symbol and price < 10:  # ETH shouldn't be under $10
        return False
    
    return True


def get_tick_size(symbol: str, price: float = None) -> float:
    """
    Get appropriate tick size for symbol
    
    Args:
        symbol: Trading symbol
        price: Current price (for dynamic tick sizing)
        
    Returns:
        Tick size for price rounding
    """
    symbol = symbol.upper()
    
    if symbol in TICK_SIZES:
        return TICK_SIZES[symbol]
    
    # Dynamic tick sizing based on price
    if price:
        if price >= 1000:
            return 0.01
        elif price >= 10:
            return 0.001
        elif price >= 1:
            return 0.0001
        else:
            return 0.00001
    
    return TICK_SIZES['default']


def round_to_tick_size(price: float, tick_size: float) -> float:
    """
    Round price to appropriate tick size
    
    Args:
        price: Price to round
        tick_size: Tick size for rounding
        
    Returns:
        Rounded price
    """
    if tick_size <= 0:
        return price
    
    return round(price / tick_size) * tick_size


def format_price(price: float, symbol: str) -> str:
    """
    Format price for display with appropriate decimals
    
    Args:
        price: Price to format
        symbol: Trading symbol for context
        
    Returns:
        Formatted price string
    """
    tick_size = get_tick_size(symbol, price)
    
    # Determine decimal places from tick size
    if tick_size >= 1:
        decimals = 0
    elif tick_size >= 0.1:
        decimals = 1
    elif tick_size >= 0.01:
        decimals = 2
    elif tick_size >= 0.001:
        decimals = 3
    elif tick_size >= 0.0001:
        decimals = 4
    else:
        decimals = 5
    
    return f"{price:,.{decimals}f}"


if __name__ == '__main__':
    # Example usage with English interface
    print("🌐 PRICE DATA FETCHER - ENGLISH VERSION")
    print("=" * 45)
    
    # Initialize fetcher
    fetcher = PriceDataFetcher()
    
    # Test symbols
    test_symbols = ['BTC/USDT', 'ETH/USDT', 'BNB/USDT']
    
    print("\n📊 CURRENT PRICES:")
    for symbol in test_symbols:
        price = fetcher.get_market_price(symbol)
        if price:
            formatted_price = format_price(price, symbol)
            tick_size = get_tick_size(symbol, price)
            print(f"   {symbol}: ${formatted_price} (tick: {tick_size})")
        else:
            print(f"   {symbol}: ❌ Failed to fetch")
    
    # Test ATR calculation
    print("\n📈 ATR CALCULATION:")
    atr = fetcher.get_atr_data('BTC/USDT', period=14, timeframe='1h')
    if atr:
        print(f"   BTC/USDT ATR(14): ${atr:.2f}")
    else:
        print("   ❌ Failed to calculate ATR")
    
    # Show exchange status
    print("\n🔗 EXCHANGE STATUS:")
    status = fetcher.get_exchange_status()
    for exchange_id, info in status.items():
        status_icon = "✅" if info['available'] else "❌"
        print(f"   {status_icon} {info['name']}: {'Connected' if info['connected'] else 'Disconnected'}")