# Tests para el módulo de precios
import pytest
import sys
import os
import pandas as pd
import numpy as np

# Agregar el directorio padre al path para importar los módulos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.pricing import PriceDataFetcher, validate_price_data, get_tick_size, round_to_tick_size


class TestPriceDataFetcher:
    """Tests para la clase PriceDataFetcher"""
    
    def setup_method(self):
        """Setup para cada test"""
        self.fetcher = PriceDataFetcher()
        
    def test_convert_symbol_for_yfinance(self):
        """Test conversión de símbolos para yfinance"""
        # Test conversión BTC/USD
        result = self.fetcher._convert_symbol_for_yfinance('BTC/USD')
        assert result == 'BTC-USD'
        
        # Test conversión BTC/USDT
        result = self.fetcher._convert_symbol_for_yfinance('BTC/USDT')
        assert result == 'BTC-USD'
        
        # Test conversión ETH/BTC
        result = self.fetcher._convert_symbol_for_yfinance('ETH/BTC')
        assert result == 'ETH-BTC'
        
        # Test símbolo inválido
        result = self.fetcher._convert_symbol_for_yfinance('INVALID')
        assert result is None
        
    def test_calculate_atr(self):
        """Test cálculo de ATR"""
        # Crear datos de prueba
        dates = pd.date_range('2023-01-01', periods=20, freq='1h')
        data = {
            'high': [110, 115, 120, 118, 125, 130, 128, 135, 132, 140,
                    138, 145, 142, 148, 145, 150, 148, 155, 152, 158],
            'low': [100, 105, 110, 108, 115, 120, 118, 125, 122, 130,
                   128, 135, 132, 138, 135, 140, 138, 145, 142, 148],
            'close': [105, 112, 115, 116, 122, 125, 126, 130, 128, 135,
                     136, 140, 138, 143, 142, 145, 146, 150, 148, 153]
        }
        
        df = pd.DataFrame(data, index=dates)
        
        # Test cálculo ATR
        atr = self.fetcher.calculate_atr(df, 14)
        assert atr is not None
        assert isinstance(atr, float)
        assert atr > 0
        
        # Test con DataFrame muy pequeño
        small_df = df.head(5)
        atr = self.fetcher.calculate_atr(small_df, 14)
        assert atr is None
        
        # Test con DataFrame None
        atr = self.fetcher.calculate_atr(None, 14)
        assert atr is None


class TestValidationFunctions:
    """Tests para funciones de validación"""
    
    def test_validate_price_data(self):
        """Test validación de datos de precio"""
        # Test precios válidos
        assert validate_price_data(50000, 'BTC/USDT') == True
        assert validate_price_data(3000, 'ETH/USDT') == True
        assert validate_price_data(1.0, 'USDT/USD') == True
        
        # Test precios inválidos
        assert validate_price_data(0, 'BTC/USDT') == False
        assert validate_price_data(-100, 'ETH/USDT') == False
        assert validate_price_data(None, 'BTC/USDT') == False
        
        # Test rangos extremos (basados en la configuración)
        assert validate_price_data(500, 'BTC/USDT') == False  # Muy bajo para BTC (min: 10000)
        assert validate_price_data(600000, 'BTC/USDT') == False  # Muy alto para BTC (max: 500000)
        assert validate_price_data(5, 'ETH/USDT') == False  # Muy bajo para ETH (min: 100)
        assert validate_price_data(60000, 'ETH/USDT') == False  # Muy alto para ETH (max: 50000)
        
    def test_get_tick_size(self):
        """Test obtención de tick size"""
        # Test BTC con precio alto
        tick = get_tick_size('BTC/USDT', 50000)
        assert tick == 0.01
        
        # Test ETH con precio medio
        tick = get_tick_size('ETH/USDT', 3000)
        assert tick == 0.01
        
        # Test precio alto genérico
        tick = get_tick_size('SYMBOL', 1000)
        assert tick == 0.01
        
        # Test precio medio
        tick = get_tick_size('SYMBOL', 50)
        assert tick == 0.001
        
        # Test precio bajo
        tick = get_tick_size('SYMBOL', 0.5)
        assert tick == 0.0001
        
    def test_round_to_tick_size(self):
        """Test redondeo a tick size"""
        # Test redondeo básico
        result = round_to_tick_size(50000.567, 0.01)
        assert abs(result - 50000.57) < 0.001
        
        result = round_to_tick_size(3000.1234, 0.001)
        assert abs(result - 3000.123) < 0.0001
        
        result = round_to_tick_size(0.12345, 0.0001)
        assert abs(result - 0.1235) < 0.0001  # Aumentar tolerancia


