import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
import os
from datetime import datetime
from typing import Optional, Dict, Any
import threading
import time

# Import our modules
from utils.pricing import PriceDataFetcher, validate_price_data, get_tick_size, round_to_tick_size
from utils.math import PositionCalculator, Direction


class TradingCalculatorApp:
    """Main trading calculator application using Tkinter"""
    
    def __init__(self):
        self.price_fetcher = PriceDataFetcher()
        self.calculator = PositionCalculator()
        self.current_price = None
        self.current_atr = None
        self.calculation_history = []
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Trading Calculator - Risk Management Tool")
        self.root.geometry("1000x700")
        self.root.configure(bg='#0b0f14')
        
        # Configure styles
        self.setup_styles()
        
        # Default data
        self.default_symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'DOT/USDT', 'LINK/USDT']
        self.risk_presets = [0.5, 1.0, 1.5, 2.0]
        self.rr_ratios = [1.0, 1.5, 2.0, 2.5, 3.0]
        self.atr_multipliers = [0.5, 1.0, 1.5, 2.0, 2.5]
        
        # Control variables
        self.setup_variables()
        
        # Create interface
        self.create_interface()
        
        # Variable to save last calculation
        self.last_calculation = None
        
    def setup_styles(self):
        """Configure styles for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', foreground='#1e90ff', background='#0b0f14', 
                       font=('Arial', 16, 'bold'))
        style.configure('Heading.TLabel', foreground='#1e90ff', background='#0b0f14', 
                       font=('Arial', 12, 'bold'))
        style.configure('Custom.TLabel', foreground='white', background='#0b0f14')
        style.configure('Custom.TEntry', fieldbackground='#1a1a1a', foreground='white')
        style.configure('Custom.TCombobox', fieldbackground='#1a1a1a', foreground='white')
        style.configure('Custom.TButton', background='#1e90ff', foreground='white')
        
    def setup_variables(self):
        """Configure Tkinter variables"""
        self.balance_var = tk.StringVar(value="1000")
        self.risk_var = tk.StringVar(value="1.0")
        self.risk_custom_var = tk.StringVar()
        self.symbol_var = tk.StringVar(value="BTC/USDT")
        self.exchange_var = tk.StringVar(value="binance")
        self.direction_var = tk.StringVar(value="Long")
        self.entry_mode_var = tk.StringVar(value="market")
        self.entry_price_var = tk.StringVar()
        self.sl_mode_var = tk.StringVar(value="atr")
        self.atr_mult_var = tk.StringVar(value="1.5")
        self.sl_distance_var = tk.StringVar()
        self.sl_unit_var = tk.StringVar(value="dollar")
        self.rr_ratio_var = tk.StringVar(value="2.0")
        self.leverage_var = tk.StringVar(value="1")
        self.current_price_var = tk.StringVar(value="--")
        self.current_atr_var = tk.StringVar(value="--")
        
    def create_interface(self):
        """Create the main interface"""
        # Main frame
        main_frame = tk.Frame(self.root, bg='#0b0f14')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Split into two columns
        left_frame = tk.Frame(main_frame, bg='#0b0f14', relief=tk.RAISED, bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        
        right_frame = tk.Frame(main_frame, bg='#0b0f14', relief=tk.RAISED, bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Create left controls
        self.create_left_panel(left_frame)
        
        # Create results panel
        self.create_right_panel(right_frame)
        
    def create_left_panel(self, parent):
        """Create left panel with controls"""
        # Title
        title = ttk.Label(parent, text="💼 TRADING CALCULATOR", style='Title.TLabel')
        title.pack(pady=10)
        
        # Separator
        sep1 = ttk.Separator(parent, orient='horizontal')
        sep1.pack(fill=tk.X, pady=5)
        
        # Balance and Risk
        self.create_balance_section(parent)
        
        # Asset
        self.create_asset_section(parent)
        
        # Direction
        self.create_direction_section(parent)
        
        # Entry price
        self.create_entry_section(parent)
        
        # Stop Loss
        self.create_sl_section(parent)
        
        # Risk:Reward and Leverage
        self.create_rr_section(parent)
        
        # Calculate button
        calc_btn = tk.Button(parent, text="📊 CALCULATE", 
                           command=self.calculate_trade,
                           bg='#1e90ff', fg='white', font=('Arial', 12, 'bold'),
                           width=25, height=2)
        calc_btn.pack(pady=20)
        
    def create_balance_section(self, parent):
        """Create balance and risk section"""
        frame = tk.LabelFrame(parent, text="Account Balance & Risk", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Balance
        tk.Label(frame, text="Account Balance (USD):", fg='white', bg='#0b0f14').pack(anchor='w')
        balance_entry = tk.Entry(frame, textvariable=self.balance_var, bg='#1a1a1a', fg='white')
        balance_entry.pack(fill=tk.X, pady=2)
        
        # Risk
        tk.Label(frame, text="Risk Percentage:", fg='white', bg='#0b0f14').pack(anchor='w', pady=(10,0))
        
        risk_frame = tk.Frame(frame, bg='#0b0f14')
        risk_frame.pack(fill=tk.X, pady=2)
        
        for risk in self.risk_presets:
            rb = tk.Radiobutton(risk_frame, text=f"{risk}%", variable=self.risk_var, 
                              value=str(risk), fg='white', bg='#0b0f14', 
                              selectcolor='#1a1a1a')
            rb.pack(side=tk.LEFT)
            
        # Custom risk
        custom_frame = tk.Frame(frame, bg='#0b0f14')
        custom_frame.pack(fill=tk.X, pady=2)
        tk.Label(custom_frame, text="Custom (%):", fg='white', bg='#0b0f14').pack(side=tk.LEFT)
        custom_entry = tk.Entry(custom_frame, textvariable=self.risk_custom_var, 
                              bg='#1a1a1a', fg='white', width=10)
        custom_entry.pack(side=tk.LEFT, padx=5)
        
    def create_asset_section(self, parent):
        """Create asset selection section"""
        frame = tk.LabelFrame(parent, text="Trading Asset", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        asset_frame = tk.Frame(frame, bg='#0b0f14')
        asset_frame.pack(fill=tk.X, pady=2)
        
        # Symbol
        tk.Label(asset_frame, text="Symbol:", fg='white', bg='#0b0f14').pack(side=tk.LEFT)
        symbol_combo = ttk.Combobox(asset_frame, textvariable=self.symbol_var, 
                                  values=self.default_symbols, width=12)
        symbol_combo.pack(side=tk.LEFT, padx=5)
        
        # Exchange
        tk.Label(asset_frame, text="Exchange:", fg='white', bg='#0b0f14').pack(side=tk.LEFT, padx=(10,0))
        exchange_combo = ttk.Combobox(asset_frame, textvariable=self.exchange_var, 
                                    values=['binance', 'coinbase', 'kraken'], width=10)
        exchange_combo.pack(side=tk.LEFT, padx=5)
        
    def create_direction_section(self, parent):
        """Create trade direction section"""
        frame = tk.LabelFrame(parent, text="Trade Direction", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        dir_frame = tk.Frame(frame, bg='#0b0f14')
        dir_frame.pack(fill=tk.X, pady=2)
        
        long_rb = tk.Radiobutton(dir_frame, text="Long (Buy)", variable=self.direction_var, 
                               value="Long", fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        long_rb.pack(side=tk.LEFT)
        
        short_rb = tk.Radiobutton(dir_frame, text="Short (Sell)", variable=self.direction_var, 
                                value="Short", fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        short_rb.pack(side=tk.LEFT, padx=20)
        
    def create_entry_section(self, parent):
        """Create entry price section"""
        frame = tk.LabelFrame(parent, text="Entry Price", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Market price
        market_frame = tk.Frame(frame, bg='#0b0f14')
        market_frame.pack(fill=tk.X, pady=2)
        
        market_rb = tk.Radiobutton(market_frame, text="Use market price", 
                                 variable=self.entry_mode_var, value="market",
                                 fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        market_rb.pack(side=tk.LEFT)
        
        get_price_btn = tk.Button(market_frame, text="🔄 Fetch Price", 
                                command=self.get_current_price,
                                bg='#1e90ff', fg='white')
        get_price_btn.pack(side=tk.RIGHT)
        
        # Manual price
        manual_frame = tk.Frame(frame, bg='#0b0f14')
        manual_frame.pack(fill=tk.X, pady=2)
        
        manual_rb = tk.Radiobutton(manual_frame, text="Manual entry", 
                                 variable=self.entry_mode_var, value="manual",
                                 fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        manual_rb.pack(side=tk.LEFT)
        
        manual_entry = tk.Entry(manual_frame, textvariable=self.entry_price_var, 
                              bg='#1a1a1a', fg='white', width=15)
        manual_entry.pack(side=tk.RIGHT)
        
        # Current price display
        current_frame = tk.Frame(frame, bg='#0b0f14')
        current_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(current_frame, text="Current Price:", fg='white', bg='#0b0f14').pack(side=tk.LEFT)
        current_label = tk.Label(current_frame, textvariable=self.current_price_var, 
                                fg='#1e90ff', bg='#0b0f14')
        current_label.pack(side=tk.RIGHT)
        
    def create_sl_section(self, parent):
        """Create stop loss section"""
        frame = tk.LabelFrame(parent, text="Stop Loss Configuration", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        # ATR mode
        atr_frame = tk.Frame(frame, bg='#0b0f14')
        atr_frame.pack(fill=tk.X, pady=2)
        
        atr_rb = tk.Radiobutton(atr_frame, text="Auto (ATR-based)", 
                              variable=self.sl_mode_var, value="atr",
                              fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        atr_rb.pack(side=tk.LEFT)
        
        tk.Label(atr_frame, text="ATR Multiplier:", fg='white', bg='#0b0f14').pack(side=tk.LEFT, padx=(10,0))
        atr_combo = ttk.Combobox(atr_frame, textvariable=self.atr_mult_var, 
                               values=self.atr_multipliers, width=8)
        atr_combo.pack(side=tk.RIGHT)
        
        # Manual mode
        manual_frame = tk.Frame(frame, bg='#0b0f14')
        manual_frame.pack(fill=tk.X, pady=2)
        
        manual_rb = tk.Radiobutton(manual_frame, text="Manual distance", 
                                 variable=self.sl_mode_var, value="manual",
                                 fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        manual_rb.pack(side=tk.LEFT)
        
        manual_entry = tk.Entry(manual_frame, textvariable=self.sl_distance_var, 
                              bg='#1a1a1a', fg='white', width=10)
        manual_entry.pack(side=tk.RIGHT, padx=5)
        
        percent_rb = tk.Radiobutton(manual_frame, text="Percent (%)", variable=self.sl_unit_var, 
                                  value="percent", fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        percent_rb.pack(side=tk.RIGHT)
        
        dollar_rb = tk.Radiobutton(manual_frame, text="Dollars ($)", variable=self.sl_unit_var, 
                                 value="dollar", fg='white', bg='#0b0f14', selectcolor='#1a1a1a')
        dollar_rb.pack(side=tk.RIGHT)
        
        # Current ATR display
        atr_current_frame = tk.Frame(frame, bg='#0b0f14')
        atr_current_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(atr_current_frame, text="Current ATR:", fg='white', bg='#0b0f14').pack(side=tk.LEFT)
        atr_label = tk.Label(atr_current_frame, textvariable=self.current_atr_var, 
                           fg='#1e90ff', bg='#0b0f14')
        atr_label.pack(side=tk.RIGHT)
        
    def create_rr_section(self, parent):
        """Create Risk:Reward and Leverage section"""
        frame = tk.LabelFrame(parent, text="Risk:Reward & Leverage", fg='#1e90ff', bg='#0b0f14')
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        rr_frame = tk.Frame(frame, bg='#0b0f14')
        rr_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(rr_frame, text="Risk:Reward Ratio:", fg='white', bg='#0b0f14').pack(side=tk.LEFT)
        rr_combo = ttk.Combobox(rr_frame, textvariable=self.rr_ratio_var, 
                              values=self.rr_ratios, width=8)
        rr_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(rr_frame, text="Leverage:", fg='white', bg='#0b0f14').pack(side=tk.LEFT, padx=(10,0))
        leverage_entry = tk.Entry(rr_frame, textvariable=self.leverage_var, 
                                bg='#1a1a1a', fg='white', width=8)
        leverage_entry.pack(side=tk.RIGHT)
        
    def create_right_panel(self, parent):
        """Create right panel with results"""
        # Title
        title = ttk.Label(parent, text="📈 CALCULATION RESULTS", style='Title.TLabel')
        title.pack(pady=10)
        
        # Separator
        sep = ttk.Separator(parent, orient='horizontal')
        sep.pack(fill=tk.X, pady=5)
        
        # Results text area
        self.results_text = tk.Text(parent, bg='#1a1a1a', fg='white', 
                                   font=('Consolas', 10), wrap=tk.WORD,
                                   height=25, width=50)
        self.results_text.pack(fill=tk.BOTH, expand=True, pady=5, padx=5)
        
        # Scrollbar for results
        scrollbar = tk.Scrollbar(self.results_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.results_text.yview)
        
        # Initial instruction text
        initial_text = """Press CALCULATE to see your trade results...

