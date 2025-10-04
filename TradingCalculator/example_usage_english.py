"""
Trading Calculator Usage Example
Demonstrates calculations with real data
"""

import sys
import os

# Add current directory to path for importing modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.pricing import PriceDataFetcher, validate_price_data, get_tick_size, round_to_tick_size
from utils.math import PositionCalculator, Direction


def complete_calculation_example():
    """
    Complete example with requested data:
    Balance=1000, risk=1%, asset=BTC/USDT, entry use market price, 
    ATR=800, multiplier=0.5, leverage=1
    """
    print("🚀 TRADING CALCULATOR - USAGE EXAMPLE")
    print("=" * 50)
    
    # Initialize calculators
    calculator = PositionCalculator()
    price_fetcher = PriceDataFetcher()
    
    # Example parameters
    account_balance = 1000.0
    risk_percent = 1.0
    symbol = 'BTC/USDT'
    direction = Direction.LONG
    leverage = 1.0
    atr_value = 800.0  # Simulated ATR
    atr_multiplier = 0.5
    reward_ratio = 2.0
    
    print(f"📊 PARAMETERS:")
    print(f"   Account Balance: ${account_balance:,.2f}")
    print(f"   Risk Percentage: {risk_percent}%")
    print(f"   Trading Symbol: {symbol}")
    print(f"   Trade Direction: {direction.value}")
    print(f"   Leverage: {leverage}x")
    print(f"   ATR Value: ${atr_value:.2f}")
    print(f"   ATR Multiplier: {atr_multiplier}")
    print(f"   Risk:Reward Ratio: 1:{reward_ratio}")
    print()
    
    # Step 1: Get market price (simulated for example)
    print("🔄 Fetching market price...")
    
    # In real app, this would come from API
    # market_price = price_fetcher.get_market_price(symbol, 'binance')
    # For example, using simulated price
    market_price = 117500.0  # Simulated BTC price
    
    if market_price and validate_price_data(market_price, symbol):
        entry_price = market_price
        print(f"✅ Price fetched: ${entry_price:,.2f}")
    else:
        print("❌ Error fetching price. Using simulated price.")
        entry_price = 117500.0
    
    print()
    
    # Step 2: Calculate dollar risk
    dollar_risk = calculator.calculate_dollar_risk(account_balance, risk_percent)
    print(f"💰 Dollar Risk: ${dollar_risk:.2f}")
    
    # Step 3: Calculate Stop Loss using ATR
    stop_price = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_multiplier, direction)
    print(f"🛑 Stop Loss (ATR): ${stop_price:,.2f}")
    
    # Step 4: Validate setup
    valid, message = calculator.validate_trade_setup(entry_price, stop_price, direction)
    if not valid:
        print(f"❌ Invalid setup: {message}")
        return
    
    print(f"✅ Setup is valid")
    
    # Step 5: Calculate risk per unit
    risk_per_unit = calculator.calculate_risk_per_unit(entry_price, stop_price)
    print(f"📏 SL Distance: ${risk_per_unit:.2f}")
    
    # Step 6: Calculate position size
    position_size = calculator.calculate_position_size(dollar_risk, risk_per_unit, leverage)
    position_size = calculator.round_position_size(position_size, 6)
    print(f"📊 Position Size: {position_size:.6f} BTC")
    
    # Step 7: Calculate Take Profit
    tp_price = calculator.calculate_take_profit(entry_price, risk_per_unit, reward_ratio, direction)
    print(f"🎯 Take Profit: ${tp_price:,.2f}")
    
    # Step 8: Round prices to tick size
    tick_size = get_tick_size(symbol, entry_price)
    stop_price_rounded = round_to_tick_size(stop_price, tick_size)
    tp_price_rounded = round_to_tick_size(tp_price, tick_size)
    
    print(f"🔧 Tick Size: ${tick_size}")
    print(f"🛑 SL Rounded: ${stop_price_rounded:,.2f}")
    print(f"🎯 TP Rounded: ${tp_price_rounded:,.2f}")
    
    # Step 9: Calculate potential profit/loss
    potential_profit = calculator.calculate_potential_profit(position_size, entry_price, tp_price_rounded, direction)
    max_loss = calculator.calculate_max_loss(position_size, entry_price, stop_price_rounded, direction)
    
    print()
    print("📈 FINAL SUMMARY:")
    print("=" * 30)
    print(f"   Entry Price: ${entry_price:,.2f}")
    print(f"   Stop Loss: ${stop_price_rounded:,.2f}")
    print(f"   Take Profit: ${tp_price_rounded:,.2f}")
    print(f"   Position Size: {position_size:.6f} BTC")
    print(f"   Position Value: ${position_size * entry_price:,.2f}")
    print(f"   Maximum Loss: ${max_loss:.2f}")
    print(f"   Potential Profit: ${potential_profit:.2f}")
    print(f"   R:R Ratio: 1:{potential_profit/max_loss:.2f}")
    print(f"   ROI: {(potential_profit/max_loss)*100:.1f}%")
    
    # Format for broker
    print()
    print("📋 COPY TO BROKER:")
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


