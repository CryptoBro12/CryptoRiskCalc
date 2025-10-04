"""
Demostración básica de la lógica del Trading Calculator
Este archivo puede ejecutarse sin PySimpleGUI para probar la lógica de cálculo
"""

import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.math import PositionCalculator, Direction


def demo_calculadora_terminal():
    """Demo de la calculadora desde terminal"""
    print("🚀 TRADING CALCULATOR - DEMO TERMINAL")
    print("=" * 50)
    
    calculator = PositionCalculator()
    
    try:
        # Obtener inputs del usuario
        print("\n📊 CONFIGURACIÓN DEL TRADE:")
        balance = float(input("Balance de cuenta (USD): ") or "1000")
        risk_pct = float(input("Riesgo (%) [1.0]: ") or "1.0")
        symbol = input("Símbolo [BTC/USDT]: ") or "BTC/USDT"
        
        direction_input = input("Dirección (L/S) [L]: ").upper() or "L"
        direction = Direction.LONG if direction_input == "L" else Direction.SHORT
        
        entry_price = float(input("Precio de entrada: ") or "117500")
        
        print("\n🛑 STOP LOSS:")
        sl_mode = input("Modo SL - ATR(A) o Manual(M) [A]: ").upper() or "A"
        
        if sl_mode == "A":
            atr_value = float(input("Valor ATR: ") or "800")
            atr_mult = float(input("ATR Multiplier [1.5]: ") or "1.5")
            stop_price = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_mult, direction)
        else:
            sl_distance = float(input("Distancia SL ($): ") or "400")
            stop_price = calculator.calculate_stop_loss_manual(entry_price, sl_distance, direction, False)
        
        rr_ratio = float(input("Risk:Reward [2.0]: ") or "2.0")
        leverage = float(input("Leverage [1.0]: ") or "1.0")
        
        # Calcular
        print("\n⚙️  CALCULANDO...")
        
        # Validar setup
        valid, error = calculator.validate_trade_setup(entry_price, stop_price, direction)
        if not valid:
            print(f"❌ Error: {error}")
            return
            
        # Calcular valores
        dollar_risk = calculator.calculate_dollar_risk(balance, risk_pct)
        risk_per_unit = calculator.calculate_risk_per_unit(entry_price, stop_price)
        position_size = calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
        position_size = calculator.round_position_size(position_size, 6)
        tp_price = calculator.calculate_take_profit(entry_price, risk_per_unit, rr_ratio, direction)
        
        potential_profit = calculator.calculate_potential_profit(position_size, entry_price, tp_price, direction)
        max_loss = calculator.calculate_max_loss(position_size, entry_price, stop_price, direction)
        
        # Mostrar resultados
        print("\n✅ RESULTADOS:")
        print("=" * 30)
        print(f"💰 Riesgo en dólares: ${dollar_risk:.2f}")
        print(f"📏 Distancia SL: ${risk_per_unit:.2f}")
        print(f"📊 Tamaño posición: {position_size:.6f} {symbol.split('/')[0]}")
        print(f"💵 Valor posición: ${position_size * entry_price:,.2f}")
        print()
        print(f"📈 PRECIOS:")
        print(f"   Entrada: ${entry_price:,.2f}")
        print(f"   Stop Loss: ${stop_price:,.2f}")
        print(f"   Take Profit: ${tp_price:,.2f}")
        print()
        print(f"⚖️  RIESGO/RECOMPENSA:")
        print(f"   Pérdida máxima: ${max_loss:.2f}")
        print(f"   Ganancia potencial: ${potential_profit:.2f}")
        print(f"   R:R Real: 1:{potential_profit/max_loss:.2f}")
        print(f"   ROI: {(potential_profit/max_loss)*100:.1f}%")
        
        print(f"\n📋 PARA BROKER:")
        print(f"{direction.value.upper()} {position_size:.6f} {symbol.split('/')[0]} @ ${entry_price:,.2f}")
        print(f"SL: ${stop_price:,.2f} | TP: ${tp_price:,.2f}")
        
    except ValueError as e:
        print(f"❌ Error en los datos: {e}")
    except KeyboardInterrupt:
        print(f"\n👋 Demo cancelada por el usuario")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")


def demo_ejemplo_rapido():
    """Demo rápido con valores predefinidos"""
    print("\n\n🚀 EJEMPLO RÁPIDO:")
    print("=" * 30)
    
    calculator = PositionCalculator()
    
    # Ejemplo predefinido
    balance = 1000
    risk_pct = 1.0
    entry_price = 117500
    atr_value = 800
    atr_mult = 0.5
    direction = Direction.LONG
    rr_ratio = 2.0
    leverage = 1.0
    
    # Calcular
    dollar_risk = calculator.calculate_dollar_risk(balance, risk_pct)
    stop_price = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_mult, direction)
    risk_per_unit = calculator.calculate_risk_per_unit(entry_price, stop_price)
    position_size = calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
    tp_price = calculator.calculate_take_profit(entry_price, risk_per_unit, rr_ratio, direction)
    
    print(f"Balance: ${balance:,} | Riesgo: {risk_pct}% | Entry: ${entry_price:,}")
    print(f"ATR: ${atr_value} | Mult: {atr_mult} | R:R: 1:{rr_ratio}")
    print(f"→ SL: ${stop_price:,} | TP: ${tp_price:,}")
    print(f"→ Position: {position_size:.6f} BTC | Risk: ${dollar_risk}")


if __name__ == "__main__":
    try:
        # Ejemplo rápido primero
        demo_ejemplo_rapido()
        
        # Preguntar si quiere demo interactiva
        print("\n" + "="*50)
        respuesta = input("¿Quieres probar la demo interactiva? (s/N): ").lower()
        
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            demo_calculadora_terminal()
        else:
            print("👋 ¡Gracias! Prueba la aplicación con interfaz ejecutando: python main.py")
            
    except Exception as e:
        print(f"Error: {e}")