📊 Features:
• Real-time price fetching
• ATR-based stop loss calculation
• Position sizing based on risk
• Risk:Reward optimization

⚠️ IMPORTANT DISCLAIMER:
This tool is for educational purposes only.
I am not a financial advisor.
Always verify calculations before trading.
Use at your own risk."""
        
        self.results_text.insert(tk.END, initial_text)
        self.results_text.config(state=tk.DISABLED)
        
        # Action buttons
        btn_frame = tk.Frame(parent, bg='#0b0f14')
        btn_frame.pack(fill=tk.X, pady=5, padx=5)
        
        copy_sltp_btn = tk.Button(btn_frame, text="📋 Copy SL/TP", 
                                command=self.copy_sltp,
                                bg='#1e90ff', fg='white')
        copy_sltp_btn.pack(side=tk.LEFT, padx=2)
        
        copy_order_btn = tk.Button(btn_frame, text="📋 Copy Order", 
                                 command=self.copy_order,
                                 bg='#1e90ff', fg='white')
        copy_order_btn.pack(side=tk.LEFT, padx=2)
        
        export_btn = tk.Button(btn_frame, text="💾 Export CSV", 
                             command=self.export_csv,
                             bg='#1e90ff', fg='white')
        export_btn.pack(side=tk.LEFT, padx=2)
        
    def get_current_price(self):
        """Fetch current market price"""
        def fetch_price():
            try:
                symbol = self.symbol_var.get().strip()
                exchange = self.exchange_var.get()
                
                if not symbol:
                    self.current_price_var.set('Error: Empty symbol')
                    return
                    
                self.current_price_var.set('Fetching...')
                
                # Fetch price from exchange
                price = self.price_fetcher.get_market_price(symbol, exchange)
                
                if price and validate_price_data(price, symbol):
                    self.current_price = price
                    self.current_price_var.set(f'${price:,.2f}')
                    
                    # Also fetch ATR if in auto mode
                    if self.sl_mode_var.get() == 'atr':
                        self.get_atr_data(symbol, exchange)
                else:
                    self.current_price_var.set('Error: Not available')
                    
            except Exception as e:
                self.current_price_var.set(f'Error: {str(e)[:20]}...')
        
        # Execute in separate thread to avoid blocking UI
        threading.Thread(target=fetch_price, daemon=True).start()
        
    def get_atr_data(self, symbol, exchange):
        """Fetch ATR data for the symbol"""
        try:
            df = self.price_fetcher.get_ohlcv_data(symbol, '1h', 500, exchange)
            if df is not None:
                atr = self.price_fetcher.calculate_atr(df, 14)
                if atr:
                    self.current_atr = atr
                    self.current_atr_var.set(f'${atr:.2f}')
                else:
                    self.current_atr_var.set('Not available')
            else:
                self.current_atr_var.set('Error fetching data')
        except Exception as e:
            self.current_atr_var.set('Error')
            
    def calculate_trade(self):
        """Calculate complete trade setup"""
        try:
            # Validate inputs
            if not self.validate_inputs():
                return
                
            # Extract values
            account_balance = float(self.balance_var.get())
            risk_percent = self.get_risk_percent()
            symbol = self.symbol_var.get().strip()
            direction = Direction.LONG if self.direction_var.get() == "Long" else Direction.SHORT
            leverage = float(self.leverage_var.get()) if self.leverage_var.get() else 1.0
            rr_ratio = float(self.rr_ratio_var.get())
            
            # Entry price
            if self.entry_mode_var.get() == "market":
                if self.current_price is None:
                    messagebox.showerror("Error", "Please fetch market price first")
                    return
                entry_price = self.current_price
            else:
                entry_price = float(self.entry_price_var.get())
                
            # Calculate stop loss
            if self.sl_mode_var.get() == "atr":
                if self.current_atr is None:
                    messagebox.showerror("Error", "ATR not available. Use manual mode or fetch price first")
                    return
                atr_mult = float(self.atr_mult_var.get())
                stop_price = self.calculator.calculate_stop_loss_atr(
                    entry_price, self.current_atr, atr_mult, direction)
            else:
                distance = float(self.sl_distance_var.get())
                is_percent = self.sl_unit_var.get() == "percent"
                stop_price = self.calculator.calculate_stop_loss_manual(
                    entry_price, distance, direction, is_percent)
                    
            # Validate trade setup
            valid, error = self.calculator.validate_trade_setup(entry_price, stop_price, direction)
            if not valid:
                messagebox.showerror("Invalid Setup", error)
                return
                
            # Calculate position
            dollar_risk = self.calculator.calculate_dollar_risk(account_balance, risk_percent)
            risk_per_unit = self.calculator.calculate_risk_per_unit(entry_price, stop_price)
            
            if risk_per_unit < 0.01:
                messagebox.showerror("Error", "Stop loss distance too small (< $0.01)")
                return
                
            position_size = self.calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
            position_size = self.calculator.round_position_size(position_size, 6)
            
            # Calculate take profit
            tp_price = self.calculator.calculate_take_profit(entry_price, risk_per_unit, rr_ratio, direction)
            
            # Round prices to tick size
            tick_size = get_tick_size(symbol, entry_price)
            stop_price = round_to_tick_size(stop_price, tick_size)
            tp_price = round_to_tick_size(tp_price, tick_size)
            
            # Calculate potential profit/loss
            potential_profit = self.calculator.calculate_potential_profit(
                position_size, entry_price, tp_price, direction)
            max_loss = self.calculator.calculate_max_loss(
                position_size, entry_price, stop_price, direction)
                
            # Display results
            self.display_results(symbol, direction, entry_price, stop_price, tp_price,
                               position_size, dollar_risk, potential_profit, max_loss, leverage)
                               
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid data: {str(e)}")
        except Exception as e:
            messagebox.showerror("Calculation Error", f"Unexpected error: {str(e)}")
            
    def validate_inputs(self):
        """Validate all user inputs"""
        try:
            balance = float(self.balance_var.get())
            if balance <= 0:
                messagebox.showerror("Validation Error", "Account balance must be greater than 0")
                return False
                
            risk = self.get_risk_percent()
            if risk <= 0 or risk > 50:
                messagebox.showerror("Validation Error", "Risk percentage must be between 0.1% and 50%")
                return False
                
            symbol = self.symbol_var.get().strip()
            if not symbol:
                messagebox.showerror("Validation Error", "Please select a trading symbol")
                return False
                
            if self.entry_mode_var.get() == "manual":
                try:
                    price = float(self.entry_price_var.get())
                    if price <= 0:
                        messagebox.showerror("Validation Error", "Entry price must be greater than 0")
                        return False
                except:
                    messagebox.showerror("Validation Error", "Invalid entry price format")
                    return False
                    
            if self.sl_mode_var.get() == "manual":
                try:
                    distance = float(self.sl_distance_var.get())
                    if distance <= 0:
                        messagebox.showerror("Validation Error", "Stop loss distance must be greater than 0")
                        return False
                except:
                    messagebox.showerror("Validation Error", "Invalid stop loss distance format")
                    return False
                    
            try:
                leverage = float(self.leverage_var.get()) if self.leverage_var.get() else 1.0
                if leverage <= 0 or leverage > 100:
                    messagebox.showerror("Validation Error", "Leverage must be between 1 and 100")
                    return False
            except:
                messagebox.showerror("Validation Error", "Invalid leverage format")
                return False
                
            return True
            
        except Exception as e:
            messagebox.showerror("Validation Error", f"Validation error: {str(e)}")
            return False
            
    def get_risk_percent(self):
        """Get the selected risk percentage"""
        if self.risk_custom_var.get().strip():
            return float(self.risk_custom_var.get())
        else:
            return float(self.risk_var.get())
            
    def display_results(self, symbol, direction, entry, sl, tp, size, risk, profit, loss, leverage):
        """Display calculation results in the text area"""
        base_unit = symbol.split('/')[0] if '/' in symbol else symbol
        rr_actual = profit / loss if loss > 0 else 0
        
        results_text = f"""
