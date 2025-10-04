import ccxt
import yfinance as yf
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, Optional, Dict, Any
import time
import logging
from .config import (PRICE_VALIDATION, TICK_SIZE_RULES, API_CONFIG, 
                    ATR_CONFIG, SUPPORTED_EXCHANGES)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PriceDataFetcher:
    """Clase para obtener precios en tiempo real y datos históricos"""
    
    def __init__(self):
        self.exchanges = {}
        self.last_request_time = {}
        
        # Inicializar exchanges con manejo de errores
        for exchange_id, config in SUPPORTED_EXCHANGES.items():
            try:
                if exchange_id == 'binance':
                    self.exchanges[exchange_id] = ccxt.binance()
                elif exchange_id == 'coinbase':
                    self.exchanges[exchange_id] = ccxt.coinbase()
                elif exchange_id == 'kraken':
                    self.exchanges[exchange_id] = ccxt.kraken()
                    
                self.last_request_time[exchange_id] = 0
                logger.info(f"Inicializado exchange: {config['name']}")
                
            except Exception as e:
                logger.warning(f"No se pudo inicializar {exchange_id}: {e}")
        
    def _rate_limit_check(self, exchange_name: str):
        """Implementa rate limiting básico"""
        current_time = time.time()
        last_request = self.last_request_time.get(exchange_name, 0)
        
        if current_time - last_request < API_CONFIG['rate_limit_delay']:
            time.sleep(API_CONFIG['rate_limit_delay'])
            
        self.last_request_time[exchange_name] = time.time()
        
    def get_market_price(self, symbol: str, exchange_name: str = 'binance') -> Optional[float]:
        """
        Obtiene el precio actual del mercado con reintentos y fallbacks
        
        Args:
            symbol: Símbolo del activo (ej: 'BTC/USDT')
            exchange_name: Nombre del exchange
            
        Returns:
            Precio actual o None si hay error
        """
        # Intentar con CCXT primero
        price = self._fetch_with_ccxt(symbol, exchange_name)
        if price is not None:
            return price
            
        # Fallback a otros exchanges CCXT
        for fallback_exchange in self.exchanges:
            if fallback_exchange != exchange_name:
                logger.info(f"Intentando fallback con {fallback_exchange}")
                price = self._fetch_with_ccxt(symbol, fallback_exchange)
                if price is not None:
                    return price
                time.sleep(API_CONFIG['fallback_delay'])
        
        # Fallback a yfinance
        try:
            logger.info("Intentando con yfinance")
            yf_symbol = self._convert_symbol_for_yfinance(symbol)
            if yf_symbol:
                ticker = yf.Ticker(yf_symbol)
                data = ticker.history(period="1d", interval="1m")
                if not data.empty:
                    return float(data['Close'].iloc[-1])
        except Exception as e:
            logger.warning(f"Error con yfinance: {e}")
            
        # Fallback a CoinGecko API
        try:
            logger.info("Intentando con CoinGecko")
            return self._fetch_from_coingecko(symbol)
        except Exception as e:
            logger.warning(f"Error con CoinGecko: {e}")
            
        logger.error(f"No se pudo obtener precio para {symbol}")
        return None
    
    def _fetch_with_ccxt(self, symbol: str, exchange_name: str) -> Optional[float]:
        """Obtiene precio usando CCXT con manejo de errores"""
        try:
            if exchange_name not in self.exchanges:
                return None
                
            self._rate_limit_check(exchange_name)
            exchange = self.exchanges[exchange_name]
            
            for attempt in range(API_CONFIG['max_retries']):
                try:
                    ticker = exchange.fetch_ticker(symbol)
                    return ticker['last']
                except Exception as e:
                    logger.warning(f"Intento {attempt + 1} fallido para {exchange_name}: {e}")
                    if attempt < API_CONFIG['max_retries'] - 1:
                        time.sleep(1)
                        
        except Exception as e:
            logger.warning(f"Error con CCXT {exchange_name}: {e}")
            
        return None
        
    def get_ohlcv_data(self, symbol: str, timeframe: str = '1h', 
                       limit: int = 500, exchange_name: str = 'binance') -> Optional[pd.DataFrame]:
        """
        Obtiene datos OHLCV históricos con mejores validaciones
        
        Args:
            symbol: Símbolo del activo
            timeframe: Marco temporal ('1h', '4h', '1d')
            limit: Número de velas
            exchange_name: Nombre del exchange
            
        Returns:
            DataFrame con datos OHLCV o None si hay error
        """
        # Validar timeframe
        if timeframe not in ATR_CONFIG['timeframes']:
            logger.warning(f"Timeframe {timeframe} no soportado")
            timeframe = '1h'
            
        # Limitar el número de datos
        limit = min(limit, ATR_CONFIG['data_limit'])
        
        # Intentar con CCXT
        df = self._fetch_ohlcv_ccxt(symbol, timeframe, limit, exchange_name)
        if df is not None:
            return df
            
        # Fallback a yfinance
        try:
            logger.info("Intentando OHLCV con yfinance")
            yf_symbol = self._convert_symbol_for_yfinance(symbol)
            if yf_symbol:
                ticker = yf.Ticker(yf_symbol)
                
                # Mapear timeframes
                period_map = {'1h': '5d', '4h': '1mo', '1d': '1y'}
                interval_map = {'1h': '1h', '4h': '4h', '1d': '1d'}
                
                period = period_map.get(timeframe, '5d')
                interval = interval_map.get(timeframe, '1h')
                
                data = ticker.history(period=period, interval=interval)
                if not data.empty:
                    data.columns = data.columns.str.lower()
                    return data.tail(limit)
                    
        except Exception as e:
            logger.warning(f"Error con yfinance para OHLCV: {e}")
            
        return None
    
    def _fetch_ohlcv_ccxt(self, symbol: str, timeframe: str, limit: int, exchange_name: str) -> Optional[pd.DataFrame]:
        """Obtiene OHLCV usando CCXT con manejo de errores"""
        try:
            if exchange_name not in self.exchanges:
                return None
                
            self._rate_limit_check(exchange_name)
            exchange = self.exchanges[exchange_name]
            
            # Calcular timestamp de inicio
            now = datetime.now()
            if timeframe == '1h':
                start_time = now - timedelta(hours=limit)
            elif timeframe == '4h':
                start_time = now - timedelta(hours=limit * 4)
            elif timeframe == '1d':
                start_time = now - timedelta(days=limit)
            else:
                start_time = now - timedelta(hours=limit)
                
            since = int(start_time.timestamp() * 1000)
            
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since, limit)
            
            if not ohlcv:
                return None
                
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
            
        except Exception as e:
            logger.warning(f"Error obteniendo OHLCV de {exchange_name}: {e}")
            return None
        
    def calculate_atr(self, df: pd.DataFrame, period: int = None) -> Optional[float]:
        """
        Calcula el Average True Range (ATR) con mejores validaciones
        
        Args:
            df: DataFrame con datos OHLCV
            period: Período para el cálculo del ATR (default desde config)
            
        Returns:
            Valor del ATR o None si hay error
        """
        if period is None:
            period = ATR_CONFIG['default_period']
            
        try:
            if df is None or len(df) < ATR_CONFIG['min_data_points']:
                logger.warning(f"Datos insuficientes para ATR. Necesario: {ATR_CONFIG['min_data_points']}, disponible: {len(df) if df is not None else 0}")
                return None
                
            # Verificar columnas requeridas
            required_cols = ['high', 'low', 'close']
            if not all(col in df.columns for col in required_cols):
                logger.error(f"Faltan columnas requeridas: {required_cols}")
                return None
                
            # Crear copia para evitar modificar el original
            df_calc = df.copy()
                
            # Calcular True Range
            df_calc['h_l'] = df_calc['high'] - df_calc['low']
            df_calc['h_pc'] = abs(df_calc['high'] - df_calc['close'].shift(1))
            df_calc['l_pc'] = abs(df_calc['low'] - df_calc['close'].shift(1))
            
            df_calc['tr'] = df_calc[['h_l', 'h_pc', 'l_pc']].max(axis=1)
            
            # Calcular ATR
            atr_series = df_calc['tr'].rolling(window=period, min_periods=period).mean()
            atr = atr_series.iloc[-1]
            
            if pd.isna(atr):
                logger.warning("ATR calculado es NaN")
                return None
                
            return float(atr)
            
        except Exception as e:
            logger.error(f"Error calculando ATR: {e}")
            return None
            
    def _convert_symbol_for_yfinance(self, symbol: str) -> Optional[str]:
        """Convierte símbolo de crypto a formato yfinance"""
        try:
            if '/' in symbol:
                base, quote = symbol.split('/')
                if quote.upper() == 'USD' or quote.upper() == 'USDT':
                    return f"{base.upper()}-USD"
                elif quote.upper() == 'BTC':
                    return f"{base.upper()}-BTC"
            return None
        except:
            return None
            
    def _fetch_from_coingecko(self, symbol: str) -> Optional[float]:
        """Obtiene precio de CoinGecko API con mejor manejo de errores"""
        try:
            if '/' not in symbol:
                return None
                
            base, quote = symbol.split('/')
            
            # Mapear símbolos comunes
            coin_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum', 
                'ADA': 'cardano',
                'DOT': 'polkadot',
                'LINK': 'chainlink',
                'LTC': 'litecoin',
                'XRP': 'ripple',
                'SOL': 'solana',
                'AVAX': 'avalanche-2',
                'MATIC': 'matic-network'
            }
            
            coin_id = coin_map.get(base.upper())
            if not coin_id:
                logger.warning(f"Símbolo {base} no encontrado en mapeo de CoinGecko")
                return None
                
            currency = 'usd' if quote.upper() in ['USD', 'USDT', 'USDC'] else quote.lower()
            
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies={currency}"
            
            response = requests.get(url, timeout=API_CONFIG['timeout'])
            response.raise_for_status()
            
            data = response.json()
            if coin_id in data and currency in data[coin_id]:
                price = float(data[coin_id][currency])
                logger.info(f"Precio obtenido de CoinGecko: {price}")
                return price
            else:
                logger.warning(f"Datos no encontrados en respuesta de CoinGecko")
                return None
                    
        except requests.RequestException as e:
            logger.error(f"Error de red con CoinGecko: {e}")
        except Exception as e:
            logger.error(f"Error con CoinGecko: {e}")
            
        return None


