# Trading Calculator v2.0

**Aplicación profesional de escritorio para calcular stop loss, take profit y tamaño de posición para trading con soporte completo para futuros y leverage.**

## 🚨 IMPORTANTE - v2.0 Corrige Error Crítico

**Se corrigió un error crítico en el cálculo de position size con leverage.** 
- ❌ **v1.x**: Multiplicaba incorrectamente el tamaño por leverage
- ✅ **v2.0**: Calcula correctamente - leverage solo afecta el margen requerido

## Características

- ✅ **Interfaz elegante** con tema oscuro
- ✅ **Cálculo automático con ATR** o manual  
- ✅ **Obtención de precios en tiempo real** (CCXT + fallbacks robustos)
- ✅ **Soporte completo para futuros** con leverage y liquidación
- ✅ **Cálculo de precio de liquidación** y margen requerido
- ✅ **Validaciones avanzadas** con advertencias de riesgo
- ✅ **Rate limiting y reintentos** para APIs
- ✅ **Exportación a CSV** y copia al portapapeles
- ✅ **Logging completo** para debugging
- ✅ **Configuración centralizada** sin magic numbers

## Instalación

1. **Clonar/descargar** este proyecto
2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación:**
   ```bash
   python main.py
   ```

## Crear ejecutable (.exe)

### Opción 1: PyInstaller básico
```bash
pyinstaller --onefile --windowed --name="TradingCalculator" main.py
```

### Opción 2: PyInstaller con configuración avanzada
```bash
pyinstaller --onefile --windowed --name="TradingCalculator" --icon=assets/icon.ico --add-data "assets;assets" main.py
```

### Opción 3: Usar archivo .spec (incluido)
```bash
pyinstaller TradingCalculator.spec
```

El ejecutable se generará en la carpeta `dist/`.

## Uso

### Campos principales:
- **Balance**: Capital de tu cuenta en USD
- **Riesgo**: Porcentaje que estás dispuesto a perder (1%, 1.5%, 0.5% o custom)
- **Activo**: Selecciona BTC/USDT, ETH/USDT o ingresa un símbolo custom
- **Dirección**: Long (compra) o Short (venta)
- **Entrada**: Usar precio de mercado actual o introducir precio manual
- **Modo SL**: 
  - **Auto (ATR)**: Calcula stop loss usando Average True Range
  - **Manual**: Define distancia en $ o %
- **R:R**: Ratio Risk:Reward (1:1, 1:2, 1:3 o custom)
- **Leverage**: Solo para futuros (default: 1 para spot)

### Ejemplo de cálculo (CORREGIDO v2.0):
- Balance: $1000
- Riesgo: 1% ($10)
- BTC/USDT a $117,500
- ATR: 800, Multiplicador: 0.5
- **Leverage: 10x**
- Stop Loss: $117,100 (distancia: $400)
- **Position Size: 0.025 BTC** ($10 ÷ $400) ✅ **CORRECTO**
- **Margen requerido: $293.75** (0.025 × $117,500 ÷ 10)
- **Liquidación: ~$105,250** (aprox. -10% con 10x leverage)
- Take Profit (1:2): $118,300

> **Nota v1.x** habría calculado incorrectamente 0.25 BTC (10x más grande) ❌

## Fórmulas utilizadas

### Riesgo en dólares:
```
dollar_risk = account_balance × (risk_percent / 100)
```

### Stop Loss (ATR):
```
stop_distance = ATR × multiplier
stop_price = entry_price ± stop_distance
```

### Tamaño de posición (CORREGIDO v2.0):
```
risk_per_unit = |entry_price - stop_price|
position_size = dollar_risk / risk_per_unit

// El leverage NO afecta el tamaño, solo el margen:
required_margin = (position_size × entry_price) / leverage
liquidation_price = entry_price × (1 ± margin_ratio)
```

### Take Profit:
```
tp_distance = risk_per_unit × reward_ratio
tp_price = entry_price ± tp_distance
```

## Estructura del proyecto

```
TradingCalculator/
├── main.py                 # Aplicación principal con UI
├── requirements.txt        # Dependencias
├── TradingCalculator.spec  # Configuración PyInstaller
├── README.md              # Este archivo
├── CHANGELOG.md           # Historial de cambios v2.0
├── utils/
│   ├── __init__.py
│   ├── config.py          # 🆕 Configuración centralizada
│   ├── pricing.py         # Obtención de precios (mejorado)
│   └── math.py           # Cálculos corregidos v2.0
├── assets/
│   └── icon.ico          # Icono de la aplicación (opcional)
└── tests/
    ├── __init__.py
    ├── test_pricing.py    # Tests actualizados
    └── test_math.py      # Tests para nuevas funciones
```

## Tests

Ejecutar tests unitarios:
```bash
pytest tests/
```

## Fuentes de datos

1. **CCXT**: Binance, Coinbase Pro, Kraken
2. **yfinance**: Fallback para datos históricos
3. **CoinGecko API**: Fallback para precios actuales

## ⚠️ Limitaciones y disclaimers

- ⚠️ **Esta herramienta es solo educativa**
- ⚠️ **No soy asesor financiero**  
- ⚠️ **Usa órdenes bajo tu propia responsabilidad**
- ⚠️ **Siempre verifica los cálculos antes de operar**
- ⚠️ **Con leverage alto, el riesgo de liquidación aumenta exponencialmente**
- ⚠️ **v2.0 corrige errores críticos de v1.x - actualiza si usas leverage**

## 🆕 Novedades v2.0

### Nuevas funcionalidades:
- **Cálculo de precio de liquidación** para futuros
- **Validación avanzada de leverage** con advertencias
- **Rate limiting** para evitar saturar APIs
- **Configuración centralizada** sin magic numbers
- **Logging mejorado** para debugging

### Advertencias de riesgo automáticas:
- 🟡 Leverage >5x: "Monitorea la posición de cerca"
- 🟠 Leverage >10x: "Riesgo alto de liquidación"  
- 🔴 Leverage >20x: "Riesgo extremo de liquidación"
- 💀 SL muy cerca de liquidación: "Ajusta leverage o SL"

## Solución de problemas

### Error "No se puede obtener precio"
- Verifica tu conexión a internet
- Prueba con un símbolo diferente
- El símbolo debe estar en formato "BASE/QUOTE" (ej: BTC/USDT)

### Error "División por cero"
- Asegúrate de que el stop loss no sea igual al precio de entrada
- Para LONG: stop loss debe ser menor que entrada
- Para SHORT: stop loss debe ser mayor que entrada

### Ejecutable no funciona
- Instala Microsoft Visual C++ Redistributable
- Ejecuta desde terminal para ver errores: `TradingCalculator.exe`

## Desarrollo

Para contribuir o modificar:

1. Fork del proyecto
2. Crear branch: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -am 'Agregar nueva funcionalidad'`
4. Push al branch: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

## Licencia

MIT License - ver archivo LICENSE para detalles.