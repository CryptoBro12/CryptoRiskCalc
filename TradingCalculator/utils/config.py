"""
Configuración y constantes del Trading Calculator
"""

# Validación de precios
PRICE_VALIDATION = {
    'BTC': {'min': 10000, 'max': 500000},
    'ETH': {'min': 100, 'max': 50000},
    'ADA': {'min': 0.1, 'max': 10},
    'DOT': {'min': 1, 'max': 100},
    'LINK': {'min': 1, 'max': 200},
    'LTC': {'min': 10, 'max': 1000},
    'XRP': {'min': 0.1, 'max': 10},
    'USDT': {'min': 0.95, 'max': 1.05},
    'USDC': {'min': 0.95, 'max': 1.05},
    'USD': {'min': 0.95, 'max': 1.05}
}

# Tick sizes por rango de precio
TICK_SIZE_RULES = [
    {'min_price': 1000, 'tick_size': 0.01},
    {'min_price': 100, 'tick_size': 0.01},
    {'min_price': 1, 'tick_size': 0.001},
    {'min_price': 0, 'tick_size': 0.0001}
]

# Configuración de leverage
LEVERAGE_CONFIG = {
    'max_leverage': 100,
    'warnings': {
        5: "⚠️ Leverage >5x: Monitorea la posición de cerca",
        10: "⚠️ Leverage >10x: Riesgo alto de liquidación", 
        20: "⚠️ Leverage >20x: Riesgo extremo de liquidación"
    },
    'maintenance_margin': 0.5  # 0.5% default
}

# Configuración de risk management
RISK_MANAGEMENT = {
    'min_risk_percent': 0.1,
    'max_risk_percent': 50.0,
    'default_risk_percent': 1.0,
    'min_risk_per_unit': 0.01,  # Distancia mínima de SL en USD
    'max_position_decimals': 8
}

# Configuración de APIs
API_CONFIG = {
    'timeout': 10,
    'max_retries': 3,
    'rate_limit_delay': 1.0,  # segundos entre requests
    'fallback_delay': 2.0     # delay adicional para fallbacks
}

# Configuración de ATR
ATR_CONFIG = {
    'default_period': 14,
    'min_data_points': 20,
    'default_multiplier': 1.5,
    'timeframes': ['1h', '4h', '1d'],
    'data_limit': 500
}

# Exchanges soportados
SUPPORTED_EXCHANGES = {
    'binance': {
        'name': 'Binance',
        'priority': 1,
        'supports_futures': True
    },
    'coinbase': {
        'name': 'Coinbase Pro',
        'priority': 2,
        'supports_futures': False
    },
    'kraken': {
        'name': 'Kraken',
        'priority': 3,
        'supports_futures': True
    }
}

# Símbolos por defecto
DEFAULT_SYMBOLS = [
    'BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'DOT/USDT', 
    'LINK/USDT', 'LTC/USDT', 'XRP/USDT', 'SOL/USDT'
]

# Presets de UI
UI_PRESETS = {
    'risk_presets': [0.5, 1.0, 1.5, 2.0, 2.5],
    'rr_ratios': [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0],
    'atr_multipliers': [0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
    'leverage_presets': [1, 2, 3, 5, 10, 20, 50]
}

# Configuración de archivos
FILE_CONFIG = {
    'history_limit': 50,  # Máximo de cálculos en historial
    'csv_fields': [
        'timestamp', 'symbol', 'direction', 'entry_price', 
        'stop_loss', 'take_profit', 'position_size', 
        'dollar_risk', 'potential_profit', 'risk_reward_ratio', 
        'leverage', 'liquidation_price', 'required_margin'
    ]
}

# Mensajes de validación
VALIDATION_MESSAGES = {
    'invalid_balance': 'Balance debe ser mayor que 0',
    'invalid_risk': f'Riesgo debe estar entre {RISK_MANAGEMENT["min_risk_percent"]}% y {RISK_MANAGEMENT["max_risk_percent"]}%',
    'invalid_symbol': 'Selecciona un símbolo válido',
    'invalid_price': 'Precio debe ser mayor que 0',
    'invalid_leverage': f'Leverage debe estar entre 1 y {LEVERAGE_CONFIG["max_leverage"]}',
    'sl_distance_too_small': f'Distancia del stop loss muy pequeña (< ${RISK_MANAGEMENT["min_risk_per_unit"]})',
    'long_sl_invalid': 'Para LONG: Stop Loss debe ser menor que precio de entrada',
    'short_sl_invalid': 'Para SHORT: Stop Loss debe ser mayor que precio de entrada',
    'sl_near_liquidation': 'Stop Loss muy cerca del precio de liquidación'
}