🎯 CALCULATION COMPLETED - {datetime.now().strftime('%H:%M:%S')}
{'='*55}

📊 TRADE SETUP:
   Symbol: {symbol}
   Direction: {direction.value}
   Leverage: {leverage}x
   SL Mode: {'ATR-based' if self.sl_mode_var.get() == 'atr' else 'Manual'}

💰 PRICE LEVELS:
   Entry Price: ${entry:,.2f}
   Stop Loss: ${sl:,.2f}
   Take Profit: ${tp:,.2f}
   
📏 DISTANCES:
   SL Distance: ${abs(entry - sl):,.2f} ({abs(entry - sl)/entry*100:.2f}%)
   TP Distance: ${abs(tp - entry):,.2f} ({abs(tp - entry)/entry*100:.2f}%)

💼 POSITION DETAILS:
   Position Size: {size:.6f} {base_unit}
   Position Value: ${size * entry:,.2f}
   
⚖️ RISK & REWARD:
   Dollar Risk: ${risk:.2f}
   Potential Profit: ${profit:.2f}
   Actual R:R Ratio: 1:{rr_actual:.2f}
   
📈 PERFORMANCE METRICS:
   ROI Potential: {(profit/risk)*100:.1f}%
   Risk % of Balance: {(risk/(float(self.balance_var.get())))*100:.2f}%
   Win/Loss Ratio: {profit/loss:.2f}:1

