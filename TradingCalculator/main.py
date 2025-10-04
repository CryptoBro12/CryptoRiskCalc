import PySimpleGUI as sg
import json
import csv
import os
from datetime import datetime
from typing import Optional, Dict, Any
import threading
import time

# Importar nuestros módulos
from utils.pricing import PriceDataFetcher, validate_price_data, get_tick_size, round_to_tick_size
from utils.math import PositionCalculator, Direction
from utils.config import (DEFAULT_SYMBOLS, UI_PRESETS, LEVERAGE_CONFIG, 
                         RISK_MANAGEMENT, FILE_CONFIG, VALIDATION_MESSAGES)


class TradingCalculatorApp:
    """Aplicación principal del calculador de trading"""
    
    def __init__(self):
        self.price_fetcher = PriceDataFetcher()
        self.calculator = PositionCalculator()
        self.current_price = None
        self.current_atr = None
        self.calculation_history = []
        
        # Configurar tema
        sg.theme('DarkBlue3')
        sg.set_options(font=('Arial', 10))
        
        # Datos por defecto
        self.default_symbols = DEFAULT_SYMBOLS
        self.risk_presets = UI_PRESETS['risk_presets']
        self.rr_ratios = UI_PRESETS['rr_ratios']
        self.atr_multipliers = UI_PRESETS['atr_multipliers']
        self.leverage_presets = UI_PRESETS['leverage_presets']
        
    def create_layout(self):
        """Crear el layout de la interfaz"""
        
        # Colores del tema
        bg_color = '#0b0f14'
        accent_color = '#1e90ff'
        text_color = 'white'
        
        # Columna izquierda - Inputs
        left_column = [
            [sg.Text('💼 TRADING CALCULATOR', font=('Arial', 16, 'bold'), 
                    text_color=accent_color, justification='center')],
            [sg.HSeparator(color='gray')],
            
            # Balance y Riesgo
            [sg.Text('Balance de Cuenta (USD):', size=(20, 1)), 
             sg.Input('1000', key='-BALANCE-', size=(15, 1))],
            
            [sg.Text('Riesgo:', size=(20, 1))],
            [sg.Radio('0.5%', 'RISK', key='-RISK_0.5-'), 
             sg.Radio('1%', 'RISK', key='-RISK_1-', default=True),
             sg.Radio('1.5%', 'RISK', key='-RISK_1.5-'),
             sg.Radio('2%', 'RISK', key='-RISK_2-')],
            [sg.Text('Custom (%):'), sg.Input('', key='-RISK_CUSTOM-', size=(10, 1))],
            
            [sg.HSeparator(color='gray')],
            
            # Activo
            [sg.Text('Activo:', size=(20, 1))],
            [sg.Combo(self.default_symbols, default_value='BTC/USDT', key='-SYMBOL-', size=(15, 1)),
             sg.Text('Exchange:'), sg.Combo(['binance', 'coinbase', 'kraken'], 
                                          default_value='binance', key='-EXCHANGE-', size=(10, 1))],
            
            # Dirección
            [sg.Text('Dirección:', size=(20, 1))],
            [sg.Radio('Long', 'DIRECTION', key='-LONG-', default=True),
             sg.Radio('Short', 'DIRECTION', key='-SHORT-')],
            
            [sg.HSeparator(color='gray')],
            
            # Precio de entrada
            [sg.Text('Precio de Entrada:', size=(20, 1))],
            [sg.Radio('Precio de mercado', 'ENTRY', key='-MARKET_PRICE-', default=True),
             sg.Button('🔄 Obtener', key='-GET_PRICE-', size=(8, 1))],
            [sg.Radio('Manual', 'ENTRY', key='-MANUAL_PRICE-'),
             sg.Input('', key='-ENTRY_PRICE-', size=(15, 1))],
            [sg.Text('Precio actual: ', size=(15, 1)), 
             sg.Text('--', key='-CURRENT_PRICE-', text_color=accent_color)],
            
            [sg.HSeparator(color='gray')],
            
            # Modo Stop Loss
            [sg.Text('Modo Stop Loss:', size=(20, 1))],
            [sg.Radio('Auto (ATR)', 'SL_MODE', key='-ATR_MODE-', default=True),
             sg.Text('Multiplicador:'), 
             sg.Combo(self.atr_multipliers, default_value=1.5, key='-ATR_MULT-', size=(8, 1))],
            [sg.Radio('Manual', 'SL_MODE', key='-MANUAL_SL-'),
             sg.Input('', key='-SL_DISTANCE-', size=(10, 1)),
             sg.Radio('$', 'SL_UNIT', key='-SL_DOLLAR-', default=True),
             sg.Radio('%', 'SL_UNIT', key='-SL_PERCENT-')],
            [sg.Text('ATR actual: '), sg.Text('--', key='-CURRENT_ATR-', text_color=accent_color)],
            
            [sg.HSeparator(color='gray')],
            
            # Risk:Reward y Leverage
            [sg.Text('Risk:Reward:', size=(20, 1))],
            [sg.Combo(self.rr_ratios, default_value=2.0, key='-RR_RATIO-', size=(8, 1)),
             sg.Text('Leverage:'), sg.Combo(self.leverage_presets, default_value=1, key='-LEVERAGE-', size=(8, 1))],
            
            [sg.HSeparator(color='gray')],
            
            # Botón calcular
            [sg.Button('📊 CALCULAR', key='-CALCULATE-', size=(20, 2), 
                      button_color=(text_color, accent_color), font=('Arial', 12, 'bold'),
                      tooltip='Calcula SL, TP y tamaño de posición. Recomendado usar modo ATR para SL realista.')],
        ]
        
        # Columna derecha - Resultados
        right_column = [
            [sg.Text('📈 RESULTADOS', font=('Arial', 14, 'bold'), 
                    text_color=accent_color, justification='center')],
            [sg.HSeparator(color='gray')],
            
            # Área de resultados
            [sg.Multiline('Presiona CALCULAR para ver los resultados...\n\n' +
                         '⚠️ DISCLAIMER:\n' +
                         'Esta herramienta es solo educativa.\n' +
                         'No soy asesor financiero.\n' +
                         'Usa órdenes bajo tu propia responsabilidad.',
                         key='-RESULTS-', size=(50, 25), 
                         background_color='#1a1a1a', text_color=text_color,
                         disabled=True, autoscroll=True)],
            
            # Botones de acción
            [sg.Button('📋 Copiar SL/TP', key='-COPY_SLTP-', size=(12, 1)),
             sg.Button('📋 Copiar Orden', key='-COPY_ORDER-', size=(12, 1)),
             sg.Button('💾 Exportar CSV', key='-EXPORT_CSV-', size=(12, 1))],
            
            [sg.HSeparator(color='gray')],
            
            # Log de cálculos
            [sg.Text('📝 Últimos cálculos:', font=('Arial', 10, 'bold'))],
            [sg.Listbox([], key='-HISTORY-', size=(50, 8), 
                       background_color='#1a1a1a', text_color=text_color)],
        ]
        
        # Layout principal
        layout = [
            [sg.Column(left_column, vertical_alignment='top', pad=(10, 10)),
             sg.VSeparator(),
             sg.Column(right_column, vertical_alignment='top', pad=(10, 10))]
        ]
        
        return layout
        
    def run(self):
        """Ejecutar la aplicación"""
        layout = self.create_layout()
        
        window = sg.Window('Trading Calculator - Risk Management Tool', 
                          layout, 
                          resizable=True,
                          finalize=True,
                          icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None)
        
        while True:
            event, values = window.read(timeout=100)
            
            if event == sg.WIN_CLOSED:
                break
                
            elif event == '-GET_PRICE-':
                self.get_current_price(window, values)
                
            elif event == '-CALCULATE-':
                self.calculate_trade(window, values)
                
            elif event == '-COPY_SLTP-':
                self.copy_sltp_to_clipboard(window)
                
            elif event == '-COPY_ORDER-':
                self.copy_order_to_clipboard(window)
                
            elif event == '-EXPORT_CSV-':
                self.export_to_csv(window)
        
        window.close()
        
    def get_current_price(self, window, values):
        """Obtener precio actual del mercado"""
        def fetch_price():
            try:
                symbol = values['-SYMBOL-'].strip()
                exchange = values['-EXCHANGE-']
                
                if not symbol:
                    window['-CURRENT_PRICE-'].update('Error: Símbolo vacío')
                    return
                    
                window['-CURRENT_PRICE-'].update('Obteniendo...')
                
                # Obtener precio
                price = self.price_fetcher.get_market_price(symbol, exchange)
                
                if price and validate_price_data(price, symbol):
                    self.current_price = price
                    window['-CURRENT_PRICE-'].update(f'${price:,.2f}')
                    
                    # También obtener ATR si está en modo auto
                    if values['-ATR_MODE-']:
                        self.get_atr_data(symbol, exchange, window)
                else:
                    window['-CURRENT_PRICE-'].update('Error: No disponible')
                    
            except Exception as e:
                window['-CURRENT_PRICE-'].update(f'Error: {str(e)[:20]}...')
        
        # Ejecutar en thread separado para no bloquear UI
        threading.Thread(target=fetch_price, daemon=True).start()
        
    def get_atr_data(self, symbol, exchange, window):
        """Obtener datos ATR"""
        try:
            df = self.price_fetcher.get_ohlcv_data(symbol, '1h', 500, exchange)
            if df is not None:
                atr = self.price_fetcher.calculate_atr(df, 14)
                if atr:
                    self.current_atr = atr
                    window['-CURRENT_ATR-'].update(f'${atr:.2f}')
                else:
                    window['-CURRENT_ATR-'].update('No disponible')
            else:
                window['-CURRENT_ATR-'].update('Error obteniendo datos')
        except Exception as e:
            window['-CURRENT_ATR-'].update('Error')
            
    def calculate_trade(self, window, values):
        """Calcular el trade completo"""
        try:
            # Validar inputs
            validation_result = self.validate_inputs(values)
            if not validation_result['valid']:
                self.show_error(window, validation_result['error'])
                return
                
            # Extraer valores
            account_balance = float(values['-BALANCE-'])
            risk_percent = self.get_risk_percent(values)
            symbol = values['-SYMBOL-'].strip()
            direction = Direction.LONG if values['-LONG-'] else Direction.SHORT
            leverage = float(values['-LEVERAGE-']) if values['-LEVERAGE-'] else 1.0
            rr_ratio = float(values['-RR_RATIO-'])
            
            # Precio de entrada
            if values['-MARKET_PRICE-']:
                if self.current_price is None:
                    self.show_error(window, "Primero obtén el precio de mercado")
                    return
                entry_price = self.current_price
            else:
                entry_price = float(values['-ENTRY_PRICE-'])
                
            # Calcular stop loss
            if values['-ATR_MODE-']:
                if self.current_atr is None:
                    self.show_error(window, "ATR no disponible. Usa modo manual o obtén precio primero")
                    return
                atr_mult = float(values['-ATR_MULT-'])
                stop_price = self.calculator.calculate_stop_loss_atr(
                    entry_price, self.current_atr, atr_mult, direction)
            else:
                distance = float(values['-SL_DISTANCE-'])
                is_percent = values['-SL_PERCENT-']
                stop_price = self.calculator.calculate_stop_loss_manual(
                    entry_price, distance, direction, is_percent)
                    
            # Validar setup básico
            valid, error = self.calculator.validate_trade_setup(entry_price, stop_price, direction)
            if not valid:
                self.show_error(window, error)
                return
            
            # Validar setup de leverage
            leverage_valid, leverage_warning = self.calculator.validate_leverage_setup(
                leverage, entry_price, stop_price, direction)
            if not leverage_valid:
                self.show_error(window, leverage_warning)
                return
                
            # Calcular posición
            dollar_risk = self.calculator.calculate_dollar_risk(account_balance, risk_percent)
            risk_per_unit = self.calculator.calculate_risk_per_unit(entry_price, stop_price)
            
            if risk_per_unit < 0.01:  # Validación mínima
                self.show_error(window, "Distancia del stop loss muy pequeña (< $0.01)")
                return
                
            position_size = self.calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
            position_size = self.calculator.round_position_size(position_size, 6)
            
            # Calcular take profit
            tp_price = self.calculator.calculate_take_profit(entry_price, risk_per_unit, rr_ratio, direction)
            
            # Redondear precios al tick size
            tick_size = get_tick_size(symbol, entry_price)
            stop_price = round_to_tick_size(stop_price, tick_size)
            tp_price = round_to_tick_size(tp_price, tick_size)
            
            # Calcular ganancias/pérdidas
            potential_profit = self.calculator.calculate_potential_profit(
                position_size, entry_price, tp_price, direction)
            max_loss = self.calculator.calculate_max_loss(
                position_size, entry_price, stop_price, direction)
                
            # Crear resumen
            trade_summary = self.calculator.format_trade_summary(
                entry_price, stop_price, tp_price, position_size, 
                dollar_risk, potential_profit, symbol, direction, leverage)
            trade_summary['timestamp'] = datetime.now().strftime('%H:%M:%S')
            
            # Mostrar resultados
            self.display_results(window, trade_summary, values)
            
            # Guardar en historial
            self.calculation_history.append(trade_summary)
            if len(self.calculation_history) > 10:  # Mantener solo últimos 10
                self.calculation_history.pop(0)
            self.update_history(window)
            
        except ValueError as e:
            self.show_error(window, f"Error en los datos: {str(e)}")
        except Exception as e:
            self.show_error(window, f"Error inesperado: {str(e)}")
            
    def validate_inputs(self, values) -> Dict[str, Any]:
        """Validar todos los inputs"""
        try:
            # Balance
            balance = float(values['-BALANCE-'])
            if balance <= 0:
                return {'valid': False, 'error': 'Balance debe ser mayor que 0'}
                
            # Riesgo
            risk = self.get_risk_percent(values)
            if risk <= 0 or risk > 50:
                return {'valid': False, 'error': 'Riesgo debe estar entre 0.1% y 50%'}
                
            # Símbolo
            symbol = values['-SYMBOL-'].strip()
            if not symbol:
                return {'valid': False, 'error': 'Selecciona un símbolo'}
                
            # Precio manual si está seleccionado
            if values['-MANUAL_PRICE-']:
                try:
                    price = float(values['-ENTRY_PRICE-'])
                    if price <= 0:
                        return {'valid': False, 'error': 'Precio de entrada debe ser mayor que 0'}
                except:
                    return {'valid': False, 'error': 'Precio de entrada inválido'}
                    
            # Stop loss manual si está seleccionado
            if values['-MANUAL_SL-']:
                try:
                    distance = float(values['-SL_DISTANCE-'])
                    if distance <= 0:
                        return {'valid': False, 'error': 'Distancia de stop loss debe ser mayor que 0'}
                except:
                    return {'valid': False, 'error': 'Distancia de stop loss inválida'}
                    
            # Leverage
            try:
                leverage = float(values['-LEVERAGE-']) if values['-LEVERAGE-'] else 1.0
                if leverage <= 0 or leverage > 100:
                    return {'valid': False, 'error': 'Leverage debe estar entre 1 y 100'}
            except:
                return {'valid': False, 'error': 'Leverage inválido'}
                
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {'valid': False, 'error': f'Error de validación: {str(e)}'}
            
    def get_risk_percent(self, values) -> float:
        """Obtener el porcentaje de riesgo seleccionado"""
        if values['-RISK_CUSTOM-'].strip():
            return float(values['-RISK_CUSTOM-'])
        elif values['-RISK_0.5-']:
            return 0.5
        elif values['-RISK_1-']:
            return 1.0
        elif values['-RISK_1.5-']:
            return 1.5
        elif values['-RISK_2-']:
            return 2.0
        else:
            return 1.0  # Default
            
    def display_results(self, window, trade_summary, values):
        """Mostrar resultados en la interfaz"""
        symbol = trade_summary['symbol']
        direction = trade_summary['direction']
        entry = trade_summary['entry_price']
        sl = trade_summary['stop_loss']
        tp = trade_summary['take_profit']
        size = trade_summary['position_size']
        risk = trade_summary['dollar_risk']
        profit = trade_summary['potential_profit']
        leverage = trade_summary['leverage']
        rr_actual = profit / risk if risk > 0 else 0
        liquidation_price = trade_summary.get('liquidation_price')
        required_margin = trade_summary.get('required_margin', 0)
        
        # Determinar unidad base del símbolo
        base_unit = symbol.split('/')[0] if '/' in symbol else symbol
        
        # Agregar información de liquidación si aplica
        liquidation_info = ""
        if leverage > 1 and liquidation_price:
            distance_to_liq = abs(entry - liquidation_price)
            distance_to_sl = abs(entry - sl)
            safety_ratio = distance_to_sl / distance_to_liq if distance_to_liq > 0 else 0
            
            liquidation_info = f"""
💀 INFORMACIÓN DE LIQUIDACIÓN (Leverage {leverage}x):
   Precio de Liquidación: ${liquidation_price:,.2f}
   Margen Requerido: ${required_margin:,.2f}
   Distancia a Liquidación: ${distance_to_liq:,.2f}
   Ratio Seguridad SL/Liq: {safety_ratio:.2f} {'✅' if safety_ratio < 0.8 else '⚠️'}
   {'   ⚠️ SL muy cerca de liquidación!' if safety_ratio > 0.8 else ''}"""
        
        # Crear texto de resultados
        results_text = f"""
🎯 CÁLCULO COMPLETADO - {datetime.now().strftime('%H:%M:%S')}
{'='*50}

📊 SETUP DEL TRADE:
   Símbolo: {symbol}
   Dirección: {direction}
   Leverage: {leverage}x
   Modo SL: {'ATR' if values['-ATR_MODE-'] else 'Manual'}

💰 PRECIOS:
   Entrada: ${entry:,.2f}
   Stop Loss: ${sl:,.2f}
   Take Profit: ${tp:,.2f}
   
📏 DISTANCIAS:
   SL Distance: ${abs(entry - sl):,.2f} ({abs(entry - sl)/entry*100:.2f}%)
   TP Distance: ${abs(tp - entry):,.2f} ({abs(tp - entry)/entry*100:.2f}%)

💼 POSICIÓN:
   Tamaño: {size:.6f} {base_unit}
   Valor Total: ${size * entry:,.2f}
   {'Margen Usado: $' + f'{required_margin:,.2f}' if leverage > 1 else ''}
   
⚖️ RIESGO/RECOMPENSA:
   Riesgo ($): ${risk:.2f}
   Ganancia Potencial: ${profit:.2f}
   R:R Real: 1:{rr_actual:.2f}
   
📈 RENDIMIENTO:
   ROI Potencial: {(profit/risk)*100:.1f}%
   % de Balance en Riesgo: {(risk/(float(values['-BALANCE-'])))*100:.2f}%
{liquidation_info}

⚠️ Verifica siempre los precios antes de operar
"""
        
        window['-RESULTS-'].update(results_text)
        
        # Guardar último cálculo para copiar
        self.last_calculation = {
            'sl_tp_text': f"SL: ${sl:.2f} | TP: ${tp:.2f}",
            'order_text': f"{direction} {size:.6f} {base_unit} @ ${entry:.2f}\nSL: ${sl:.2f} | TP: ${tp:.2f}",
            'trade_summary': trade_summary
        }
        
    def show_error(self, window, message):
        """Mostrar mensaje de error"""
        error_text = f"""
❌ ERROR
{'='*50}

{message}

📋 SOLUCIONES COMUNES:
• Verifica que todos los campos estén completos
• Para LONG: Stop Loss < Precio Entrada
• Para SHORT: Stop Loss > Precio Entrada
• Balance y riesgo deben ser > 0
• Obtén precio de mercado antes de calcular

⚠️ Si el problema persiste, verifica tu conexión a internet
"""
        window['-RESULTS-'].update(error_text)
        
    def update_history(self, window):
        """Actualizar el historial de cálculos"""
        history_items = []
        for calc in reversed(self.calculation_history):  # Más reciente primero
            timestamp = calc.get('timestamp', 'N/A')
            symbol = calc['symbol']
            direction = calc['direction']
            entry = calc['entry_price']
            risk = calc['dollar_risk']
            
            item = f"{timestamp} | {direction} {symbol} @ ${entry:.2f} | Risk: ${risk:.0f}"
            history_items.append(item)
            
        window['-HISTORY-'].update(history_items)
        
    def copy_sltp_to_clipboard(self, window):
        """Copiar SL/TP al portapapeles"""
        if hasattr(self, 'last_calculation'):
            try:
                import pyperclip
                pyperclip.copy(self.last_calculation['sl_tp_text'])
                sg.popup_quick_message('✅ SL/TP copiado al portapapeles', 
                                     background_color='green', text_color='white')
            except ImportError:
                # Fallback manual
                sg.popup_scrolled(self.last_calculation['sl_tp_text'], 
                                title='Copiar SL/TP manualmente')
        else:
            sg.popup_error('No hay cálculos para copiar')
            
    def copy_order_to_clipboard(self, window):
        """Copiar orden completa al portapapeles"""
        if hasattr(self, 'last_calculation'):
            try:
                import pyperclip
                pyperclip.copy(self.last_calculation['order_text'])
                sg.popup_quick_message('✅ Orden copiada al portapapeles', 
                                     background_color='green', text_color='white')
            except ImportError:
                sg.popup_scrolled(self.last_calculation['order_text'], 
                                title='Copiar orden manualmente')
        else:
            sg.popup_error('No hay cálculos para copiar')
            
    def export_to_csv(self, window):
        """Exportar historial a CSV"""
        if not self.calculation_history:
            sg.popup_error('No hay datos para exportar')
            return
            
        try:
            filename = f"trading_calculations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['timestamp', 'symbol', 'direction', 'entry_price', 'stop_loss', 
                            'take_profit', 'position_size', 'dollar_risk', 'potential_profit', 
                            'risk_reward_ratio', 'leverage']
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for calc in self.calculation_history:
                    writer.writerow(calc)
                    
            sg.popup(f'✅ Exportado exitosamente:\n{filename}', title='Exportación completada')
            
        except Exception as e:
            sg.popup_error(f'Error exportando: {str(e)}')


def main():
    """Función principal"""
    try:
        app = TradingCalculatorApp()
        app.run()
    except Exception as e:
        sg.popup_error(f'Error iniciando aplicación: {str(e)}')


if __name__ == '__main__':
    main()