def manual_vs_atr_comparison():
    """Compare manual vs ATR calculation"""
    print("\n\n🔍 COMPARISON: MANUAL vs ATR")
    print("=" * 40)
    
    calculator = PositionCalculator()
    
    # Common parameters
    entry_price = 117500.0
    direction = Direction.LONG
    
    # Method 1: Manual with percentage
    print("📊 MANUAL METHOD (1% of price):")
    stop_manual = calculator.calculate_stop_loss_manual(entry_price, 1.0, direction, True)
    distance_manual = abs(entry_price - stop_manual)
    print(f"   SL: ${stop_manual:,.2f}")
    print(f"   Distance: ${distance_manual:,.2f}")
    
    # Method 2: ATR
    print("\n📊 ATR METHOD (ATR=800, mult=0.5):")
    atr_value = 800.0
    atr_mult = 0.5
    stop_atr = calculator.calculate_stop_loss_atr(entry_price, atr_value, atr_mult, direction)
    distance_atr = abs(entry_price - stop_atr)
    print(f"   SL: ${stop_atr:,.2f}")
    print(f"   Distance: ${distance_atr:,.2f}")
    
    print(f"\n💡 DIFFERENCE:")
    diff = abs(distance_manual - distance_atr)
    more_risky = "Manual" if distance_manual > distance_atr else "ATR"
    print(f"   {more_risky} is ${diff:,.2f} more risky")
    
    # Impact on position size
    dollar_risk = 10.0
    size_manual = dollar_risk / distance_manual
    size_atr = dollar_risk / distance_atr
    
    print(f"\n📊 POSITION SIZE IMPACT:")
    print(f"   Manual: {size_manual:.6f} BTC")
    print(f"   ATR: {size_atr:.6f} BTC")
    print(f"   Difference: {abs(size_manual - size_atr):.6f} BTC")


def leverage_comparison():
    """Compare spot vs futures with leverage"""
    print("\n\n⚡ COMPARISON: SPOT vs FUTURES")
    print("=" * 40)
    
    calculator = PositionCalculator()
    
    # Parameters
    dollar_risk = 10.0
    risk_per_unit = 400.0
    
    # Spot (leverage = 1)
    size_spot = calculator.calculate_position_size(dollar_risk, risk_per_unit, 1.0)
    print(f"📊 SPOT TRADING (1x):")
    print(f"   Position Size: {size_spot:.6f} BTC")
    print(f"   Capital Required: ${size_spot * 117500:,.2f}")
    
    # Futures with leverage
    leverages = [5, 10, 20]
    for lev in leverages:
        size_futures = calculator.calculate_position_size(dollar_risk, risk_per_unit, lev)
        print(f"\n📊 FUTURES ({lev}x leverage):")
        print(f"   Position Size: {size_futures:.6f} BTC")
        print(f"   Capital Required: ${(size_futures * 117500) / lev:,.2f}")
        print(f"   ⚠️  Liquidation risk increased {lev}x")


if __name__ == '__main__':
    try:
        # Run main example
        result = complete_calculation_example()
        
        # Run comparisons
        manual_vs_atr_comparison()
        leverage_comparison()
        
        print("\n\n✅ Example completed successfully!")
        print("\n💡 IMPORTANT NOTES:")
        print("   • Always verify prices before trading")
        print("   • ATR provides more adaptive stops to volatility")
        print("   • Use smaller position sizes with high leverage")
        print("   • This is educational example only")
        
    except Exception as e:
        print(f"\n❌ Error running example: {e}")
        import traceback
        traceback.print_exc()