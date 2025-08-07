"""
Paper Trading Engine - Simulated Trading Implementation
Safe trading simulation without real money risk
"""

import asyncio
import logging
import random
import time
from decimal import Decimal
from typing import Dict, Optional, Any
from datetime import datetime

from models.config import BotConfig
from models.token import TokenInfo


class PaperTradingEngine:
    """
    Paper trading implementation that simulates real trading
    
    Features:
    - Simulated price movements
    - Realistic slippage simulation
    - Balance tracking
    - Transaction history
    """
    
    def __init__(self, config: BotConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Paper trading state
        self.balance_sol = Decimal(str(config.paper_trading_balance))
        self.initial_balance = Decimal(str(config.paper_trading_balance))
        
        # Token price simulation
        self.token_prices: Dict[str, float] = {}
        self.token_entry_times: Dict[str, float] = {}
        
        # Transaction costs simulation
        self.transaction_fee = Decimal('0.000005')  # ~0.000005 SOL per transaction
        
        self.logger.info(f"📄 Paper Trading Engine initialized with {self.balance_sol} SOL")
    
    async def execute_buy(self, token_info: TokenInfo, amount_sol: float) -> Dict[str, Any]:
        """
        Simulate buying a token
        
        Args:
            token_info: Token information
            amount_sol: Amount of SOL to invest
            
        Returns:
            Dict with trade result
        """
        try:
            amount_sol_decimal = Decimal(str(amount_sol))
            
            # Check if we have enough balance
            total_cost = amount_sol_decimal + self.transaction_fee
            if self.balance_sol < total_cost:
                return {
                    'success': False,
                    'error': f'Insufficient balance. Need {total_cost} SOL, have {self.balance_sol} SOL'
                }
            
            # Simulate entry price (use current market price or random if not available)
            entry_price = self._get_simulated_entry_price(token_info)
            
            # Simulate slippage (negative impact on buy)
            slippage_factor = self._simulate_slippage('buy')
            actual_entry_price = entry_price * slippage_factor
            
            # Calculate tokens received
            tokens_received = float(amount_sol_decimal) / actual_entry_price
            
            # Update balance
            self.balance_sol -= total_cost
            
            # Store token info for price simulation
            self.token_prices[token_info.address] = actual_entry_price
            self.token_entry_times[token_info.address] = time.time()
            
            self.logger.info(f"📄 Paper Buy: {token_info.symbol}")
            self.logger.info(f"   Amount: {amount_sol} SOL")
            self.logger.info(f"   Entry Price: {actual_entry_price:.8f}")
            self.logger.info(f"   Tokens: {tokens_received:.2f}")
            self.logger.info(f"   Slippage: {(1-slippage_factor)*100:.2f}%")
            self.logger.info(f"   New Balance: {self.balance_sol:.4f} SOL")
            
            return {
                'success': True,
                'entry_price': actual_entry_price,
                'tokens_received': tokens_received,
                'slippage': (1-slippage_factor)*100,
                'transaction_fee': float(self.transaction_fee)
            }
            
        except Exception as e:
            self.logger.error(f"Error in paper buy execution: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def execute_sell(self, token_address: str, amount_tokens: Decimal) -> Dict[str, Any]:
        """
        Simulate selling a token
        
        Args:
            token_address: Token contract address
            amount_tokens: Amount of tokens to sell
            
        Returns:
            Dict with trade result
        """
        try:
            # Get current simulated price
            current_price = await self.get_current_price(token_address)
            if current_price is None:
                return {
                    'success': False,
                    'error': 'Could not get current price for token'
                }
            
            # Simulate slippage (negative impact on sell)
            slippage_factor = self._simulate_slippage('sell')
            actual_exit_price = current_price * slippage_factor
            
            # Calculate SOL received
            sol_received = float(amount_tokens) * actual_exit_price - float(self.transaction_fee)
            sol_received = max(0, sol_received)  # Can't be negative
            
            # Update balance
            self.balance_sol += Decimal(str(sol_received))
            
            self.logger.info(f"📄 Paper Sell: {token_address[:8]}...")
            self.logger.info(f"   Tokens: {amount_tokens}")
            self.logger.info(f"   Exit Price: {actual_exit_price:.8f}")
            self.logger.info(f"   SOL Received: {sol_received:.4f}")
            self.logger.info(f"   Slippage: {(1-slippage_factor)*100:.2f}%")
            self.logger.info(f"   New Balance: {self.balance_sol:.4f} SOL")
            
            return {
                'success': True,
                'exit_price': actual_exit_price,
                'sol_received': sol_received,
                'slippage': (1-slippage_factor)*100,
                'transaction_fee': float(self.transaction_fee)
            }
            
        except Exception as e:
            self.logger.error(f"Error in paper sell execution: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def get_current_price(self, token_address: str) -> Optional[float]:
        """
        Get current simulated price for a token
        
        Args:
            token_address: Token contract address
            
        Returns:
            Current price or None if not found
        """
        if token_address not in self.token_prices:
            return None
        
        entry_price = self.token_prices[token_address]
        entry_time = self.token_entry_times[token_address]
        
        # Simulate price movement based on time held and randomness
        time_held_minutes = (time.time() - entry_time) / 60
        
        # Realistic meme coin price simulation
        price_multiplier = self._simulate_price_movement(time_held_minutes)
        current_price = entry_price * price_multiplier
        
        return current_price
    
    def _get_simulated_entry_price(self, token_info: TokenInfo) -> float:
        """Generate a realistic entry price for a new token"""
        # Simulate typical meme coin entry prices (very small values)
        base_price = random.uniform(0.000001, 0.001)  # Between 0.000001 and 0.001
        
        # Add some variation based on token name/symbol
        seed = hash(token_info.address) % 1000
        variation = 1 + (seed - 500) / 10000  # ±5% variation
        
        return base_price * variation
    
    def _simulate_slippage(self, trade_type: str) -> float:
        """
        Simulate realistic slippage
        
        Args:
            trade_type: 'buy' or 'sell'
            
        Returns:
            Slippage factor (1.0 = no slippage, <1.0 = negative slippage)
        """
        # Base slippage from config
        base_slippage = self.config.slippage_tolerance / 100
        
        # Add random component (realistic market conditions)  
        random_slippage = random.uniform(0, base_slippage * 0.5)
        
        # Total slippage is typically worse than expected
        total_slippage = base_slippage + random_slippage
        
        # Slippage is always negative for the trader
        return 1.0 - total_slippage
    
    def _simulate_price_movement(self, time_held_minutes: float) -> float:
        """
        Simulate realistic meme coin price movement
        
        Args:
            time_held_minutes: How long the token has been held
            
        Returns:
            Price multiplier (1.0 = no change)
        """
        # Meme coins are highly volatile with these characteristics:
        # - High chance of quick pumps/dumps
        # - Generally trend downward over time
        # - Occasional massive pumps
        # - Most lose value quickly
        
        # Time decay factor (meme coins often lose value over time)
        time_decay = 1.0 - (time_held_minutes * 0.001)  # 0.1% decay per minute
        time_decay = max(0.1, time_decay)  # Don't go below 10% of original
        
        # Random volatility component
        volatility = random.gauss(0, 0.15)  # 15% standard deviation
        
        # Occasional pumps (5% chance of big pump)
        if random.random() < 0.05:
            pump_factor = random.uniform(2.0, 10.0)  # 2x to 10x pump
            self.logger.debug(f"📈 Simulated pump: {pump_factor:.1f}x")
            return pump_factor
        
        # Occasional dumps (10% chance of big dump)
        if random.random() < 0.10:
            dump_factor = random.uniform(0.1, 0.5)  # 50% to 90% dump
            self.logger.debug(f"📉 Simulated dump: {(1-dump_factor)*100:.0f}%")
            return dump_factor
        
        # Normal movement with time decay
        movement_factor = 1.0 + volatility
        final_multiplier = movement_factor * time_decay
        
        # Ensure minimum value
        return max(0.01, final_multiplier)  # Can't go below 1% of original
    
    def get_current_balance(self) -> float:
        """Get current SOL balance"""
        return float(self.balance_sol)
    
    def get_total_pnl(self) -> float:
        """Get total P&L since start"""
        return float(self.balance_sol - self.initial_balance)
    
    def get_balance_percentage(self) -> float:
        """Get balance as percentage of initial"""
        return float(self.balance_sol / self.initial_balance * 100)
    
    def reset_balance(self):
        """Reset balance to initial amount"""
        old_balance = self.balance_sol
        self.balance_sol = self.initial_balance
        self.token_prices.clear()
        self.token_entry_times.clear()
        
        self.logger.info(f"📄 Paper trading balance reset: {old_balance} → {self.balance_sol} SOL")
    
    def add_balance(self, amount_sol: float):
        """Add SOL to paper trading balance"""
        self.balance_sol += Decimal(str(amount_sol))
        self.logger.info(f"📄 Added {amount_sol} SOL to paper balance. New balance: {self.balance_sol} SOL")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get detailed paper trading statistics"""
        total_pnl = self.get_total_pnl()
        balance_percentage = self.get_balance_percentage()
        
        return {
            'initial_balance_sol': float(self.initial_balance),
            'current_balance_sol': float(self.balance_sol),
            'total_pnl_sol': total_pnl,
            'total_pnl_percentage': balance_percentage - 100,
            'tokens_tracked': len(self.token_prices),
            'transaction_fee_sol': float(self.transaction_fee),
            'is_profitable': total_pnl > 0
        }
    
    async def cleanup(self):
        """Cleanup paper trading resources"""
        try:
            # Log final statistics
            stats = self.get_statistics()
            
            self.logger.info("📄 PAPER TRADING SESSION SUMMARY:")
            self.logger.info(f"   Initial Balance: {stats['initial_balance_sol']:.4f} SOL")
            self.logger.info(f"   Final Balance: {stats['current_balance_sol']:.4f} SOL")
            self.logger.info(f"   Total P&L: {stats['total_pnl_sol']:+.4f} SOL ({stats['total_pnl_percentage']:+.1f}%)")
            self.logger.info(f"   Tokens Tracked: {stats['tokens_tracked']}")
            self.logger.info(f"   Profitable: {'✅ Yes' if stats['is_profitable'] else '❌ No'}")
            
            # Clear state
            self.token_prices.clear()
            self.token_entry_times.clear()
            
        except Exception as e:
            self.logger.error(f"Error during paper trading cleanup: {e}")


class MockPriceOracle:
    """Mock price oracle for testing paper trading without real market data"""
    
    def __init__(self):
        self.prices = {}
        self.base_prices = {}
        self.logger = logging.getLogger(__name__)
    
    def set_token_price(self, token_address: str, price: float):
        """Set a specific price for a token"""
        self.prices[token_address] = price
        if token_address not in self.base_prices:
            self.base_prices[token_address] = price
    
    def get_token_price(self, token_address: str) -> Optional[float]:
        """Get current price for a token"""
        if token_address not in self.prices:
            return None
        
        # Simulate some price movement
        base_price = self.base_prices[token_address]
        current_price = self.prices[token_address]
        
        # Add small random movement (±5%)
        movement = random.uniform(-0.05, 0.05)
        new_price = current_price * (1 + movement)
        
        # Don't let price go too far from base
        max_multiplier = 5.0
        min_multiplier = 0.1
        
        if new_price > base_price * max_multiplier:
            new_price = base_price * max_multiplier
        elif new_price < base_price * min_multiplier:
            new_price = base_price * min_multiplier
        
        self.prices[token_address] = new_price
        return new_price
    
    def simulate_pump(self, token_address: str, multiplier: float = 2.0):
        """Simulate a price pump"""
        if token_address in self.prices:
            old_price = self.prices[token_address]
            self.prices[token_address] *= multiplier
            self.logger.info(f"📈 Simulated pump: {old_price:.8f} → {self.prices[token_address]:.8f} ({multiplier}x)")
    
    def simulate_dump(self, token_address: str, factor: float = 0.5):
        """Simulate a price dump"""
        if token_address in self.prices:
            old_price = self.prices[token_address]
            self.prices[token_address] *= factor
            self.logger.info(f"📉 Simulated dump: {old_price:.8f} → {self.prices[token_address]:.8f} ({factor}x)")# Leeg voorbeeldbestand
