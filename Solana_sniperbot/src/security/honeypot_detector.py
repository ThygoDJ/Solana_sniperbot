"""
Honeypot Detector - Detects tokens that can't be sold
Critical security component to prevent buying tokens that trap funds
"""

import asyncio
import logging
from typing import Dict, Optional, Any, List
from dataclasses import dataclass
from decimal import Decimal

from models.token import TokenInfo


@dataclass
class HoneypotResult:
    """Results of honeypot analysis"""
    is_honeypot: bool
    honeypot_score: float  # 0-100, higher = more likely honeypot
    can_buy: bool
    can_sell: bool
    buy_tax: float
    sell_tax: float
    transfer_tax: float
    liquidity_locked: bool
    ownership_renounced: bool
    contract_verified: bool
    simulation_results: Dict[str, Any]
    warning_flags: List[str]
    confidence: float


class HoneypotDetector:
    """
    Advanced honeypot detection system
    
    Features:
    - Transaction simulation
    - Contract analysis
    - Multiple detection methods
    - Risk scoring
    """
    
    def __init__(self, solana_client=None):
        self.solana_client = solana_client
        self.logger = logging.getLogger(__name__)
        
        # Detection thresholds
        self.MAX_BUY_TAX = 10.0  # 10%
        self.MAX_SELL_TAX = 15.0  # 15%
        self.MAX_TRANSFER_TAX = 5.0  # 5%
        
        # Simulation parameters
        self.SIMULATION_AMOUNT = 0.001  # 0.001 SOL for testing
        
        self.logger.info("🛡️ Honeypot Detector initialized")
    
    async def analyze_token(self, token_info: TokenInfo) -> HoneypotResult:
        """
        Comprehensive honeypot analysis
        
        Args:
            token_info: Token to analyze
            
        Returns:
            HoneypotResult with analysis
        """
        try:
            self.logger.info(f"🔍 Analyzing honeypot risk: {token_info.symbol}")
            
            # Initialize result
            result = HoneypotResult(
                is_honeypot=False,
                honeypot_score=0.0,
                can_buy=True,
                can_sell=True,
                buy_tax=0.0,
                sell_tax=0.0,
                transfer_tax=0.0,
                liquidity_locked=False,
                ownership_renounced=False,
                contract_verified=False,
                simulation_results={},
                warning_flags=[],
                confidence=0.0
            )
            
            # Run all detection methods
            await self._run_simulation_test(token_info, result)
            await self._analyze_contract_code(token_info, result)
            await self._check_transaction_history(token_info, result)
            await self._analyze_liquidity(token_info, result)
            await self._check_ownership_status(token_info, result)
            
            # Calculate final score
            self._calculate_honeypot_score(result)
            
            # Log results
            self._log_results(token_info, result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error analyzing honeypot for {token_info.symbol}: {e}")
            
            # Return high-risk result on error
            return HoneypotResult(
                is_honeypot=True,
                honeypot_score=100.0,
                can_buy=False,
                can_sell=False,
                buy_tax=0.0,
                sell_tax=0.0,
                transfer_tax=0.0,
                liquidity_locked=False,
                ownership_renounced=False,
                contract_verified=False,
                simulation_results={'error': str(e)},
                warning_flags=['Analysis failed'],
                confidence=0.0
            )
    
    async def _run_simulation_test(self, token_info: TokenInfo, result: HoneypotResult):
        """Run buy/sell simulation to test if token can be traded"""
        try:
            self.logger.debug(f"Running simulation test for {token_info.symbol}")
            
            if not self.solana_client:
                result.warning_flags.append("No Solana client - simulation skipped")
                return
            
            # Simulate buy transaction
            buy_simulation = await self._simulate_buy(token_info)
            
            # Simulate sell transaction (only if buy succeeded)
            sell_simulation = None
            if buy_simulation.get('success', False):
                sell_simulation = await self._simulate_sell(token_info, buy_simulation.get('tokens_received', 0))
            
            # Store simulation results
            result.simulation_results = {
                'buy_simulation': buy_simulation,
                'sell_simulation': sell_simulation
            }
            
            # Analyze simulation results
            if not buy_simulation.get('success', False):
                result.can_buy = False
                result.warning_flags.append("Buy simulation failed")
            
            if sell_simulation and not sell_simulation.get('success', False):
                result.can_sell = False
                result.warning_flags.append("Sell simulation failed")
                result.is_honeypot = True
            
            # Extract tax information from simulations
            if buy_simulation.get('tax_percentage'):
                result.buy_tax = buy_simulation['tax_percentage']
                if result.buy_tax > self.MAX_BUY_TAX:
                    result.warning_flags.append(f"High buy tax: {result.buy_tax:.1f}%")
            
            if sell_simulation and sell_simulation.get('tax_percentage'):
                result.sell_tax = sell_simulation['tax_percentage']
                if result.sell_tax > self.MAX_SELL_TAX:
                    result.warning_flags.append(f"High sell tax: {result.sell_tax:.1f}%")
                    result.is_honeypot = True
            
        except Exception as e:
            self.logger.error(f"Error in simulation test: {e}")
            result.warning_flags.append(f"Simulation error: {str(e)}")
    
    async def _simulate_buy(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Simulate buying the token"""
        try:
            # Use dry-run transaction to simulate
            simulation_result = await self.solana_client.simulate_swap(
                input_mint="So11111111111111111111111111111111111111112",  # SOL
                output_mint=token_info.address,
                amount=int(self.SIMULATION_AMOUNT * 1e9),  # Convert to lamports
                simulate_only=True
            )
            
            if simulation_result:
                return {
                    'success': simulation_result.get('success', False),
                    'tokens_received': simulation_result.get('tokens_out', 0),
                    'tax_percentage': simulation_result.get('tax_percentage', 0),
                    'slippage': simulation_result.get('slippage', 0),
                    'gas_used': simulation_result.get('gas_used', 0)
                }
            else:
                return {'success': False, 'error': 'Simulation returned no data'}
                
        except Exception as e:
            self.logger.error(f"Buy simulation error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _simulate_sell(self, token_info: TokenInfo, token_amount: float) -> Dict[str, Any]:
        """Simulate selling the token"""
        try:
            if token_amount <= 0:
                return {'success': False, 'error': 'No tokens to sell'}
            
            # Get token decimals
            token_decimals = await self.solana_client.get_token_decimals(token_info.address)
            if token_decimals is None:
                token_decimals = 9  # Default fallback
            
            # Convert token amount to proper decimals
            token_amount_raw = int(token_amount * (10 ** token_decimals))
            
            # Simulate sell transaction
            simulation_result = await self.solana_client.simulate_swap(
                input_mint=token_info.address,
                output_mint="So11111111111111111111111111111111111111112",  # SOL
                amount=token_amount_raw,
                simulate_only=True
            )
            
            if simulation_result:
                return {
                    'success': simulation_result.get('success', False),
                    'sol_received': simulation_result.get('tokens_out', 0) / 1e9,  # Convert from lamports
                    'tax_percentage': simulation_result.get('tax_percentage', 0),
                    'slippage': simulation_result.get('slippage', 0),
                    'gas_used': simulation_result.get('gas_used', 0)
                }
            else:
                return {'success': False, 'error': 'Sell simulation returned no data'}
                
        except Exception as e:
            self.logger.error(f"Sell simulation error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _analyze_contract_code(self, token_info: TokenInfo, result: HoneypotResult):
        """Analyze the token contract code for honeypot patterns"""
        try:
            self.logger.debug(f"Analyzing contract code for {token_info.symbol}")
            
            if not self.solana_client:
                result.warning_flags.append("No Solana client - contract analysis skipped")
                return
            
            # Get contract account info
            account_info = await self.solana_client.get_account_info(token_info.address)
            
            if not account_info:
                result.warning_flags.append("Could not fetch contract info")
                return
            
            # Check if contract is verified
            if account_info.get('verified', False):
                result.contract_verified = True
            else:
                result.warning_flags.append("Contract not verified")
            
            # Analyze contract data
            contract_data = account_info.get('data', {})
            
            # Check for common honeypot patterns in Solana tokens
            await self._check_mint_authority(token_info, result, contract_data)
            await self._check_freeze_authority(token_info, result, contract_data)
            await self._check_supply_manipulation(token_info, result, contract_data)
            
        except Exception as e:
            self.logger.error(f"Error analyzing contract code: {e}")
            result.warning_flags.append(f"Contract analysis error: {str(e)}")
    
    async def _check_mint_authority(self, token_info: TokenInfo, result: HoneypotResult, contract_data: Dict):
        """Check mint authority status"""
        try:
            mint_info = await self.solana_client.get_mint_info(token_info.address)
            
            if mint_info:
                mint_authority = mint_info.get('mint_authority')
                
                if mint_authority is None:
                    # Mint authority disabled (good)
                    result.warning_flags.append("✅ Mint authority disabled")
                else:
                    # Mint authority exists (potential risk)
                    result.warning_flags.append("⚠️ Mint authority exists - tokens can be minted")
                    result.honeypot_score += 20
            
        except Exception as e:
            self.logger.error(f"Error checking mint authority: {e}")
    
    async def _check_freeze_authority(self, token_info: TokenInfo, result: HoneypotResult, contract_data: Dict):
        """Check freeze authority status"""
        try:
            mint_info = await self.solana_client.get_mint_info(token_info.address)
            
            if mint_info:
                freeze_authority = mint_info.get('freeze_authority')
                
                if freeze_authority is None:
                    # Freeze authority disabled (good)
                    result.warning_flags.append("✅ Freeze authority disabled")
                else:
                    # Freeze authority exists (major risk)
                    result.warning_flags.append("🚨 Freeze authority exists - accounts can be frozen!")
                    result.honeypot_score += 40
                    result.is_honeypot = True
            
        except Exception as e:
            self.logger.error(f"Error checking freeze authority: {e}")
    
    async def _check_supply_manipulation(self, token_info: TokenInfo, result: HoneypotResult, contract_data: Dict):
        """Check for supply manipulation patterns"""
        try:
            mint_info = await self.solana_client.get_mint_info(token_info.address)
            
            if mint_info:
                supply = mint_info.get('supply', 0)
                decimals = mint_info.get('decimals', 9)
                
                # Check for suspicious supply patterns
                actual_supply = supply / (10 ** decimals)
                
                # Extremely high supply (common in scam tokens)
                if actual_supply > 1e15:  # 1 quadrillion
                    result.warning_flags.append("⚠️ Extremely high token supply")
                    result.honeypot_score += 15
                
                # Extremely low supply (could indicate manipulation)
                if actual_supply < 1000:
                    result.warning_flags.append("⚠️ Very low token supply")
                    result.honeypot_score += 10
            
        except Exception as e:
            self.logger.error(f"Error checking supply manipulation: {e}")
    
    async def _check_transaction_history(self, token_info: TokenInfo, result: HoneypotResult):
        """Analyze transaction history for honeypot patterns"""
        try:
            self.logger.debug(f"Checking transaction history for {token_info.symbol}")
            
            if not self.solana_client:
                return
            
            # Get recent transactions
            recent_txs = await self.solana_client.get_token_transactions(
                token_info.address, 
                limit=50
            )
            
            if not recent_txs:
                result.warning_flags.append("No transaction history found")
                return
            
            # Analyze transaction patterns
            buy_count = 0
            sell_count = 0
            failed_sells = 0
            
            for tx in recent_txs:
                tx_type = tx.get('type')
                success = tx.get('success', True)
                
                if tx_type == 'buy':
                    buy_count += 1
                elif tx_type == 'sell':
                    sell_count += 1
                    if not success:
                        failed_sells += 1
            
            # Calculate ratios
            total_trades = buy_count + sell_count
            if total_trades > 0:
                sell_ratio = sell_count / total_trades
                fail_ratio = failed_sells / sell_count if sell_count > 0 else 0
                
                # Suspicious patterns
                if sell_ratio < 0.1:  # Less than 10% sells
                    result.warning_flags.append("⚠️ Very few sell transactions")
                    result.honeypot_score += 25
                
                if fail_ratio > 0.5:  # More than 50% failed sells
                    result.warning_flags.append("🚨 High rate of failed sell transactions")
                    result.honeypot_score += 35
                    result.is_honeypot = True
            
            # Check for whale activities
            await self._analyze_whale_activities(recent_txs, result)
            
        except Exception as e:
            self.logger.error(f"Error checking transaction history: {e}")
            result.warning_flags.append(f"Transaction analysis error: {str(e)}")
    
    async def _analyze_whale_activities(self, transactions: List[Dict], result: HoneypotResult):
        """Analyze whale trading activities"""
        try:
            large_transactions = []
            
            for tx in transactions:
                amount = tx.get('amount', 0)
                if amount > 1.0:  # Transactions > 1 SOL
                    large_transactions.append(tx)
            
            if len(large_transactions) > len(transactions) * 0.8:  # 80% large transactions
                result.warning_flags.append("⚠️ High concentration of large transactions")
                result.honeypot_score += 15
            
            # Check for dump patterns
            recent_large_sells = [tx for tx in large_transactions[-10:] if tx.get('type') == 'sell']
            if len(recent_large_sells) > 3:
                result.warning_flags.append("⚠️ Recent large sell activity detected")
                result.honeypot_score += 10
                
        except Exception as e:
            self.logger.error(f"Error analyzing whale activities: {e}")
    
    async def _analyze_liquidity(self, token_info: TokenInfo, result: HoneypotResult):
        """Analyze liquidity and LP locks"""
        try:
            self.logger.debug(f"Analyzing liquidity for {token_info.symbol}")
            
            if not self.solana_client:
                return
            
            # Get liquidity pool information
            liquidity_info = await self.solana_client.get_liquidity_info(token_info.address)
            
            if not liquidity_info:
                result.warning_flags.append("No liquidity information found")
                return
            
            # Check liquidity amount
            sol_liquidity = liquidity_info.get('sol_liquidity', 0)
            token_liquidity = liquidity_info.get('token_liquidity', 0)
            
            if sol_liquidity < 1.0:  # Less than 1 SOL liquidity
                result.warning_flags.append("⚠️ Very low liquidity")
                result.honeypot_score += 20
            
            # Check liquidity lock status
            lp_lock_info = liquidity_info.get('lp_lock')
            if lp_lock_info:
                if lp_lock_info.get('locked', False):
                    result.liquidity_locked = True
                    lock_duration = lp_lock_info.get('duration_days', 0)
                    
                    if lock_duration > 30:  # Locked for more than 30 days
                        result.warning_flags.append(f"✅ Liquidity locked for {lock_duration} days")
                    else:
                        result.warning_flags.append(f"⚠️ Short liquidity lock: {lock_duration} days")
                        result.honeypot_score += 10
                else:
                    result.warning_flags.append("🚨 Liquidity not locked")
                    result.honeypot_score += 30
            
            # Check for rug pull indicators
            await self._check_rug_pull_indicators(liquidity_info, result)
            
        except Exception as e:
            self.logger.error(f"Error analyzing liquidity: {e}")
            result.warning_flags.append(f"Liquidity analysis error: {str(e)}")
    
    async def _check_rug_pull_indicators(self, liquidity_info: Dict, result: HoneypotResult):
        """Check for rug pull indicators in liquidity"""
        try:
            # Check for recent liquidity removals
            recent_removals = liquidity_info.get('recent_removals', [])
            
            if recent_removals:
                total_removed = sum(removal.get('amount', 0) for removal in recent_removals)
                current_liquidity = liquidity_info.get('sol_liquidity', 0)
                
                if total_removed > current_liquidity * 0.5:  # More than 50% removed recently
                    result.warning_flags.append("🚨 Significant liquidity removed recently")
                    result.honeypot_score += 40
            
            # Check LP token distribution
            lp_holders = liquidity_info.get('lp_holders', [])
            if lp_holders:
                # Check if single holder owns majority of LP tokens
                top_holder_percentage = max(holder.get('percentage', 0) for holder in lp_holders)
                
                if top_holder_percentage > 80:
                    result.warning_flags.append("🚨 Single holder owns majority of LP tokens")
                    result.honeypot_score += 35
                    
        except Exception as e:
            self.logger.error(f"Error checking rug pull indicators: {e}")
    
    async def _check_ownership_status(self, token_info: TokenInfo, result: HoneypotResult):
        """Check token ownership and authority status"""
        try:
            self.logger.debug(f"Checking ownership status for {token_info.symbol}")
            
            if not self.solana_client:
                return
            
            # Get token metadata
            metadata = await self.solana_client.get_token_metadata(token_info.address)
            
            if metadata:
                # Check update authority
                update_authority = metadata.get('update_authority')
                
                if update_authority == "11111111111111111111111111111111":  # Burned/null address
                    result.ownership_renounced = True
                    result.warning_flags.append("✅ Update authority renounced")
                else:
                    result.warning_flags.append("⚠️ Update authority not renounced")
                    result.honeypot_score += 15
                
                # Check for mutable metadata
                if metadata.get('is_mutable', True):
                    result.warning_flags.append("⚠️ Metadata is mutable")
                    result.honeypot_score += 10
                else:
                    result.warning_flags.append("✅ Metadata is immutable")
            
        except Exception as e:
            self.logger.error(f"Error checking ownership status: {e}")
            result.warning_flags.append(f"Ownership check error: {str(e)}")
    
    def _calculate_honeypot_score(self, result: HoneypotResult):
        """Calculate final honeypot score"""
        try:
            # Base score already accumulated during analysis
            base_score = result.honeypot_score
            
            # Critical factors
            if not result.can_sell:
                base_score += 50  # Major red flag
            
            if not result.can_buy:
                base_score += 30  # Significant issue
            
            # Tax penalties
            if result.sell_tax > self.MAX_SELL_TAX:
                base_score += min(result.sell_tax - self.MAX_SELL_TAX, 30)
            
            if result.buy_tax > self.MAX_BUY_TAX:
                base_score += min(result.buy_tax - self.MAX_BUY_TAX, 20)
            
            # Security bonuses (reduce score)
            if result.ownership_renounced:
                base_score -= 10
            
            if result.liquidity_locked:
                base_score -= 15
            
            if result.contract_verified:
                base_score -= 5
            
            # Ensure score is within bounds
            result.honeypot_score = max(0, min(100, base_score))
            
            # Determine if it's a honeypot
            if result.honeypot_score >= 70:
                result.is_honeypot = True
            
            # Calculate confidence based on available data
            confidence_factors = 0
            max_factors = 6
            
            if result.simulation_results:
                confidence_factors += 2  # Simulation is most important
            if result.contract_verified:
                confidence_factors += 1
            if result.liquidity_locked is not None:
                confidence_factors += 1
            if result.ownership_renounced is not None:
                confidence_factors += 1
            if len(result.warning_flags) > 0:
                confidence_factors += 1
            
            result.confidence = confidence_factors / max_factors
            
        except Exception as e:
            self.logger.error(f"Error calculating honeypot score: {e}")
            result.honeypot_score = 100  # Max risk on error
            result.is_honeypot = True
            result.confidence = 0
    
    def _log_results(self, token_info: TokenInfo, result: HoneypotResult):
        """Log analysis results"""
        try:
            status_emoji = "🚨" if result.is_honeypot else "✅"
            
            self.logger.info(f"{status_emoji} HONEYPOT ANALYSIS: {token_info.symbol}")
            self.logger.info(f"   Score: {result.honeypot_score:.1f}/100")
            self.logger.info(f"   Is Honeypot: {result.is_honeypot}")
            self.logger.info(f"   Can Buy: {result.can_buy}")
            self.logger.info(f"   Can Sell: {result.can_sell}")
            self.logger.info(f"   Buy Tax: {result.buy_tax:.1f}%")
            self.logger.info(f"   Sell Tax: {result.sell_tax:.1f}%")
            self.logger.info(f"   Confidence: {result.confidence:.1f}")
            
            if result.warning_flags:
                self.logger.info("   Warning Flags:")
                for flag in result.warning_flags[:5]:  # Show max 5 flags
                    self.logger.info(f"     • {flag}")
            
        except Exception as e:
            self.logger.error(f"Error logging results: {e}")
    
    async def quick_check(self, token_address: str) -> bool:
        """
        Quick honeypot check for fast screening
        
        Args:
            token_address: Token address to check
            
        Returns:
            True if likely safe, False if likely honeypot
        """
        try:
            # Create minimal token info
            token_info = TokenInfo(
                address=token_address,
                symbol="UNKNOWN",
                name="Quick Check",
                decimals=9
            )
            
            # Run only critical checks
            result = HoneypotResult(
                is_honeypot=False,
                honeypot_score=0.0,
                can_buy=True,
                can_sell=True,
                buy_tax=0.0,
                sell_tax=0.0,
                transfer_tax=0.0,
                liquidity_locked=False,
                ownership_renounced=False,
                contract_verified=False,
                simulation_results={},
                warning_flags=[],
                confidence=0.0
            )
            
            # Quick simulation test
            await self._run_simulation_test(token_info, result)
            
            # Quick authority checks
            if self.solana_client:
                try:
                    mint_info = await self.solana_client.get_mint_info(token_address)
                    if mint_info and mint_info.get('freeze_authority'):
                        result.is_honeypot = True
                        result.honeypot_score = 100
                except:
                    pass
            
            return not result.is_honeypot and result.can_sell
            
        except Exception as e:
            self.logger.error(f"Error in quick check: {e}")
            return False  # Assume honeypot on error
    
    def get_safe_tokens_cache(self) -> Dict[str, float]:
        """Get cached safe tokens with their scores"""
        # This would be implemented with a persistent cache
        # For now, return empty dict
        return {}
    
    def cache_safe_token(self, token_address: str, score: float):
        """Cache a token as safe"""
        # This would be implemented with persistent storage
        pass
    
    async def batch_analyze(self, token_addresses: List[str]) -> Dict[str, HoneypotResult]:
        """
        Analyze multiple tokens in batch
        
        Args:
            token_addresses: List of token addresses
            
        Returns:
            Dict mapping addresses to results
        """
        results = {}
        
        # Process in smaller batches to avoid overwhelming APIs
        batch_size = 5
        for i in range(0, len(token_addresses), batch_size):
            batch = token_addresses[i:i + batch_size]
            
            # Process batch concurrently
            tasks = []
            for address in batch:
                token_info = TokenInfo(
                    address=address,
                    symbol="BATCH",
                    name="Batch Analysis",
                    decimals=9
                )
                tasks.append(self.analyze_token(token_info))
            
            # Wait for batch to complete
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Store results
            for address, result in zip(batch, batch_results):
                if isinstance(result, Exception):
                    # Create error result
                    results[address] = HoneypotResult(
                        is_honeypot=True,
                        honeypot_score=100.0,
                        can_buy=False,
                        can_sell=False,
                        buy_tax=0.0,
                        sell_tax=0.0,
                        transfer_tax=0.0,
                        liquidity_locked=False,
                        ownership_renounced=False,
                        contract_verified=False,
                        simulation_results={'error': str(result)},
                        warning_flags=[f'Batch analysis error: {str(result)}'],
                        confidence=0.0
                    )
                else:
                    results[address] = result
            
            # Small delay between batches
            if i + batch_size < len(token_addresses):
                await asyncio.sleep(1)
        
        return results


class HoneypotDatabase:
    """
    Database for storing honeypot analysis results
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.Database")
        self.known_honeypots = set()
        self.safe_tokens = {}
        
    def mark_as_honeypot(self, token_address: str, reason: str):
        """Mark token as confirmed honeypot"""
        self.known_honeypots.add(token_address)
        self.logger.warning(f"🚨 Token marked as honeypot: {token_address[:8]}... - {reason}")
    
    def mark_as_safe(self, token_address: str, score: float):
        """Mark token as safe"""
        self.safe_tokens[token_address] = {
            'score': score,
            'timestamp': time.time()
        }
        self.logger.info(f"✅ Token marked as safe: {token_address[:8]}... - Score: {score}")
    
    def is_known_honeypot(self, token_address: str) -> bool:
        """Check if token is known honeypot"""
        return token_address in self.known_honeypots
    
    def get_safe_score(self, token_address: str) -> Optional[float]:
        """Get safe score if available"""
        token_data = self.safe_tokens.get(token_address)
        if token_data:
            # Check if data is not too old (24 hours)
            if time.time() - token_data['timestamp'] < 86400:
                return token_data['score']
        return None