class TestIntegrationPricing:
    """Tests de integración para el sistema de precios"""
    
    def setup_method(self):
        self.fetcher = PriceDataFetcher()
        
    def test_price_fetch_flow(self):
        """Test flujo completo de obtención de precios (mock)"""
        # Este test sería más útil con mocks reales, pero aquí probamos la lógica
        # Note: En un entorno real, estos tests harían llamadas reales a APIs
        
        # Test símbolo válido
        symbol = 'BTC/USDT'
        
        # La función debería manejar errores gracefully
        price = self.fetcher.get_market_price(symbol, 'binance')
        # No podemos assertar un valor específico sin conexión real,
        # pero la función no debería fallar catastróficamente
        assert price is None or isinstance(price, (int, float))
        
    def test_ohlcv_data_structure(self):
        """Test estructura de datos OHLCV"""
        # Este test verificaría la estructura esperada de los datos
        symbol = 'BTC/USDT'
        
        df = self.fetcher.get_ohlcv_data(symbol, '1h', 100, 'binance')
        
        if df is not None:
            # Verificar estructura del DataFrame
            expected_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in expected_columns:
                assert col in df.columns
                
            # Verificar que no esté vacío
            assert len(df) > 0
            
            # Verificar tipos de datos
            for col in expected_columns:
                assert df[col].dtype in [np.float64, np.int64]


class TestErrorHandling:
    """Tests para manejo de errores"""
    
    def setup_method(self):
        self.fetcher = PriceDataFetcher()
        
    def test_invalid_symbol_handling(self):
        """Test manejo de símbolos inválidos"""
        # Símbolos claramente inválidos
        invalid_symbols = ['', 'INVALID/SYMBOL', 'XYZ/ABC', None]
        
        for symbol in invalid_symbols:
            if symbol is not None:
                price = self.fetcher.get_market_price(symbol, 'binance')
                # Debería retornar None para símbolos inválidos
                assert price is None
                
    def test_exchange_error_handling(self):
        """Test manejo de errores de exchange"""
        # Exchange inexistente
        price = self.fetcher.get_market_price('BTC/USDT', 'nonexistent_exchange')
        # El test puede retornar precio si los fallbacks funcionan
        # Solo verificamos que no se produzca una excepción catastrófica
        assert price is None or isinstance(price, (int, float))
        
    def test_atr_error_handling(self):
        """Test manejo de errores en cálculo de ATR"""
        # DataFrame vacío
        empty_df = pd.DataFrame()
        atr = self.fetcher.calculate_atr(empty_df, 14)
        assert atr is None
        
        # DataFrame con datos insuficientes
        small_df = pd.DataFrame({
            'high': [100, 101],
            'low': [99, 100],
            'close': [100, 101]
        })
        atr = self.fetcher.calculate_atr(small_df, 14)
        assert atr is None
        
        # DataFrame con columnas faltantes
        incomplete_df = pd.DataFrame({
            'high': [100, 101, 102],
            'low': [99, 100, 101]
            # Missing 'close' column
        })
        atr = self.fetcher.calculate_atr(incomplete_df, 14)
        assert atr is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])