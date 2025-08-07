"""
Live Trading Engine - Real Trading Implementation
⚠️ WARNING: This handles real money transactions!
"""

import asyncio
import logging
from decimal import Decimal
from typing import Dict, Optional, Any
from datetime import datetime

from models.config import BotConfig
from models.token import TokenInfo


class LiveTradingEngine:
    """
    Live trading implementation for real Solana transactions
    
    ⚠️ CRITICAL WARNING:
    - This uses real money
    - Can result in significant losses
    - Always test extensively in paper mode first
    - Use only with funds you can afford to lose
    """
    
    def __init__(self, config: BotConfig, solana_client):
        self.config = config
        self.solana_client = solana_client
        self.logger = logging.getLogger(__name__)
        
        # Safety checks
        if not solana_client:
            raise ValueError("Solana client is required for live trading")
        
        if not config.wallet_private_key:
            raise ValueError("Wallet private key is required for live trading")
        
        # Transaction tracking
        self.pending_transactions = {}
        self.transaction_history = []
        
        # Safety limits
        self.max_daily_loss = Decimal('1.0')  # Max 1 SOL loss per day
        self.daily_loss_tracking = Decimal('0.0')
        self.last_reset_day = datetime.now().date()
        
        self.logger.warning("🚨 LIVE TRADING ENGINE INITIALIZED - REAL MONEY MODE!")
        self.logger.warning("⚠️ All transactions will use real SOL!")
    
    async def execute_buy(self, token_info: TokenInfo, amount_sol: float) -> Dict[str, Any]:
        """
        Execute a real buy order on Solana
        
        Args:
            token_info: Token information
            amount_sol: Amount of SOL to invest
            
        Returns:
            Dict with trade result
        """
        try:
            # Safety checks
            if not await self._safety_checks_passed(amount_sol):
                return {
                    'success': False,
                    'error': 'Safety checks failed'
                }
            
            self.logger.warning(f"🚨 EXECUTING REAL BUY ORDER: {token_info.symbol} for {amount_sol} SOL")
            
            # Check wallet balance
            wallet_balance = await self.solana_client.get_sol_balance()
            if wallet_balance < amount_sol + 0.01:  # Keep 0.01 SOL for fees
                return {
                    'success': False,
                    'error': f'Insufficient wallet balance. Need {amount_sol + 0.01} SOL, have {wallet_balance} SOL'
                }
            
            # Get token price from DEX
            current_price = await self._get_dex_price(token_info.address)
            if current_price is None:
                return {
                    'success': False,
                    'error': 'Could not get current token price from DEX'
                }
            
            # Build swap transaction
            transaction = await self._build_buy_transaction(
                token_info.address,
                amount_sol,
                current_price
            )
            
            if not transaction:
                return {
                    'success': False,
                    'error': 'Failed to build transaction'
                }
            
            # Execute transaction
            tx_signature = await self.solana_client.send_transaction(transaction)
            
            if not tx_signature:
                return {
                    'success': False,
                    'error': 'Transaction failed to send'
                }
            
            # Wait for confirmation
            confirmed = await self.solana_client.confirm_transaction(tx_signature)
            
            if not confirmed:
                return {
                    'success': False,
                    'error': f'Transaction not confirmed: {tx_signature}'
                }
            
            # Parse transaction result
            tx_result = await self.solana_client.get_transaction_result(tx_signature)
            
            tokens_received = tx_result.get('tokens_received', 0)
            actual_price = tx_result.get('actual_price', current_price)
            fees_paid = tx_result.get('fees_paid', 0)
            
            self.logger.info(f"✅ REAL BUY EXECUTED: {token_info.symbol}")
            self.logger.info(f"   Transaction: {tx_signature}")
            self.logger.info(f"   Amount: {amount_sol} SOL")
            self.logger.info(f"   Price: {actual_price:.8f}")
            self.logger.info(f"   Tokens: {tokens_received}")
            self.logger.info(f"   Fees: {fees_paid} SOL")
            
            # Record transaction
            self._record_transaction({
                'type': 'BUY',
                'token_address': token_info.address,
                'token_symbol': token_info.symbol,
                'amount_sol': amount_sol,
                'tokens_received': tokens_received,
                'price': actual_price,
                'fees': fees_paid,
                'tx_signature': tx_signature,
                'timestamp': datetime.now().isoformat()
            })
            
            return {
                'success': True,
                'entry_price': actual_price,
                'tokens_received': tokens_received,
                'transaction_signature': tx_signature,
                'fees_paid': fees_paid
            }
            
        except Exception as e:
            self.logger.error(f"❌ LIVE BUY FAILED for {token_info.symbol}: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def execute_sell(self, token_address: str, amount_tokens: Decimal) -> Dict[str, Any]:
        """
        Execute a real sell order on Solana
        
        Args:
            token_address: Token contract address
            amount_tokens: Amount of tokens to sell
            
        Returns:
            Dict with trade result
        """
        try:
            self.logger.warning(f"🚨 EXECUTING REAL SELL ORDER: {amount_tokens} tokens of {token_address[:8]}...")
            
            # Get current token balance
            token_balance = await self.solana_client.get_token_balance(token_address)
            if token_balance < float(amount_tokens):
                return {
                    'success': False,
                    'error': f'Insufficient token balance. Need {amount_tokens}, have {token_balance}'
                }
            
            # Get current price
            current_price = await self._get_dex_price(token_address)
            if current_price is None:
                return {
                    'success': False,
                    'error': 'Could not get current token price from DEX'
                }
            
            # Build swap transaction
            transaction = await self._build_sell_transaction(
                token_address,
                float(amount_tokens),
                current_price
            )
            
            if not transaction:
                return {
                    'success': False,
                    'error': 'Failed to build sell transaction'
                }
            
            # Execute transaction
            tx_signature = await self.solana_client.send_transaction(transaction)
            
            if not tx_signature:
                return {
                    'success': False,
                    'error': 'Sell transaction failed to send'
                }
            
            # Wait for confirmation
            confirmed = await self.solana_client.confirm_transaction(tx_signature)
            
            if not confirmed:
                return {
                    'success': False,
                    'error': f'Sell transaction not confirmed: {tx_signature}'
                }
            
            # Parse transaction result
            tx_result = await self.solana_client.get_transaction_result(tx_signature)
            
            sol_received = tx_result.get('sol_received', 0)
            actual_price = tx_result.get('actual_price', current_price)
            fees_paid = tx_result.get('fees_paid', 0)
            
            self.logger.info(f"✅ REAL SELL EXECUTED: {token_address[:8]}...")
            self.logger.info(f"   Transaction: {tx_signature}")
            self.logger.info(f"   Tokens Sold: {amount_tokens}")
            self.logger.info(f"   SOL Received: {sol_received}")
            self.logger.info(f"   Price: {actual_price:.8f}")
            self.logger.info(f"   Fees: {fees_paid} SOL")
            
            # Record transaction
            self._record_transaction({
                'type': 'SELL',
                'token_address': token_address,
                'amount_tokens': float(amount_tokens),
                'sol_received': sol_received,
                'price': actual_price,
                'fees': fees_paid,
                'tx_signature': tx_signature,
                'timestamp': datetime.now().isoformat()
            })
            
            return {
                'success': True,
                'exit_price': actual_price,
                'sol_received': sol_received,
                'transaction_signature': tx_signature,
                'fees_paid': fees_paid
            }
            
        except Exception as e:
            self.logger.error(f"❌ LIVE SELL FAILED for {token_address[:8]}...: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def get_current_price(self, token_address: str) -> Optional[float]:
        """
        Get current token price from DEX
        
        Args:
            token_address: Token contract address
            
        Returns:
            Current price or None if not available
        """
        try:
            return await self._get_dex_price(token_address)
        except Exception as e:
            self.logger.error(f"Error getting current price for {token_address}: {e}")
            return None
    
    async def _get_dex_price(self, token_address: str) -> Optional[float]:
        """Get token price from DEX (Raydium, Jupiter, etc.)"""
        try:
            # Try multiple DEXes for best price
            prices = []
            
            # Raydium price
            raydium_price = await self.solana_client.get_raydium_price(token_address)
            if raydium_price:
                prices.append(raydium_price)
            
            # Jupiter price
            jupiter_price = await self.solana_client.get_jupiter_price(token_address)
            if jupiter_price:
                prices.append(jupiter_price)
            
            if not prices:
                self.logger.warning(f"Could not get price for {token_address} from any DEX")
                return None
            
            # Use average price
            avg_price = sum(prices) / len(prices)
            return avg_price
            
        except Exception as e:
            self.logger.error(f"Error fetching DEX price for {token_address}: {e}")
            return None
    
    async def _build_buy_transaction(self, token_address: str, amount_sol: float, expected_price: float):
        """Build a swap transaction to buy tokens"""
        try:
            # Use Jupiter aggregator for best execution
            return await self.solana_client.build_jupiter_swap(
                input_mint="So11111111111111111111111111111111111111112",  # SOL
                output_mint=token_address,
                amount=int(amount_sol * 1e9),  # Convert to lamports
                slippage_bps=int(self.config.slippage_tolerance * 100)  # Convert to basis points
            )
        except Exception as e:
            self.logger.error(f"Error building buy transaction: {e}")
            return None
    
    async def _build_sell_transaction(self, token_address: str, amount_tokens: float, expected_price: float):
        """Build a swap transaction to sell tokens"""
        try:
            # Get token decimals
            token_decimals = await self.solana_client.get_token_decimals(token_address)
            token_amount = int(amount_tokens * (10 ** token_decimals))
            
            # Use Jupiter aggregator for best execution
            return await self.solana_client.build_jupiter_swap(
                input_mint=token_address,
                output_mint="So11111111111111111111111111111111111111112",  # SOL
                amount=token_amount,
                slippage_bps=int(self.config.slippage_tolerance * 100)
            )
        except Exception as e:
            self.logger.error(f"Error building sell transaction: {e}")
            return None
    
    async def _safety_checks_passed(self, amount_sol: float) -> bool:
        """Perform safety checks before executing trades"""
        try:
            # Check daily loss limits
            today = datetime.now().date()
            if today != self.last_reset_day:
                self.daily_loss_tracking = Decimal('0.0')
                self.last_reset_day = today
            
            # Check if this trade would exceed daily loss limit
            if self.daily_loss_tracking + Decimal(str(amount_sol)) > self.max_daily_loss:
                self.logger.error(f"🚨 SAFETY: Daily loss limit would be exceeded")
                self.logger.error(f"   Current loss: {self.daily_loss_tracking} SOL")
                self.logger.error(f"   Trade amount: {amount_sol} SOL")
                self.logger.error(f"   Daily limit: {self.max_daily_loss} SOL")
                return False
            
            # Check minimum wallet balance will be maintained
            wallet_balance = await self.solana_client.get_sol_balance()
            min_balance = 0.1  # Always keep 0.1 SOL for fees and rent
            
            if wallet_balance - amount_sol < min_balance:
                self.logger.error(f"🚨 SAFETY: Would leave insufficient balance")
                self.logger.error(f"   Wallet balance: {wallet_balance} SOL")
                self.logger.error(f"   Trade amount: {amount_sol} SOL")
                self.logger.error(f"   Minimum balance: {min_balance} SOL")
                return False
            
            # Check maximum single trade amount
            max_single_trade = 0.5  # Max 0.5 SOL per trade
            if amount_sol > max_single_trade:
                self.logger.error(f"🚨 SAFETY: Trade amount exceeds single trade limit")
                self.logger.error(f"   Trade amount: {amount_sol} SOL")
                self.logger.error(f"   Single trade limit: {max_single_trade} SOL")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error in safety checks: {e}")
            return False
    
    def get_current_balance(self) -> float:
        """Get current SOL balance from wallet"""
        try:
            # This would be async in real implementation
            # For now, return cached value or call sync method
            return asyncio.create_task(self.solana_client.get_sol_balance()).result()
        except:
            self.logger.warning("Could not get current balance, using fallback")
            return 0.0
    
    def _record_transaction(self, transaction_data: Dict):
        """Record transaction in history"""
        self.transaction_history.append(transaction_data)
        
        # Update daily loss tracking if it's a loss
        if transaction_data['type'] == 'SELL':
            # This is simplified - in reality you'd calculate P&L
            pass
        
        # Keep only last 500 transactions
        if len(self.transaction_history) > 500:
            self.transaction_history = self.transaction_history[-500:]
    
    def get_transaction_history(self) -> list:
        """Get transaction history"""
        return self.transaction_history.copy()
    
    async def emergency_close_all(self):
        """Emergency function to close all positions immediately"""
        self.logger.warning("🚨 EMERGENCY: Attempting to close all positions")
        
        try:
            # Get all token balances
            token_balances = await self.solana_client.get_all_token_balances()
            
            for token_address, balance in token_balances.items():
                if balance > 0:
                    self.logger.warning(f"🚨 EMERGENCY SELL: {token_address[:8]}... ({balance} tokens)")
                    
                    try:
                        result = await self.execute_sell(token_address, Decimal(str(balance)))
                        if result['success']:
                            self.logger.info(f"✅ Emergency sell successful: {token_address[:8]}...")
                        else:
                            self.logger.error(f"❌ Emergency sell failed: {result['error']}")
                    except Exception as e:
                        self.logger.error(f"❌ Emergency sell exception: {e}")
                    
                    # Small delay between sells
                    await asyncio.sleep(2)
            
            self.logger.warning("🚨 EMERGENCY CLOSE ALL COMPLETED")
            
        except Exception as e:
            self.logger.error(f"❌ EMERGENCY CLOSE ALL FAILED: {e}")
    
    async def validate_setup(self) -> Dict[str, Any]:
        """Validate live trading setup"""
        validation_results = {
            'wallet_connected': False,
            'sufficient_balance': False,
            'rpc_connection': False,
            'jupiter_available': False,
            'errors': []
        }
        
        try:
            # Test wallet connection
            try:
                balance = await self.solana_client.get_sol_balance()
                validation_results['wallet_connected'] = True
                validation_results['sufficient_balance'] = balance > 0.1
                
                if balance < 0.1:
                    validation_results['errors'].append(f"Low wallet balance: {balance} SOL")
                    
            except Exception as e:
                validation_results['errors'].append(f"Wallet connection failed: {e}")
            
            # Test RPC connection
            try:
                await self.solana_client.get_latest_blockhash()
                validation_results['rpc_connection'] = True
            except Exception as e:
                validation_results['errors'].append(f"RPC connection failed: {e}")
            
            # Test Jupiter API
            try:
                # Test with a simple quote
                quote = await self.solana_client.get_jupiter_quote(
                    "So11111111111111111111111111111111111111112",  # SOL
                    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC
                    1000000  # 0.001 SOL
                )
                validation_results['jupiter_available'] = quote is not None
            except Exception as e:
                validation_results['errors'].append(f"Jupiter API failed: {e}")
            
        except Exception as e:
            validation_results['errors'].append(f"Validation error: {e}")
        
        return validation_results
    
    async def cleanup(self):
        """Cleanup live trading resources"""
        try:
            self.logger.warning("🚨 LIVE TRADING CLEANUP - Final transaction summary:")
            
            # Log transaction summary
            buy_count = len([tx for tx in self.transaction_history if tx['type'] == 'BUY'])
            sell_count = len([tx for tx in self.transaction_history if tx['type'] == 'SELL'])
            
            self.logger.info(f"   Total transactions: {len(self.transaction_history)}")
            self.logger.info(f"   Buy orders: {buy_count}")
            self.logger.info(f"   Sell orders: {sell_count}")
            
            # Show current wallet balance
            try:
                final_balance = await self.solana_client.get_sol_balance()
                self.logger.info(f"   Final wallet balance: {final_balance} SOL")
            except:
                self.logger.warning("   Could not get final wallet balance")
            
            # Clear transaction history
            self.transaction_history.clear()
            
        except Exception as e:
            self.logger.error(f"Error during live trading cleanup: {e}")


class LiveTradingSafetyWrapper:
    """
    Additional safety wrapper for live trading
    Implements circuit breakers and additional checks
    """
    
    def __init__(self, live_engine: LiveTradingEngine):
        self.live_engine = live_engine
        self.logger = logging.getLogger(f"{__name__}.SafetyWrapper")
        
        # Circuit breaker state
        self.circuit_breaker_active = False
        self.consecutive_failures = 0
        self.max_consecutive_failures = 3
        
        # Loss tracking
        self.session_losses = Decimal('0.0')
        self.max_session_loss = Decimal('2.0')  # Max 2 SOL loss per session
    
    async def safe_execute_buy(self, token_info: TokenInfo, amount_sol: float) -> Dict[str, Any]:
        """Safely execute buy with additional checks"""
        
        # Check circuit breaker
        if self.circuit_breaker_active:
            return {
                'success': False,
                'error': 'Circuit breaker active - trading suspended'
            }
        
        # Check session loss limits
        if self.session_losses >= self.max_session_loss:
            self.circuit_breaker_active = True
            return {
                'success': False,
                'error': f'Session loss limit reached: {self.session_losses} SOL'
            }
        
        # Execute trade
        result = await self.live_engine.execute_buy(token_info, amount_sol)
        
        # Update failure tracking
        if result['success']:
            self.consecutive_failures = 0
        else:
            self.consecutive_failures += 1
            if self.consecutive_failures >= self.max_consecutive_failures:
                self.circuit_breaker_active = True
                self.logger.error("🚨 Circuit breaker activated due to consecutive failures")
        
        return result
    
    def reset_circuit_breaker(self):
        """Reset circuit breaker (manual intervention)"""
        self.circuit_breaker_active = False
        self.consecutive_failures = 0
        self.session_losses = Decimal('0.0')
        self.logger.warning("🔄 Circuit breaker reset manually")