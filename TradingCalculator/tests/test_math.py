# Tests para el módulo de cálculos matemáticos
import pytest
import sys
import os

# Agregar el directorio padre al path para importar los módulos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.math import PositionCalculator, Direction


class TestPositionCalculator:
    """Tests para la clase PositionCalculator"""
    
    def setup_method(self):
        """Setup para cada test"""
        self.calculator = PositionCalculator()
        
    def test_calculate_dollar_risk(self):
        """Test para cálculo de riesgo en dólares"""
        # Test básico
        result = self.calculator.calculate_dollar_risk(1000, 1.0)
        assert result == 10.0
        
        # Test con diferentes valores
        assert self.calculator.calculate_dollar_risk(5000, 2.5) == 125.0
        assert self.calculator.calculate_dollar_risk(100, 0.5) == 0.5
        
    def test_calculate_stop_loss_manual(self):
        """Test para cálculo de stop loss manual"""
        # Test LONG con distancia en dólares
        sl = self.calculator.calculate_stop_loss_manual(100, 5, Direction.LONG, False)
        assert sl == 95.0
        
        # Test SHORT con distancia en dólares
        sl = self.calculator.calculate_stop_loss_manual(100, 5, Direction.SHORT, False)
        assert sl == 105.0
        
        # Test LONG con porcentaje
        sl = self.calculator.calculate_stop_loss_manual(100, 10, Direction.LONG, True)
        assert sl == 90.0
        
        # Test SHORT con porcentaje
        sl = self.calculator.calculate_stop_loss_manual(100, 10, Direction.SHORT, True)
        assert abs(sl - 110.0) < 0.001  # Usar tolerancia para precisión flotante
        
    def test_calculate_stop_loss_atr(self):
        """Test para cálculo de stop loss con ATR"""
        # Test LONG
        sl = self.calculator.calculate_stop_loss_atr(100, 2, 1.5, Direction.LONG)
        assert sl == 97.0  # 100 - (2 * 1.5)
        
        # Test SHORT
        sl = self.calculator.calculate_stop_loss_atr(100, 2, 1.5, Direction.SHORT)
        assert sl == 103.0  # 100 + (2 * 1.5)
        
    def test_calculate_position_size(self):
        """Test para cálculo de tamaño de posición"""
        # Test spot trading (leverage = 1)
        size = self.calculator.calculate_position_size(10, 1, 1.0)
        assert size == 10.0
        
        # Test con leverage - el tamaño debe ser igual
        # (leverage afecta el margen, no el tamaño)
        size = self.calculator.calculate_position_size(10, 1, 10.0)
        assert size == 10.0  # Corregido: era 100.0
        
        # Test error con riesgo por unidad = 0
        with pytest.raises(ValueError):
            self.calculator.calculate_position_size(10, 0, 1.0)
            
        # Test error con leverage muy alto
        with pytest.raises(ValueError):
            self.calculator.calculate_position_size(10, 1, 150.0)
            
    def test_calculate_take_profit(self):
        """Test para cálculo de take profit"""
        # Test LONG
        tp = self.calculator.calculate_take_profit(100, 5, 2.0, Direction.LONG)
        assert tp == 110.0  # 100 + (5 * 2)
        
        # Test SHORT
        tp = self.calculator.calculate_take_profit(100, 5, 2.0, Direction.SHORT)
        assert tp == 90.0   # 100 - (5 * 2)
        
    def test_calculate_risk_per_unit(self):
        """Test para cálculo de riesgo por unidad"""
        risk = self.calculator.calculate_risk_per_unit(100, 95)
        assert risk == 5.0
        
        # Debe ser siempre positivo
        risk = self.calculator.calculate_risk_per_unit(95, 100)
        assert risk == 5.0
        
    def test_validate_trade_setup(self):
        """Test para validación de setup de trade"""
        # Setup LONG válido
        valid, msg = self.calculator.validate_trade_setup(100, 95, Direction.LONG)
        assert valid == True
        
        # Setup SHORT válido
        valid, msg = self.calculator.validate_trade_setup(100, 105, Direction.SHORT)
        assert valid == True
        
        # Setup LONG inválido (SL >= entry)
        valid, msg = self.calculator.validate_trade_setup(100, 100, Direction.LONG)
        assert valid == False
        
        # Setup SHORT inválido (SL <= entry)
        valid, msg = self.calculator.validate_trade_setup(100, 100, Direction.SHORT)
        assert valid == False
        
        # Precio de entrada inválido
        valid, msg = self.calculator.validate_trade_setup(0, 95, Direction.LONG)
        assert valid == False
        
    def test_calculate_potential_profit(self):
        """Test para cálculo de ganancia potencial"""
        # Test LONG
        profit = self.calculator.calculate_potential_profit(10, 100, 110, Direction.LONG)
        assert profit == 100.0  # 10 * (110 - 100)
        
        # Test SHORT
        profit = self.calculator.calculate_potential_profit(10, 100, 90, Direction.SHORT)
        assert profit == 100.0  # 10 * (100 - 90)
        
    def test_calculate_max_loss(self):
        """Test para cálculo de pérdida máxima"""
        # Test LONG
        loss = self.calculator.calculate_max_loss(10, 100, 95, Direction.LONG)
        assert loss == 50.0  # 10 * (100 - 95)
        
        # Test SHORT
        loss = self.calculator.calculate_max_loss(10, 100, 105, Direction.SHORT)
        assert loss == 50.0  # 10 * (105 - 100)
        
    def test_round_position_size(self):
        """Test para redondeo de tamaño de posición"""
        size = self.calculator.round_position_size(0.123456789, 6)
        assert size == 0.123457
        
        size = self.calculator.round_position_size(0.123456789, 3)
        assert size == 0.123
        
    def test_format_trade_summary(self):
        """Test para formateo de resumen de trade"""
        summary = self.calculator.format_trade_summary(
            entry_price=100,
            stop_price=95,
            tp_price=110,
            position_size=0.1,
            dollar_risk=5,
            potential_profit=10,
            symbol='BTC/USDT',
            direction=Direction.LONG,
            leverage=1.0
        )
        
        assert summary['symbol'] == 'BTC/USDT'
        assert summary['direction'] == 'Long'
        assert summary['entry_price'] == 100
        assert summary['stop_loss'] == 95
        assert summary['take_profit'] == 110
        assert summary['position_size'] == 0.1
        assert summary['dollar_risk'] == 5
        assert summary['potential_profit'] == 10
        assert summary['risk_reward_ratio'] == 2.0  # 10/5
        assert summary['leverage'] == 1.0
        assert summary['liquidation_price'] is None  # Para spot
        assert 'required_margin' in summary
        assert 'stop_distance' in summary
        assert 'stop_distance_percent' in summary
    
    def test_calculate_liquidation_price(self):
        """Test para cálculo de precio de liquidación"""
        # Test spot - no debe tener liquidación
        liq_price = self.calculator.calculate_liquidation_price(100, 1.0, Direction.LONG)
        assert liq_price is None
        
        # Test LONG con leverage
        liq_price = self.calculator.calculate_liquidation_price(100, 10.0, Direction.LONG)
        assert liq_price is not None
        assert liq_price < 100  # Para LONG, liquidación debe estar por debajo
        
        # Test SHORT con leverage
        liq_price = self.calculator.calculate_liquidation_price(100, 10.0, Direction.SHORT)
        assert liq_price is not None
        assert liq_price > 100  # Para SHORT, liquidación debe estar por arriba
        
    def test_calculate_required_margin(self):
        """Test para cálculo de margen requerido"""
        # Test spot
        margin = self.calculator.calculate_required_margin(0.1, 100, 1.0)
        assert margin == 10.0  # 0.1 * 100 / 1
        
        # Test con leverage
        margin = self.calculator.calculate_required_margin(0.1, 100, 10.0)
        assert margin == 1.0   # 0.1 * 100 / 10
        
    def test_validate_leverage_setup(self):
        """Test para validación de setup de leverage"""
        # Test spot - debe ser válido
        valid, warning = self.calculator.validate_leverage_setup(1.0, 100, 95, Direction.LONG)
        assert valid == True
        assert warning == ""
        
        # Test leverage moderado
        valid, warning = self.calculator.validate_leverage_setup(5.0, 100, 95, Direction.LONG)
        assert valid == True
        assert "5x" in warning or "Liquidación" in warning  # Acepta cualquiera de los mensajes
        
        # Test leverage alto con SL muy cerca de liquidación (debería fallar)
        valid, warning = self.calculator.validate_leverage_setup(25.0, 100, 95, Direction.LONG)
        assert valid == False  # Debería fallar porque SL está muy cerca de liquidación
        assert "liquidación" in warning.lower()
        
        # Test leverage moderado con SL seguro
        valid, warning = self.calculator.validate_leverage_setup(5.0, 100, 90, Direction.LONG)
        assert valid == True  # SL más lejos, debería ser válido
        
        # Test leverage muy alto que definitivamente falla
        valid, warning = self.calculator.validate_leverage_setup(100.0, 100, 98, Direction.LONG)
        assert valid == False  # Definitivamente debería fallar


