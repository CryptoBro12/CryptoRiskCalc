"""
English Version - Trading Position Calculations
Mathematical formulas for trading risk management
All text and variable names translated to English
"""

from enum import Enum
from typing import Union, Tuple, Optional


class Direction(Enum):
    """Trading direction enumeration"""
    LONG = "LONG"  # Buy position
    SHORT = "SHORT"  # Sell position


class PositionCalculator:
    """
    Calculator for trading positions with stop loss and take profit
    All calculations in English with comprehensive documentation
    """
    
    def __init__(self):
        """Initialize calculator with default values"""
        self.min_position_size = 1e-8  # Minimum position size (8 decimals)
        self.max_position_size = 1e6   # Maximum position size
        
    def calculate_dollar_risk(self, account_balance: float, risk_percentage: float) -> float:
        """
        Calculate the dollar amount to risk based on account size
        
        Args:
            account_balance: Total account balance in dollars
            risk_percentage: Percentage of account to risk (1-5 recommended)
            
        Returns:
            Dollar amount to risk
            
        Example:
            Balance: $1000, Risk: 2% = $20 dollar risk
        """
        if account_balance <= 0:
            raise ValueError("Account balance must be positive")
        if not 0 < risk_percentage <= 100:
            raise ValueError("Risk percentage must be between 0 and 100")
            
        return account_balance * (risk_percentage / 100)
    
    def calculate_stop_loss_manual(self, entry_price: float, stop_distance: float, 
                                 direction: Direction, is_percentage: bool = True) -> float:
        """
        Calculate stop loss price manually (user-defined distance)
        
        Args:
            entry_price: Entry price for the trade
            stop_distance: Distance to stop loss ($ or %)
            direction: LONG or SHORT position
            is_percentage: True if stop_distance is %, False if absolute $
            
        Returns:
            Stop loss price
            
        Example:
            LONG @ $100, 2% stop = SL @ $98
            SHORT @ $100, 2% stop = SL @ $102
        """
        if entry_price <= 0:
            raise ValueError("Entry price must be positive")
        if stop_distance <= 0:
            raise ValueError("Stop distance must be positive")
            
        if is_percentage:
            # Convert percentage to absolute distance
            distance = entry_price * (stop_distance / 100)
        else:
            distance = stop_distance
            
        if direction == Direction.LONG:
            return entry_price - distance  # Stop below entry for LONG
        else:  # SHORT
            return entry_price + distance  # Stop above entry for SHORT
    
    def calculate_stop_loss_atr(self, entry_price: float, atr_value: float,
                              atr_multiplier: float, direction: Direction) -> float:
        """
        Calculate stop loss using ATR (Average True Range) method
        More adaptive to market volatility than fixed percentages
        
        Args:
            entry_price: Entry price for the trade
            atr_value: Current ATR value (14-period recommended)
            atr_multiplier: Multiplier for ATR (0.5-2.0 typical range)
            direction: LONG or SHORT position
            
        Returns:
            Stop loss price based on ATR
            
        Example:
            LONG @ $100, ATR=$5, mult=1.5 = SL @ $92.5
            SHORT @ $100, ATR=$5, mult=1.5 = SL @ $107.5
        """
        if entry_price <= 0:
            raise ValueError("Entry price must be positive")
        if atr_value <= 0:
            raise ValueError("ATR value must be positive")
        if atr_multiplier <= 0:
            raise ValueError("ATR multiplier must be positive")
            
        atr_distance = atr_value * atr_multiplier
        
        if direction == Direction.LONG:
            return entry_price - atr_distance
        else:  # SHORT
            return entry_price + atr_distance
    
    def calculate_risk_per_unit(self, entry_price: float, stop_price: float) -> float:
        """
        Calculate risk per unit (stop loss distance)
        This is how much you lose per unit if stopped out
        
        Args:
            entry_price: Entry price
            stop_price: Stop loss price
            
        Returns:
            Risk per unit (absolute distance)
            
        Example:
            Entry: $100, SL: $95 = $5 risk per unit
        """
        if entry_price <= 0 or stop_price <= 0:
            raise ValueError("Prices must be positive")
            
        return abs(entry_price - stop_price)
    
    def calculate_position_size(self, dollar_risk: float, risk_per_unit: float, 
                              leverage: float = 1.0) -> float:
        """
        Calculate position size based on risk management
        Position Size = Dollar Risk / Risk Per Unit * Leverage
        
        Args:
            dollar_risk: Amount willing to lose in dollars
            risk_per_unit: Risk per unit from stop loss distance
            leverage: Leverage multiplier (1.0 for spot trading)
            
        Returns:
            Position size in base currency units
            
        Example:
            $20 risk, $5 per unit, 1x leverage = 4 units
            $20 risk, $5 per unit, 10x leverage = 40 units
        """
        if dollar_risk <= 0:
            raise ValueError("Dollar risk must be positive")
        if risk_per_unit <= 0:
            raise ValueError("Risk per unit must be positive")
        if leverage <= 0:
            raise ValueError("Leverage must be positive")
            
        base_size = dollar_risk / risk_per_unit
        leveraged_size = base_size * leverage
        
        # Apply limits
        if leveraged_size < self.min_position_size:
            return self.min_position_size
        if leveraged_size > self.max_position_size:
            return self.max_position_size
            
        return leveraged_size
    
    def calculate_take_profit(self, entry_price: float, risk_per_unit: float,
                            reward_ratio: float, direction: Direction) -> float:
        """
        Calculate take profit based on risk-reward ratio
        TP Distance = Risk Distance * Reward Ratio
        
        Args:
            entry_price: Entry price
            risk_per_unit: Stop loss distance
            reward_ratio: Reward multiplier (2.0 = 2:1 ratio)
            direction: LONG or SHORT position
            
        Returns:
            Take profit price
            
        Example:
            LONG @ $100, Risk: $5, RR: 2:1 = TP @ $110
            SHORT @ $100, Risk: $5, RR: 2:1 = TP @ $90
        """
        if entry_price <= 0:
            raise ValueError("Entry price must be positive")
        if risk_per_unit <= 0:
            raise ValueError("Risk per unit must be positive")
        if reward_ratio <= 0:
            raise ValueError("Reward ratio must be positive")
            
        tp_distance = risk_per_unit * reward_ratio
        
        if direction == Direction.LONG:
            return entry_price + tp_distance  # TP above entry for LONG
        else:  # SHORT
            return entry_price - tp_distance  # TP below entry for SHORT
    
    def calculate_potential_profit(self, position_size: float, entry_price: float,
                                 tp_price: float, direction: Direction) -> float:
        """
        Calculate potential profit if take profit is hit
        
        Args:
            position_size: Size of position
            entry_price: Entry price
            tp_price: Take profit price
            direction: LONG or SHORT position
            
        Returns:
            Potential profit in dollars
        """
        if position_size <= 0:
            raise ValueError("Position size must be positive")
        if entry_price <= 0 or tp_price <= 0:
            raise ValueError("Prices must be positive")
            
        if direction == Direction.LONG:
            profit_per_unit = tp_price - entry_price
        else:  # SHORT
            profit_per_unit = entry_price - tp_price
            
        return position_size * max(0, profit_per_unit)
    
    def calculate_max_loss(self, position_size: float, entry_price: float,
                          stop_price: float, direction: Direction) -> float:
        """
        Calculate maximum loss if stop loss is hit
        
        Args:
            position_size: Size of position
            entry_price: Entry price
            stop_price: Stop loss price
            direction: LONG or SHORT position
            
        Returns:
            Maximum loss in dollars
        """
        if position_size <= 0:
            raise ValueError("Position size must be positive")
        if entry_price <= 0 or stop_price <= 0:
            raise ValueError("Prices must be positive")
            
        if direction == Direction.LONG:
            loss_per_unit = entry_price - stop_price
        else:  # SHORT
            loss_per_unit = stop_price - entry_price
            
        return position_size * max(0, loss_per_unit)
    
    def validate_trade_setup(self, entry_price: float, stop_price: float,
                           direction: Direction) -> Tuple[bool, str]:
        """
        Validate that trade setup makes logical sense
        
        Args:
            entry_price: Entry price
            stop_price: Stop loss price
            direction: Trade direction
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if entry_price <= 0 or stop_price <= 0:
            return False, "Prices must be positive"
            
        if direction == Direction.LONG:
            if stop_price >= entry_price:
                return False, "For LONG: Stop loss must be below entry price"
        else:  # SHORT
            if stop_price <= entry_price:
                return False, "For SHORT: Stop loss must be above entry price"
                
        # Check if stop is too close (less than 0.1%)
        distance_percent = abs(entry_price - stop_price) / entry_price * 100
        if distance_percent < 0.1:
            return False, f"Stop loss too close: {distance_percent:.3f}% (minimum 0.1%)"
            
        # Check if stop is too far (more than 20%)
        if distance_percent > 20:
            return False, f"Stop loss too far: {distance_percent:.1f}% (maximum 20%)"
            
        return True, "Valid setup"
    
    def round_position_size(self, position_size: float, decimal_places: int = 6) -> float:
        """
        Round position size to appropriate decimal places
        
        Args:
            position_size: Raw position size
            decimal_places: Number of decimal places
            
        Returns:
            Rounded position size
        """
        if decimal_places < 0:
            decimal_places = 0
        elif decimal_places > 12:
            decimal_places = 12
            
        return round(position_size, decimal_places)
    
    def calculate_margin_required(self, position_size: float, entry_price: float,
                                leverage: float) -> float:
        """
        Calculate margin required for leveraged position
        
        Args:
            position_size: Size of position
            entry_price: Entry price
            leverage: Leverage ratio
            
        Returns:
            Margin required in dollars
        """
        if position_size <= 0:
            raise ValueError("Position size must be positive")
        if entry_price <= 0:
            raise ValueError("Entry price must be positive")
        if leverage <= 0:
            raise ValueError("Leverage must be positive")
            
        notional_value = position_size * entry_price
        return notional_value / leverage
    
    def calculate_liquidation_price(self, entry_price: float, leverage: float,
                                  direction: Direction, margin_ratio: float = 0.8) -> float:
        """
        Estimate liquidation price for leveraged position
        
        Args:
            entry_price: Entry price
            leverage: Leverage ratio
            direction: LONG or SHORT position
            margin_ratio: Maintenance margin ratio (default 80%)
            
        Returns:
            Estimated liquidation price
        """
        if entry_price <= 0:
            raise ValueError("Entry price must be positive")
        if leverage <= 0:
            raise ValueError("Leverage must be positive")
        if not 0 < margin_ratio <= 1:
            raise ValueError("Margin ratio must be between 0 and 1")
            
        # Simplified liquidation calculation
        price_change_percent = margin_ratio / leverage
        
        if direction == Direction.LONG:
            return entry_price * (1 - price_change_percent)
        else:  # SHORT
            return entry_price * (1 + price_change_percent)


# Convenience functions for quick calculations
def quick_position_size(balance: float, risk_percent: float, entry: float,
                       stop: float, leverage: float = 1.0) -> dict:
    """
    Quick calculation of position size with all details
    
    Args:
        balance: Account balance
        risk_percent: Risk percentage
        entry: Entry price
        stop: Stop loss price
        leverage: Leverage (default 1.0)
        
    Returns:
        Dictionary with all calculation results
    """
    calc = PositionCalculator()
    
    # Determine direction
    direction = Direction.LONG if stop < entry else Direction.SHORT
    
    # Calculate all values
    dollar_risk = calc.calculate_dollar_risk(balance, risk_percent)
    risk_per_unit = calc.calculate_risk_per_unit(entry, stop)
    position_size = calc.calculate_position_size(dollar_risk, risk_per_unit, leverage)
    
    return {
        'direction': direction.value,
        'dollar_risk': dollar_risk,
        'risk_per_unit': risk_per_unit,
        'position_size': position_size,
        'position_value': position_size * entry,
        'margin_required': calc.calculate_margin_required(position_size, entry, leverage) if leverage > 1 else None
    }


def quick_risk_reward(entry: float, stop: float, target: float) -> dict:
    """
    Quick risk-reward analysis
    
    Args:
        entry: Entry price
        stop: Stop loss price
        target: Take profit price
        
    Returns:
        Dictionary with risk-reward analysis
    """
    risk = abs(entry - stop)
    reward = abs(target - entry)
    
    if risk == 0:
        ratio = 0
    else:
        ratio = reward / risk
    
    return {
        'risk_amount': risk,
        'reward_amount': reward,
        'risk_reward_ratio': ratio,
        'is_favorable': ratio >= 1.5  # Generally want at least 1.5:1
    }


if __name__ == '__main__':
    # Example usage with English interface
    print("🚀 TRADING CALCULATOR - ENGLISH VERSION")
    print("=" * 45)
    
    # Quick example
    result = quick_position_size(
        balance=1000,
        risk_percent=2,
        entry=50000,
        stop=48000,
        leverage=1
    )
    
    print("📊 EXAMPLE CALCULATION:")
    print(f"   Direction: {result['direction']}")
    print(f"   Dollar Risk: ${result['dollar_risk']:.2f}")
    print(f"   Risk Per Unit: ${result['risk_per_unit']:.2f}")
    print(f"   Position Size: {result['position_size']:.6f}")
    print(f"   Position Value: ${result['position_value']:.2f}")
    
    # Risk-reward example
    rr = quick_risk_reward(50000, 48000, 54000)
    print(f"\n📈 RISK-REWARD ANALYSIS:")
    print(f"   Risk: ${rr['risk_amount']:.2f}")
    print(f"   Reward: ${rr['reward_amount']:.2f}")
    print(f"   Ratio: 1:{rr['risk_reward_ratio']:.2f}")
    print(f"   Favorable: {'✅' if rr['is_favorable'] else '❌'}")