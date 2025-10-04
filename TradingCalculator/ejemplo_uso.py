"""
Ejemplo de uso del Trading Calculator
Demuestra los cálculos con datos reales
"""

import sys
import os

# Agregar el directorio actual al path para importar los módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.pricing import PriceDataFetcher, validate_price_data, get_tick_size, round_to_tick_size
from utils.math import PositionCalculator, Direction


def ejemplo_calculo_completo():
    """
    Ejemplo completo con los datos solicitados:
    Balance=1000, riesgo=1%, asset=BTC/USDT, entry usar precio de mercado, 
    ATR=800, multiplier=0.5, leverage=1
    """
    print("🚀 TRADING CALCULATOR - EJEMPLO DE USO")
    print("=" * 50)
    
    # Inicializar calculadoras
    calculator = PositionCalculator()
    price_fetcher = PriceDataFetcher()
    
    # Parámetros del ejemplo
    account_balance = 1000.0
    risk_percent = 1.0
    symbol = 'BTC/USDT'
    direction = Direction.LONG
    leverage = 1.0
    atr_value = 800.0  # ATR simulado
    atr_multiplier = 0.5
    reward_ratio = 2.0
    
    print(f"📊 PARÁMETROS:")
    print(f"   Balance: ${account_balance:,.2f}")
    print(f"   Riesgo: {risk_percent}%")
    print(f"   Símbolo: {symbol}")
    print(f"   Dirección: {direction.value}")
    print(f"   Leverage: {leverage}x")
    print(f"   ATR: ${atr_value:.2f}")
    print(f"   ATR Multiplier: {atr_multiplier}")
    print(f"   Risk:Reward: 1:{reward_ratio}")
    print()
    
    # Paso 1: Obtener precio de mercado (simulado para el ejemplo)
    print("🔄 Obteniendo precio de mercado...")
    
    # En la aplicación real, esto vendría de la API
    # market_price = price_fetcher.get_market_price(symbol, 'binance')
    # Para el ejemplo, usamos un precio simulado
    market_price = 117500.0  # Precio simulado para BTC
    
    if market_price and validate_price_data(market_price, symbol):
        entry_price = market_price
        print(f"✅ Precio obtenido: ${entry_price:,.2f}")
    else:
        print("❌ Error obteniendo precio. Usando precio simulado.")
        entry_price = 117500.0
    
    print()
    
    # Paso 2: Calcular riesgo en dólares
    dollar_risk = calculator.calculate_dollar_risk(account_balance, risk_percent)
    print(f"💰 Riesgo en dólares: ${dollar_risk:.2f}")
    
    # Paso 3: Calcular Stop Loss usando ATR
    stop_price = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_multiplier, direction)
    print(f"🛑 Stop Loss (ATR): ${stop_price:,.2f}")
    
    # Paso 4: Validar el setup básico
    valid, message = calculator.validate_trade_setup(entry_price, stop_price, direction)
    if not valid:
        print(f"❌ Setup inválido: {message}")
        return
    
    print(f"✅ Setup válido")
    
    # Paso 4.5: Validar setup de leverage
    leverage_valid, leverage_warning = calculator.validate_leverage_setup(leverage, entry_price, stop_price, direction)
    if not leverage_valid:
        print(f"❌ Problema con leverage: {leverage_warning}")
        return
    
    if leverage_warning:
        print(f"⚠️ Advertencia: {leverage_warning}")
    
    # Paso 5: Calcular riesgo por unidad
    risk_per_unit = calculator.calculate_risk_per_unit(entry_price, stop_price)
    print(f"📏 Distancia SL: ${risk_per_unit:.2f}")
    
    # Paso 6: Calcular tamaño de posición
    position_size = calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
    position_size = calculator.round_position_size(position_size, 6)
    print(f"📊 Tamaño posición: {position_size:.6f} BTC")
    
    # Paso 7: Calcular Take Profit
    tp_price = calculator.calculate_take_profit(entry_price, risk_per_unit, reward_ratio, direction)
    print(f"🎯 Take Profit: ${tp_price:,.2f}")
    
    # Paso 8: Redondear precios al tick size
    tick_size = get_tick_size(symbol, entry_price)
    stop_price_rounded = round_to_tick_size(stop_price, tick_size)
    tp_price_rounded = round_to_tick_size(tp_price, tick_size)
    
    print(f"🔧 Tick size: ${tick_size}")
    print(f"🛑 SL redondeado: ${stop_price_rounded:,.2f}")
    print(f"🎯 TP redondeado: ${tp_price_rounded:,.2f}")
    
    # Paso 8.5: Calcular información de liquidación (solo para leverage > 1)
    liquidation_price = None
    required_margin = None
    if leverage > 1:
        liquidation_price = calculator.calculate_liquidation_price(entry_price, leverage, direction)
        required_margin = calculator.calculate_required_margin(position_size, entry_price, leverage)
        
        print(f"💀 Precio liquidación: ${liquidation_price:,.2f}")
        print(f"💰 Margen requerido: ${required_margin:,.2f}")
        
        # Verificar seguridad
        distance_to_liq = abs(entry_price - liquidation_price)
        distance_to_sl = abs(entry_price - stop_price_rounded)
        safety_ratio = distance_to_sl / distance_to_liq
        
        if safety_ratio > 0.8:
            print(f"⚠️ ADVERTENCIA: SL muy cerca de liquidación (ratio: {safety_ratio:.2f})")
        else:
            print(f"✅ SL seguro respecto a liquidación (ratio: {safety_ratio:.2f})")
    
    # Paso 9: Calcular ganancias/pérdidas potenciales
    potential_profit = calculator.calculate_potential_profit(position_size, entry_price, tp_price_rounded, direction)
    max_loss = calculator.calculate_max_loss(position_size, entry_price, stop_price_rounded, direction)
    
    print()
    print("📈 RESUMEN FINAL:")
    print("=" * 30)
    print(f"   Entry: ${entry_price:,.2f}")
    print(f"   Stop Loss: ${stop_price_rounded:,.2f}")
    print(f"   Take Profit: ${tp_price_rounded:,.2f}")
    if liquidation_price:
        print(f"   Liquidación: ${liquidation_price:,.2f}")
    print(f"   Position Size: {position_size:.6f} BTC")
    print(f"   Value: ${position_size * entry_price:,.2f}")
    if required_margin:
        print(f"   Margen: ${required_margin:,.2f}")
    print(f"   Max Loss: ${max_loss:.2f}")
    print(f"   Potential Profit: ${potential_profit:.2f}")
    print(f"   R:R Ratio: 1:{potential_profit/max_loss:.2f}")
    print(f"   ROI: {(potential_profit/max_loss)*100:.1f}%")
    
    # Formato para broker
    print()
    print("📋 PARA COPIAR AL BROKER:")
    print("-" * 30)
    print(f"LONG {position_size:.6f} BTC @ ${entry_price:,.2f}")
    print(f"SL: ${stop_price_rounded:,.2f}")
    print(f"TP: ${tp_price_rounded:,.2f}")
    
    return {
        'entry_price': entry_price,
        'stop_loss': stop_price_rounded,
        'take_profit': tp_price_rounded,
        'position_size': position_size,
        'dollar_risk': dollar_risk,
        'potential_profit': potential_profit,
        'max_loss': max_loss
    }