def validate_price_data(price: float, symbol: str) -> bool:
    """Valida que el precio obtenido sea razonable usando configuración"""
    if price is None or price <= 0:
        return False
        
    # Extraer símbolo base
    base_symbol = symbol.split('/')[0].upper() if '/' in symbol else symbol.upper()
    
    # Buscar en configuración de validación
    if base_symbol in PRICE_VALIDATION:
        validation = PRICE_VALIDATION[base_symbol]
        is_valid = validation['min'] <= price <= validation['max']
        
        if not is_valid:
            logger.warning(f"Precio {price} para {symbol} fuera del rango esperado: {validation['min']}-{validation['max']}")
            
        return is_valid
        
    # Para símbolos no configurados, aceptar cualquier precio positivo
    logger.info(f"Símbolo {base_symbol} no tiene validación específica, aceptando precio {price}")
    return True


def get_tick_size(symbol: str, price: float) -> float:
    """Determina el tick size apropiado usando configuración"""
    # Buscar en reglas de tick size
    for rule in TICK_SIZE_RULES:
        if price >= rule['min_price']:
            return rule['tick_size']
            
    # Fallback por defecto
    return TICK_SIZE_RULES[-1]['tick_size']


def round_to_tick_size(price: float, tick_size: float) -> float:
    """Redondea el precio al tick size más cercano"""
    return round(price / tick_size) * tick_size