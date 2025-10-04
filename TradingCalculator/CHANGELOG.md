# CHANGELOG - Trading Calculator

## v2.0.0 - Mejoras Mayores y Correcciones Críticas

### 🐛 **Correcciones Críticas**
- **CORREGIDO**: Error en cálculo de position size con leverage
  - **Antes**: `position_size = (dollar_risk * leverage) / risk_per_unit` ❌
  - **Ahora**: `position_size = dollar_risk / risk_per_unit` ✅
  - El leverage afecta el margen requerido, NO el tamaño de posición

### 🚀 **Nuevas Funcionalidades**
- **Cálculo de precio de liquidación** para futuros con leverage
- **Cálculo de margen requerido** para posiciones apalancadas
- **Validación avanzada de leverage** con advertencias de riesgo
- **Rate limiting** para APIs externas
- **Logging mejorado** para debugging y monitoreo
- **Configuración centralizada** eliminando "magic numbers"
- **Reintentos automáticos** en obtención de precios
- **Mejor manejo de errores** con fallbacks robustos

### 📊 **Mejoras en la Interfaz**
- Información de liquidación en resultados (cuando aplica)
- Advertencias visuales para leverage alto
- Ratio de seguridad SL/Liquidación
- Presets de leverage en dropdown
- Información de margen requerido

### 🏗️ **Mejoras de Arquitectura**
- Archivo `config.py` para configuración centralizada
- Mejor separación de responsabilidades
- Validaciones más robustas usando configuración
- Manejo mejorado de excepciones
- Rate limiting para evitar saturar APIs

### 🧪 **Mejoras en Testing**
- Tests actualizados para nuevas funcionalidades
- Tests para cálculo de liquidación
- Tests para validación de leverage
- Casos edge adicionales cubiertos

### 📋 **Detalles Técnicos**

#### Nuevas Funciones en `PositionCalculator`:
```python
calculate_liquidation_price(entry_price, leverage, direction, maintenance_margin=0.5)
calculate_required_margin(position_size, entry_price, leverage)
validate_leverage_setup(leverage, entry_price, stop_price, direction)
```

#### Mejoras en `PriceDataFetcher`:
- Rate limiting con `_rate_limit_check()`
- Reintentos automáticos con `_fetch_with_ccxt()`
- Mejor logging y manejo de errores
- Validación de timeframes y límites de datos

#### Nueva Configuración:
- `PRICE_VALIDATION`: Rangos válidos por activo
- `LEVERAGE_CONFIG`: Configuración de apalancamiento
- `API_CONFIG`: Timeouts y reintentos
- `RISK_MANAGEMENT`: Límites de riesgo
- `VALIDATION_MESSAGES`: Mensajes estandarizados

### ⚠️ **Breaking Changes**
- `calculate_position_size()` ahora calcula correctamente con leverage
- Algunos mensajes de validación han cambiado
- Se requiere el nuevo archivo `config.py`

### 🔄 **Migración**
Para actualizar de v1.x a v2.0:
1. Asegúrate de tener `utils/config.py`
2. Los cálculos con leverage ahora son correctos
3. Revisa tus tests si usas `calculate_position_size()` con leverage

### 📈 **Impacto de las Correcciones**

#### Ejemplo del error corregido:
**Antes (v1.x - INCORRECTO):**
```
Dollar Risk: $10
Risk per unit: $100  
Leverage: 10x
Position Size: $10 * 10 / $100 = 1.0 BTC ❌ (DEMASIADO GRANDE!)
```

**Ahora (v2.0 - CORRECTO):**
```
Dollar Risk: $10
Risk per unit: $100
Leverage: 10x  
Position Size: $10 / $100 = 0.1 BTC ✅
Margen requerido: 0.1 * precio / 10 = menor capital
```

### 🎯 **Próximas Mejoras**
- [ ] Integración con más exchanges
- [ ] Backtesting básico
- [ ] Alertas de precios
- [ ] Modo paper trading
- [ ] API REST para automatización

---

## v1.0.0 - Versión Inicial
- Cálculo básico de position sizing
- Integración con CCXT, yfinance, CoinGecko
- Interfaz PySimpleGUI
- Soporte para ATR y stop loss manual
- Exportación a CSV
- Tests básicos