def ejemplo_comparacion_manual_vs_atr():
    """Comparar cálculo manual vs ATR"""
    print("\n\n🔍 COMPARACIÓN: MANUAL vs ATR")
    print("=" * 40)
    
    calculator = PositionCalculator()
    
    # Parámetros comunes
    entry_price = 117500.0
    direction = Direction.LONG
    
    # Método 1: Manual con porcentaje
    print("📊 MÉTODO MANUAL (1% del precio):")
    stop_manual = calculator.calculate_stop_loss_manual(entry_price, 1.0, direction, True)
    distance_manual = abs(entry_price - stop_manual)
    print(f"   SL: ${stop_manual:,.2f}")
    print(f"   Distancia: ${distance_manual:,.2f}")
    
    # Método 2: ATR
    print("\n📊 MÉTODO ATR (ATR=800, mult=0.5):")
    atr_value = 800.0
    atr_mult = 0.5
    stop_atr = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_mult, direction)
    distance_atr = abs(entry_price - stop_atr)
    print(f"   SL: ${stop_atr:,.2f}")
    print(f"   Distancia: ${distance_atr:,.2f}")
    
    print(f"\n💡 DIFERENCIA:")
    print(f"   Manual es {abs(distance_manual - distance_atr):,.2f} ${'' if distance_manual > distance_atr else 'menos'} {'más' if distance_manual > distance_atr else ''} arriesgado")
    
    # Impacto en position size
    dollar_risk = 10.0
    size_manual = dollar_risk / distance_manual
    size_atr = dollar_risk / distance_atr
    
    print(f"\n📊 IMPACTO EN POSITION SIZE:")
    print(f"   Manual: {size_manual:.6f} BTC")
    print(f"   ATR: {size_atr:.6f} BTC")
    print(f"   Diferencia: {abs(size_manual - size_atr):.6f} BTC")