💡 TRADING INSTRUCTIONS:
   1. Set entry order at ${entry:,.2f}
   2. Set stop loss at ${sl:,.2f}
   3. Set take profit at ${tp:,.2f}
   4. Position size: {size:.6f} {base_unit}

⚠️ Always verify prices before placing orders!
"""
        
        # Update text area
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, results_text)
        self.results_text.config(state=tk.DISABLED)
        
        # Save last calculation for copying
        self.last_calculation = {
            'sl_tp_text': f"SL: ${sl:.2f} | TP: ${tp:.2f}",
            'order_text': f"{direction.value.upper()} {size:.6f} {base_unit} @ ${entry:.2f}\nSL: ${sl:.2f} | TP: ${tp:.2f}",
            'trade_data': {
                'symbol': symbol,
                'direction': direction.value,
                'entry_price': entry,
                'stop_loss': sl,
                'take_profit': tp,
                'position_size': size,
                'dollar_risk': risk,
                'potential_profit': profit,
                'leverage': leverage,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
        
    def copy_sltp(self):
        """Copy Stop Loss and Take Profit to clipboard"""
        if self.last_calculation:
            try:
                self.root.clipboard_clear()
                self.root.clipboard_append(self.last_calculation['sl_tp_text'])
                messagebox.showinfo("Success", "SL/TP copied to clipboard!")
            except Exception as e:
                messagebox.showerror("Error", f"Error copying to clipboard: {str(e)}")
        else:
            messagebox.showerror("Error", "No calculations to copy")
            
    def copy_order(self):
        """Copy complete order to clipboard"""
        if self.last_calculation:
            try:
                self.root.clipboard_clear()
                self.root.clipboard_append(self.last_calculation['order_text'])
                messagebox.showinfo("Success", "Order details copied to clipboard!")
            except Exception as e:
                messagebox.showerror("Error", f"Error copying to clipboard: {str(e)}")
        else:
            messagebox.showerror("Error", "No calculations to copy")
            
    def export_csv(self):
        """Export calculation to CSV file"""
        if not self.last_calculation:
            messagebox.showerror("Error", "No data to export")
            return
            
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialname=f"trading_calculation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = list(self.last_calculation['trade_data'].keys())
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerow(self.last_calculation['trade_data'])
                    
                messagebox.showinfo("Export Successful", f"Data exported to: {filename}")
                
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting data: {str(e)}")
            
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    """Main application entry point"""
    try:
        app = TradingCalculatorApp()
        app.run()
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        input("Press Enter to close...")


if __name__ == '__main__':
    main()