class TestIntegrationExamples:
    """Tests de integración con ejemplos completos"""
    
    def setup_method(self):
        self.calculator = PositionCalculator()
        
    def test_complete_trade_example_1(self):
        """Test ejemplo completo: BTC Long con ATR"""
        # Datos del ejemplo
        account_balance = 1000
        risk_percent = 1.0
        entry_price = 117500
        atr_value = 800
        atr_multiplier = 0.5
        direction = Direction.LONG
        reward_ratio = 2.0
        leverage = 1.0  # Agregado para consistencia
        
        # Cálculos
        dollar_risk = self.calculator.calculate_dollar_risk(account_balance, risk_percent)
        assert dollar_risk == 10.0
        
        stop_price = self.calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_multiplier, direction)
        assert stop_price == 117100  # 117500 - (800 * 0.5)
        
        risk_per_unit = self.calculator.calculate_risk_per_unit(entry_price, stop_price)
        assert risk_per_unit == 400.0
        
        position_size = self.calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
        assert position_size == 0.025  # 10 / 400
        
        tp_price = self.calculator.calculate_take_profit(entry_price, risk_per_unit, reward_ratio, direction)
        assert tp_price == 118300  # 117500 + (400 * 2)
        
        potential_profit = self.calculator.calculate_potential_profit(position_size, entry_price, tp_price, direction)
        assert potential_profit == 20.0  # 0.025 * (118300 - 117500)
        
    def test_complete_trade_example_2(self):
        """Test ejemplo completo: ETH Short con stop manual"""
        # Datos del ejemplo
        account_balance = 5000
        risk_percent = 1.5
        entry_price = 4000
        stop_distance_percent = 2.0
        direction = Direction.SHORT
        reward_ratio = 1.5
        leverage = 1.0
        
        # Cálculos
        dollar_risk = self.calculator.calculate_dollar_risk(account_balance, risk_percent)
        assert dollar_risk == 75.0
        
        stop_price = self.calculator.calculate_stop_loss_manual(entry_price, stop_distance_percent, direction, True)
        assert stop_price == 4080  # 4000 * (1 + 0.02)
        
        # Validar setup
        valid, _ = self.calculator.validate_trade_setup(entry_price, stop_price, direction)
        assert valid == True
        
        risk_per_unit = self.calculator.calculate_risk_per_unit(entry_price, stop_price)
        assert risk_per_unit == 80.0
        
        position_size = self.calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
        assert position_size == 0.9375  # 75 / 80
        
        tp_price = self.calculator.calculate_take_profit(entry_price, risk_per_unit, reward_ratio, direction)
        assert tp_price == 3880  # 4000 - (80 * 1.5)
        
        max_loss = self.calculator.calculate_max_loss(position_size, entry_price, stop_price, direction)
        assert abs(max_loss - 75.0) < 0.01  # Debe ser igual al dollar_risk


if __name__ == '__main__':
    pytest.main([__file__, '-v'])