def ejemplo_leverage_comparison():
    """Ejemplo comparando spot vs futuros con leverage"""
    print("\n\n⚡ COMPARACIÓN: SPOT vs FUTUROS")
    print("=" * 40)
    
    calculator = PositionCalculator()
    
    # Parámetros
    dollar_risk = 10.0
    risk_per_unit = 400.0
    entry_price = 117500.0
    direction = Direction.LONG
    
    # Spot (leverage = 1)
    size_spot = calculator.calculate_position_size(dollar_risk, risk_per_unit, 1.0)
    margin_spot = calculator.calculate_required_margin(size_spot, entry_price, 1.0)
    
    print(f"📊 SPOT TRADING (1x):")
    print(f"   Position Size: {size_spot:.6f} BTC")
    print(f"   Capital requerido: ${margin_spot:,.2f}")
    print(f"   Sin riesgo de liquidación")
    
    # Futuros con leverage
    leverages = [5, 10, 20]
    for lev in leverages:
        size_futures = calculator.calculate_position_size(dollar_risk, risk_per_unit, lev)
        margin_futures = calculator.calculate_required_margin(size_futures, entry_price, lev)
        liq_price = calculator.calculate_liquidation_price(entry_price, lev, direction)
        
        print(f"\n📊 FUTUROS ({lev}x leverage):")
        print(f"   Position Size: {size_futures:.6f} BTC")
        print(f"   Capital requerido: ${margin_futures:,.2f}")
        print(f"   💀 Liquidación en: ${liq_price:,.2f}")
        print(f"   ⚠️ Distancia a liq: ${abs(entry_price - liq_price):,.2f}")
        
        # Advertencia de riesgo
        distance_to_liq = abs(entry_price - liq_price)
        if distance_to_liq < risk_per_unit:
            print(f"   🚨 PELIGRO: Liquidación más cerca que SL!")
        elif distance_to_liq < risk_per_unit * 2:
            print(f"   ⚠️ CUIDADO: Liquidación muy cerca del SL")


if __name__ == '__main__':
    try:
        # Ejecutar ejemplo principal
        resultado = ejemplo_calculo_completo()
        
        # Ejecutar comparaciones
        ejemplo_comparacion_manual_vs_atr()
        ejemplo_leverage_comparison()
        
        print("\n\n✅ Ejemplo completado exitosamente!")
        print("\n💡 NOTAS IMPORTANTES:")
        print("   • Siempre verifica los precios antes de operar")
        print("   • El ATR proporciona stops más adaptativos a la volatilidad")
        print("   • Con leverage alto, usa position sizes menores")
        print("   • Este es solo un ejemplo educativo")
        
    except Exception as e:
        print(f"\n❌ Error ejecutando ejemplo: {e}")
        import traceback
        traceback.print_exc()