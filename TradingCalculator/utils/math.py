import math
from typing import Tuple, Optional
from enum import Enum


class Direction(Enum):
    LONG = "Long"
    SHORT = "Short"


class PositionCalculator:
    """Clase para cálculos de posición, stop loss y take profit"""
    
    @staticmethod
    def calculate_dollar_risk(account_balance: float, risk_percent: float) -> float:
        """
        Calcula el riesgo en dólares
        
        Args:
            account_balance: Balance de la cuenta en USD
            risk_percent: Porcentaje de riesgo (ej: 1.0 para 1%)
            
        Returns:
            Riesgo en dólares
        """
        return account_balance * (risk_percent / 100)
    
    @staticmethod
    def calculate_stop_loss_manual(entry_price: float, stop_distance: float, 
                                 direction: Direction, is_percentage: bool = False) -> float:
        """
        Calcula stop loss manualmente
        
        Args:
            entry_price: Precio de entrada
            stop_distance: Distancia del stop (en $ o %)
            direction: Dirección del trade (LONG/SHORT)
            is_percentage: Si la distancia es en porcentaje
            
        Returns:
            Precio del stop loss
        """
        if is_percentage:
            if direction == Direction.LONG:
                return entry_price * (1 - stop_distance / 100)
            else:  # SHORT
                return entry_price * (1 + stop_distance / 100)
        else:
            if direction == Direction.LONG:
                return entry_price - stop_distance
            else:  # SHORT
                return entry_price + stop_distance
    
    @staticmethod
    def calculate_stop_loss_atr(entry_price: float, atr_value: float, 
                              atr_multiplier: float, direction: Direction) -> float:
        """
        Calcula stop loss usando ATR
        
        Args:
            entry_price: Precio de entrada
            atr_value: Valor del ATR
            atr_multiplier: Multiplicador del ATR
            direction: Dirección del trade
            
        Returns:
            Precio del stop loss
        """
        stop_distance = atr_value * atr_multiplier
        
        if direction == Direction.LONG:
            return entry_price - stop_distance
        else:  # SHORT
            return entry_price + stop_distance
    
    @staticmethod
    def calculate_position_size(dollar_risk: float, risk_per_unit: float, 
                              leverage: float = 1.0) -> float:
        """
        Calcula el tamaño de la posición
        
        Args:
            dollar_risk: Riesgo en dólares
            risk_per_unit: Riesgo por unidad
            leverage: Apalancamiento (default: 1.0 para spot)
            
        Returns:
            Tamaño de la posición en unidades
        """
        if risk_per_unit <= 0:
            raise ValueError("Risk per unit debe ser mayor que 0")
            
        if leverage <= 0:
            raise ValueError("Leverage debe ser mayor que 0")
        
        if leverage > 100:
            raise ValueError("Leverage no puede ser mayor que 100x")
            
        # El tamaño de posición base es siempre el mismo
        # El leverage solo afecta el margen requerido, no el tamaño
        return dollar_risk / risk_per_unit
    
    @staticmethod
    def calculate_take_profit(entry_price: float, risk_per_unit: float, 
                            reward_ratio: float, direction: Direction) -> float:
        """
        Calcula el precio de take profit
        
        Args:
            entry_price: Precio de entrada
            risk_per_unit: Riesgo por unidad
            reward_ratio: Ratio de recompensa (ej: 2.0 para 1:2)
            direction: Dirección del trade
            
        Returns:
            Precio del take profit
        """
        tp_distance = risk_per_unit * reward_ratio
        
        if direction == Direction.LONG:
            return entry_price + tp_distance
        else:  # SHORT
            return entry_price - tp_distance
    
    @staticmethod
    def calculate_risk_per_unit(entry_price: float, stop_price: float) -> float:
        """
        Calcula el riesgo por unidad
        
        Args:
            entry_price: Precio de entrada
            stop_price: Precio del stop loss
            
        Returns:
            Riesgo por unidad (siempre positivo)
        """
        return abs(entry_price - stop_price)
    
    @staticmethod
    def validate_trade_setup(entry_price: float, stop_price: float, 
                           direction: Direction) -> Tuple[bool, str]:
        """
        Valida que el setup del trade sea correcto
        
        Args:
            entry_price: Precio de entrada
            stop_price: Precio del stop loss
            direction: Dirección del trade
            
        Returns:
            Tuple (es_válido, mensaje_error)
        """
        if entry_price <= 0:
            return False, "El precio de entrada debe ser mayor que 0"
            
        if stop_price <= 0:
            return False, "El precio de stop loss debe ser mayor que 0"
            
        if direction == Direction.LONG and stop_price >= entry_price:
            return False, "Para LONG: Stop Loss debe ser menor que precio de entrada"
            
        if direction == Direction.SHORT and stop_price <= entry_price:
            return False, "Para SHORT: Stop Loss debe ser mayor que precio de entrada"
            
        return True, "Setup válido"
    
    @staticmethod
    def validate_leverage_setup(leverage: float, entry_price: float, stop_price: float, 
                              direction: Direction) -> Tuple[bool, str]:
        """
        Valida el setup de leverage y calcula riesgos adicionales
        
        Args:
            leverage: Apalancamiento
            entry_price: Precio de entrada
            stop_price: Precio de stop loss
            direction: Dirección del trade
            
        Returns:
            Tuple (es_válido, mensaje_advertencia)
        """
        if leverage <= 1.0:
            return True, ""
            
        # Calcular precio de liquidación
        liq_price = PositionCalculator.calculate_liquidation_price(entry_price, leverage, direction)
        
        if liq_price is None:
            return True, ""
            
        # Verificar si el stop loss está muy cerca de liquidación
        distance_to_liq = abs(entry_price - liq_price)
        distance_to_sl = abs(entry_price - stop_price)
        
        if distance_to_sl > distance_to_liq * 0.8:  # SL está muy cerca de liquidación
            return False, f"⚠️ Stop Loss muy cerca de liquidación (${liq_price:,.2f}). Reduce leverage o ajusta SL."
            
        # Advertencias por nivel de leverage
        warnings = []
        if leverage > 20:
            warnings.append("⚠️ Leverage >20x: Riesgo extremo de liquidación")
        elif leverage > 10:
            warnings.append("⚠️ Leverage >10x: Riesgo alto de liquidación")
        elif leverage > 5:
            warnings.append("⚠️ Leverage >5x: Monitorea la posición de cerca")
            
        if liq_price:
            warnings.append(f"💀 Liquidación en: ${liq_price:,.2f}")
            
        return True, " | ".join(warnings)
    
    @staticmethod
    def calculate_potential_profit(position_size: float, entry_price: float, 
                                 tp_price: float, direction: Direction) -> float:
        """
        Calcula la ganancia potencial
        
        Args:
            position_size: Tamaño de la posición
            entry_price: Precio de entrada
            tp_price: Precio de take profit
            direction: Dirección del trade
            
        Returns:
            Ganancia potencial en USD
        """
        if direction == Direction.LONG:
            return position_size * (tp_price - entry_price)
        else:  # SHORT
            return position_size * (entry_price - tp_price)
    
    @staticmethod
    def calculate_max_loss(position_size: float, entry_price: float, 
                         stop_price: float, direction: Direction) -> float:
        """
        Calcula la pérdida máxima
        
        Args:
            position_size: Tamaño de la posición
            entry_price: Precio de entrada
            stop_price: Precio de stop loss
            direction: Dirección del trade
            
        Returns:
            Pérdida máxima en USD
        """
        if direction == Direction.LONG:
            return position_size * (entry_price - stop_price)
        else:  # SHORT
            return position_size * (stop_price - entry_price)
    
    @staticmethod
    def calculate_liquidation_price(entry_price: float, leverage: float, 
                                  direction: Direction, maintenance_margin: float = 0.5) -> float:
        """
        Calcula el precio de liquidación para futuros
        
        Args:
            entry_price: Precio de entrada
            leverage: Apalancamiento
            direction: Dirección del trade
            maintenance_margin: Margen de mantenimiento en % (default: 0.5%)
            
        Returns:
            Precio de liquidación
        """
        if leverage <= 1.0:
            return None  # No aplica para spot trading
            
        # Fórmula simplificada de liquidación
        margin_ratio = (100 - maintenance_margin) / 100 / leverage
        
        if direction == Direction.LONG:
            return entry_price * (1 - margin_ratio)
        else:  # SHORT
            return entry_price * (1 + margin_ratio)
    
    @staticmethod
    def calculate_required_margin(position_size: float, entry_price: float, leverage: float) -> float:
        """
        Calcula el margen requerido para futuros
        
        Args:
            position_size: Tamaño de la posición
            entry_price: Precio de entrada
            leverage: Apalancamiento
            
        Returns:
            Margen requerido en USD
        """
        position_value = position_size * entry_price
        return position_value / leverage
    
    @staticmethod
    def round_position_size(position_size: float, decimals: int = 6) -> float:
        """
        Redondea el tamaño de la posición
        
        Args:
            position_size: Tamaño de la posición
            decimals: Número de decimales
            
        Returns:
            Tamaño redondeado
        """
        return round(position_size, decimals)
    
    @staticmethod
    def format_trade_summary(entry_price: float, stop_price: float, tp_price: float,
                           position_size: float, dollar_risk: float, 
                           potential_profit: float, symbol: str, direction: Direction,
                           leverage: float = 1.0) -> dict:
        """
        Formatea un resumen completo del trade
        
        Returns:
            Diccionario con todos los datos del trade
        """
        # Cálculos adicionales
        liquidation_price = PositionCalculator.calculate_liquidation_price(entry_price, leverage, direction)
        required_margin = PositionCalculator.calculate_required_margin(position_size, entry_price, leverage)
        
        return {
            'symbol': symbol,
            'direction': direction.value,
            'entry_price': entry_price,
            'stop_loss': stop_price,
            'take_profit': tp_price,
            'liquidation_price': liquidation_price,
            'position_size': position_size,
            'position_value': position_size * entry_price,
            'required_margin': required_margin,
            'dollar_risk': dollar_risk,
            'potential_profit': potential_profit,
            'risk_reward_ratio': potential_profit / dollar_risk if dollar_risk > 0 else 0,
            'leverage': leverage,
            'stop_distance': abs(entry_price - stop_price),
            'stop_distance_percent': abs(entry_price - stop_price) / entry_price * 100,
            'timestamp': None  # Se puede agregar en la UI
        }