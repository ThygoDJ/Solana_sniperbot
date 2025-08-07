"""
Ultra-Fast Security Checker - Lightning-fast security analysis
Optimized for speed while maintaining safety
"""

import asyncio
import aiohttp
import json
import logging
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import asdict

from ..models.token import TokenInfo
from ..models.config import BotConfig
from ..blockchain.solana_client import SolanaClient


class UltraFastSecurityChecker:
    """
    Ultra-snelle security checker voor brand new tokens
    
    Features:
    - Parallel security checks
    - Speed-optimized analysis
    - Critical-first approach
    - Sub-2-second analysis target
    """
    
    def __init__(self, solana_client: SolanaClient):
        self.logger = logging.getLogger(__name__)
        self.solana_client = solana_client
        self.session: Optional[aiohttp.ClientSession] = None
        self.config: Optional[BotConfig] = None
        
        # Security check cache (voor repeated checks)
        self.security_cache: Dict[str, Dict] = {}
        self.cache_ttl = 300  # 5 minutes TTL
        
        # Performance tracking
        self.check_stats = {
            'total_checks': 0,
            'ultra_fast_checks': 0,  # < 2 seconds
            'fast_checks': 0,        # < 5 seconds  
            'slow_checks': 0,        # > 5 seconds
            'cache_hits': 0,
            'avg_check_time': 0.0,
            'fastest_check_time': float('inf'),
        }
        
        # Critical security patterns (immediate red flags)
        self.critical_patterns = {
            'honeypot_functions': [
                'setMaxTxPercent', 'setMaxWalletPercent', 'setTradingEnabled',
                'excludeFromFees', 'setFeePercent', 'pauseTrading'
            ],
            'rug_patterns': [
                'removeAllFee', 'setLiquidityFeePercent', 'emergencyWithdraw',
                'skim', 'emergencyERC20Recover', 'rescueERC20'
            ],
            'suspicious_names': [
                'honeypot', 'rug', 'scam', 'fake', 'phishing', 'drain',
                'exploit', 'hack', 'stealer', 'ponzi'
            ]
        }
        
    async def initialize(self, config: BotConfig):
        """Initialize ultra-fast security checker"""
        self.config = config
        
        # Ultra-fast HTTP session
        timeout = aiohttp.ClientTimeout(total=3, connect=1)  # Very aggressive
        connector = aiohttp.TCPConnector(
            limit=100,
            limit_per_host=20,
            keepalive_timeout=30,
            enable_cleanup_closed=True
        )
        
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers={
                'User-Agent': 'UltraFastSecurityBot/1.0',
                'Accept': 'application/json',
            }
        )
        
        self.logger.info("🛡️ UltraFastSecurityChecker initialized")
    
    async def analyze_token_security(self, token_info: TokenInfo) -> Dict:
        """
        ULTRA-FAST security analysis - Target < 2 seconds
        """
        start_time = time.time()
        
        try:
            self.check_stats['total_checks'] += 1
            
            # Check cache first
            cache_key = f"{token_info.address}_{int(time.time() // self.cache_ttl)}"
            if cache_key in self.security_cache:
                self.check_stats['cache_hits'] += 1
                cached_result = self.security_cache[cache_key]
                cached_result['cached'] = True
                cached_result['check_time'] = time.time() - start_time
                return cached_result
            
            # PHASE 1: IMMEDIATE CRITICAL CHECKS (< 0.5 seconds)
            critical_result = await self._critical_security_checks(token_info)
            
            # If critical issues found, return immediately (fail-fast)
            if not critical_result['safe_to_trade']:
                analysis_time = time.time() - start_time
                result = {
                    **critical_result,
                    'check_time': analysis_time,
                    'analysis_depth': 'critical_only',
                    'cached': False,
                }
                
                self._update_check_stats(analysis_time)
                self.security_cache[cache_key] = result
                
                self.logger.warning(f"🚨 CRITICAL SECURITY ISSUE: {token_info.symbol} - {critical_result['primary_risk']}")
                return result
            
            # PHASE 2: PARALLEL EXTENDED CHECKS (< 1.5 seconds)
            extended_tasks = [
                self._check_liquidity_security(token_info),
                self._check_holder_distribution(token_info), 
                self._check_contract_verification(token_info),
                self._check_honeypot_indicators(token_info),
            ]
            
            extended_results = await asyncio.gather(*extended_tasks, return_exceptions=True)
            
            # PHASE 3: COMPILE FINAL ANALYSIS
            final_result = self._compile_security_analysis(
                token_info, critical_result, extended_results
            )
            
            analysis_time = time.time() - start_time
            final_result['check_time'] = analysis_time
            final_result['analysis_depth'] = 'full'
            final_result['cached'] = False
            
            # Cache result
            self.security_cache[cache_key] = final_result
            
            # Update stats
            self._update_check_stats(analysis_time)
            
            # Log result
            risk_level = "LOW" if final_result['overall_risk_score'] < 30 else "HIGH" if final_result['overall_risk_score'] > 70 else "MEDIUM"
            self.logger.info(f"🛡️ Security check: {token_info.symbol} - {risk_level} risk ({analysis_time:.2f}s)")
            
            return final_result
            
        except Exception as e:
            analysis_time = time.time() - start_time
            self.logger.error(f"Security analysis failed for {token_info.address}: {e}")
            
            # Return safe fallback (conservative approach)
            return {
                'safe_to_trade': False,
                'overall_risk_score': 100.0,
                'primary_risk': f'Analysis failed: {str(e)}',
                'honeypot_score': 100.0,
                'liquidity_risk': 100.0,
                'holder_risk': 100.0,
                'contract_risk': 100.0,
                'check_time': analysis_time,
                'analysis_depth': 'failed',
                'cached': False,
                'detailed_analysis': {'error': str(e)},
            }
    
    async def _critical_security_checks(self, token_info: TokenInfo) -> Dict:
        """
        IMMEDIATE critical checks - must complete in < 0.5 seconds
        These are the most important red flags
        """
        start_time = time.time()
        
        try:
            # 1. Name/Symbol pattern check (immediate)
            name_risk = self._check_name_patterns(token_info)
            if name_risk['high_risk']:
                return {
                    'safe_to_trade': False,
                    'primary_risk': name_risk['reason'],
                    'overall_risk_score': 95.0,
                    'critical_check_time': time.time() - start_time,
                }
            
            # 2. Basic token info validation
            validation_risk = self._validate_basic_token_info(token_info)
            if validation_risk['high_risk']:
                return {
                    'safe_to_trade': False,
                    'primary_risk': validation_risk['reason'],
                    'overall_risk_score': 90.0,
                    'critical_check_time': time.time() - start_time,
                }
            
            # 3. Age check (brand new tokens have different risk profile)
            age_seconds = time.time() - token_info.created_at
            age_risk = self._assess_age_risk(age_seconds)
            
            # If no critical issues found
            return {
                'safe_to_trade': True,
                'primary_risk': 'None detected in critical checks',
                'overall_risk_score': 20.0 + age_risk,  # Base low risk + age factor
                'critical_check_time': time.time() - start_time,
                'name_check': name_risk,
                'validation_check': validation_risk,
            }
            
        except Exception as e:
            self.logger.debug(f"Critical security check failed: {e}")
            return {
                'safe_to_trade': False,
                'primary_risk': f'Critical check failed: {str(e)}',
                'overall_risk_score': 100.0,
                'critical_check_time': time.time() - start_time,
            }
    
    def _check_name_patterns(self, token_info: TokenInfo) -> Dict:
        """Check token name/symbol for suspicious patterns"""
        try:
            name_lower = token_info.name.lower()
            symbol_lower = token_info.symbol.lower()
            combined_text = f"{name_lower} {symbol_lower}"
            
            # Check for explicit scam words
            for pattern in self.critical_patterns['suspicious_names']:
                if pattern in combined_text:
                    return {
                        'high_risk': True,
                        'reason': f'Suspicious name pattern: "{pattern}" found',
                        'pattern_matched': pattern,
                    }
            
            # Check for impersonation attempts (common scam pattern)
            official_tokens = ['bitcoin', 'ethereum', 'solana', 'usdc', 'usdt']
            for official in official_tokens:
                if official in name_lower and token_info.symbol.lower() != official:
                    return {
                        'high_risk': True,
                        'reason': f'Possible impersonation of {official}',
                        'pattern_matched': official,
                    }
            
            # Check for excessive special characters (common in scams)
            special_char_count = sum(1 for c in token_info.symbol if not c.isalnum())
            if special_char_count > 3:
                return {
                    'high_risk': True,
                    'reason': f'Excessive special characters in symbol ({special_char_count})',
                    'pattern_matched': 'special_chars',
                }
            
            # Check for extremely long names (often used in scams)
            if len(token_info.name) > 50:
                return {
                    'high_risk': True,
                    'reason': f'Suspiciously long token name ({len(token_info.name)} chars)',
                    'pattern_matched': 'long_name',
                }
            
            # Passed all name checks
            return {
                'high_risk': False,
                'reason': 'Name patterns look normal',
                'risk_score': 5.0,  # Very low risk
            }
            
        except Exception as e:
            return {
                'high_risk': True,
                'reason': f'Name pattern check failed: {str(e)}',
                'pattern_matched': 'error',
            }
    
    def _validate_basic_token_info(self, token_info: TokenInfo) -> Dict:
        """Validate basic token information"""
        try:
            # Check for valid address format
            if not token_info.address or len(token_info.address) < 32:
                return {
                    'high_risk': True,
                    'reason': 'Invalid or missing token address',
                }
            
            # Check for empty or suspicious symbol
            if not token_info.symbol or len(token_info.symbol) < 1:
                return {
                    'high_risk': True,
                    'reason': 'Missing or invalid token symbol',
                }
            
            # Check for reasonable decimals
            if token_info.decimals < 0 or token_info.decimals > 18:
                return {
                    'high_risk': True,
                    'reason': f'Suspicious decimal count: {token_info.decimals}',
                }
            
            # Check total supply (if available)
            if token_info.total_supply > 0:
                # Extremely high supplies can be red flags
                if token_info.total_supply > 1e18:  # 1 quintillion
                    return {
                        'high_risk': True,
                        'reason': f'Extremely high total supply: {token_info.total_supply:,.0f}',
                    }
            
            return {
                'high_risk': False,
                'reason': 'Basic validation passed',
                'risk_score': 0.0,
            }
            
        except Exception as e:
            return {
                'high_risk': True,
                'reason': f'Basic validation failed: {str(e)}',
            }
    
    def _assess_age_risk(self, age_seconds: float) -> float:
        """Assess risk based on token age"""
        # Brand new tokens (< 10 seconds) have higher inherent risk
        if age_seconds < 10:
            return 25.0  # Higher risk but not blocking
        elif age_seconds < 60:
            return 15.0  # Medium risk
        elif age_seconds < 300:  # 5 minutes
            return 10.0  # Lower risk
        else:
            return 5.0   # Low age-based risk
    
    async def _check_liquidity_security(self, token_info: TokenInfo) -> Dict:
        """Check liquidity-related security factors"""
        try:
            start_time = time.time()
            
            # Use Solana client to check pool info
            pool_info = await self.solana_client.get_token_pool_info(token_info.address)
            
            analysis = {
                'total_liquidity_usd': 0.0,
                'liquidity_locked': False,
                'lock_duration_days': 0,
                'risk_score': 50.0,  # Default medium risk
            }
            
            if pool_info:
                # Calculate liquidity in USD (simplified)
                sol_amount = pool_info.get('sol_reserves', 0)
                sol_price = await self._get_sol_price_fast()  # Quick SOL price lookup
                
                analysis['total_liquidity_usd'] = sol_amount * sol_price
                
                # Assess liquidity risk
                if analysis['total_liquidity_usd'] < 1000:
                    analysis['risk_score'] = 80.0  # Very low liquidity = high risk
                elif analysis['total_liquidity_usd'] < 5000:
                    analysis['risk_score'] = 60.0  # Low liquidity = medium-high risk
                elif analysis['total_liquidity_usd'] > 50000:
                    analysis['risk_score'] = 20.0  # High liquidity = low risk
                else:
                    analysis['risk_score'] = 40.0  # Moderate liquidity = medium risk
                
                # Check for locked liquidity (if available)
                if pool_info.get('liquidity_locked', False):
                    analysis['liquidity_locked'] = True
                    analysis['lock_duration_days'] = pool_info.get('lock_days', 0)
                    analysis['risk_score'] *= 0.7  # Reduce risk if locked
            
            analysis['check_time'] = time.time() - start_time
            return analysis
            
        except Exception as e:
            self.logger.debug(f"Liquidity security check failed: {e}")
            return {
                'total_liquidity_usd': 0.0,
                'liquidity_locked': False,
                'lock_duration_days': 0,
                'risk_score': 90.0,  # High risk if can't determine
                'error': str(e),
                'check_time': time.time() - start_time if 'start_time' in locals() else 0,
            }
    
    async def _check_holder_distribution(self, token_info: TokenInfo) -> Dict:
        """Check token holder distribution for whale risk"""
        try:
            start_time = time.time()
            
            # Get holder info from Solana
            holder_info = await self.solana_client.get_token_holders(token_info.address)
            
            analysis = {
                'total_holders': 0,
                'top_holder_percentage': 0.0,
                'whale_risk': 'Unknown',
                'risk_score': 50.0,
            }
            
            if holder_info and 'holders' in holder_info:
                holders = holder_info['holders']
                analysis['total_holders'] = len(holders)
                
                if holders and len(holders) > 0:
                    # Calculate top holder percentage
                    total_supply = sum(h.get('balance', 0) for h in holders)
                    if total_supply > 0:
                        top_balance = max(h.get('balance', 0) for h in holders)
                        analysis['top_holder_percentage'] = (top_balance / total_supply) * 100
                    
                    # Assess whale risk
                    if analysis['top_holder_percentage'] > 50:
                        analysis['whale_risk'] = 'Critical'
                        analysis['risk_score'] = 95.0
                    elif analysis['top_holder_percentage'] > 30:
                        analysis['whale_risk'] = 'High' 
                        analysis['risk_score'] = 75.0
                    elif analysis['top_holder_percentage'] > 15:
                        analysis['whale_risk'] = 'Medium'
                        analysis['risk_score'] = 45.0
                    else:
                        analysis['whale_risk'] = 'Low'
                        analysis['risk_score'] = 25.0
                    
                    # Adjust for total holder count
                    if analysis['total_holders'] < 10:
                        analysis['risk_score'] += 20.0  # Very few holders = higher risk
                    elif analysis['total_holders'] < 50:
                        analysis['risk_score'] += 10.0  # Few holders = higher risk
                    elif analysis['total_holders'] > 1000:
                        analysis['risk_score'] -= 10.0  # Many holders = lower risk
            
            analysis['check_time'] = time.time() - start_time
            return analysis
            
        except Exception as e:
            self.logger.debug(f"Holder distribution check failed: {e}")
            return {
                'total_holders': 0,
                'top_holder_percentage': 0.0,
                'whale_risk': 'Unknown',
                'risk_score': 70.0,  # Medium-high risk if unknown
                'error': str(e),
                'check_time': time.time() - start_time if 'start_time' in locals() else 0,
            }
    
    async def _check_contract_verification(self, token_info: TokenInfo) -> Dict:
        """Check if contract is verified and analyze code"""
        try:
            start_time = time.time()
            
            # For Solana tokens, check program verification
            program_info = await self.solana_client.get_token_program_info(token_info.address)
            
            analysis = {
                'verified': False,
                'program_id': '',
                'risk_score': 40.0,  # Default medium risk for unverified
            }
            
            if program_info:
                analysis['program_id'] = program_info.get('program_id', '')
                
                # Check if it's a known safe program
                safe_programs = [
                    'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA',  # SPL Token Program
                    'TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb',  # Token-2022 Program
                ]
                
                if analysis['program_id'] in safe_programs:
                    analysis['verified'] = True
                    analysis['risk_score'] = 10.0  # Low risk for verified safe programs
                
                # Check for custom programs (higher risk)
                if analysis['program_id'] not in safe_programs and analysis['program_id']:
                    analysis['risk_score'] = 60.0  # Higher risk for custom programs
            
            analysis['check_time'] = time.time() - start_time
            return analysis
            
        except Exception as e:
            self.logger.debug(f"Contract verification check failed: {e}")
            return {
                'verified': False,
                'program_id': '',
                'risk_score': 50.0,
                'error': str(e),
                'check_time': time.time() - start_time if 'start_time' in locals() else 0,
            }
    
    async def _check_honeypot_indicators(self, token_info: TokenInfo) -> Dict:
        """Check for honeypot indicators"""
        try:
            start_time = time.time()
            
            # For ultra-fast analysis, use simplified honeypot detection
            analysis = {
                'honeypot_risk': 'Low',
                'risk_score': 20.0,
                'indicators': [],
            }
            
            # Check 1: Very new tokens with high liquidity could be honeypots
            age_seconds = time.time() - token_info.created_at
            if age_seconds < 30:  # Very new
                # Get quick liquidity check
                try:
                    pool_info = await self.solana_client.get_token_pool_info_fast(token_info.address)
                    if pool_info and pool_info.get('sol_reserves', 0) > 100:  # High initial liquidity
                        analysis['indicators'].append('High liquidity on very new token')
                        analysis['risk_score'] += 15.0
                except:
                    pass
            
            # Check 2: Token name patterns associated with honeypots
            honeypot_patterns = ['honey', 'pot', 'trap', 'bait']
            name_lower = token_info.name.lower()
            symbol_lower = token_info.symbol.lower()
            
            for pattern in honeypot_patterns:
                if pattern in name_lower or pattern in symbol_lower:
                    analysis['indicators'].append(f'Honeypot-related name: {pattern}')
                    analysis['risk_score'] += 25.0
            
            # Check 3: Extremely high total supply (pump and dump indicator)
            if token_info.total_supply > 1e15:  # 1 quadrillion tokens
                analysis['indicators'].append('Extremely high token supply')
                analysis['risk_score'] += 10.0
            
            # Determine risk level
            if analysis['risk_score'] > 70:
                analysis['honeypot_risk'] = 'High'
            elif analysis['risk_score'] > 40:
                analysis['honeypot_risk'] = 'Medium'
            else:
                analysis['honeypot_risk'] = 'Low'
            
            analysis['check_time'] = time.time() - start_time
            return analysis
            
        except Exception as e:
            self.logger.debug(f"Honeypot check failed: {e}")
            return {
                'honeypot_risk': 'Medium',
                'risk_score': 50.0,
                'indicators': [f'Check failed: {str(e)}'],
                'error': str(e),
                'check_time': time.time() - start_time if 'start_time' in locals() else 0,
            }
    
    async def _get_sol_price_fast(self) -> float:
        """Get SOL price quickly (cached)"""
        try:
            # Simple price fetch - in production you'd use a faster price feed
            url = "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('solana', {}).get('usd', 50.0)  # Fallback to $50
                    
        except Exception:
            pass
        
        return 50.0  # Conservative fallback price
    
    def _compile_security_analysis(self, token_info: TokenInfo, critical_result: Dict, extended_results: List) -> Dict:
        """Compile final security analysis from all checks"""
        try:
            # Initialize result with critical check data
            result = {
                'safe_to_trade': critical_result['safe_to_trade'],
                'overall_risk_score': critical_result['overall_risk_score'],
                'primary_risk': critical_result['primary_risk'],
            }
            
            # Process extended results
            liquidity_analysis = {}
            holder_analysis = {} 
            contract_analysis = {}
            honeypot_analysis = {}
            
            for ext_result in extended_results:
                if isinstance(ext_result, Exception):
                    continue  # Skip failed checks
                elif isinstance(ext_result, dict):
                    # Determine which check this is based on keys
                    if 'total_liquidity_usd' in ext_result:
                        liquidity_analysis = ext_result
                    elif 'total_holders' in ext_result:
                        holder_analysis = ext_result
                    elif 'verified' in ext_result:
                        contract_analysis = ext_result
                    elif 'honeypot_risk' in ext_result:
                        honeypot_analysis = ext_result
            
            # Calculate weighted risk score
            risk_components = []
            
            # Liquidity risk (30% weight)
            if liquidity_analysis:
                liquidity_risk = liquidity_analysis.get('risk_score', 50.0)
                risk_components.append(('liquidity', liquidity_risk, 0.30))
                result['liquidity_analysis'] = liquidity_analysis
                result['liquidity_risk'] = liquidity_risk
            
            # Holder risk (25% weight)
            if holder_analysis:
                holder_risk = holder_analysis.get('risk_score', 50.0)
                risk_components.append(('holder', holder_risk, 0.25))
                result['holder_analysis'] = holder_analysis
                result['holder_risk'] = holder_risk
            
            # Contract risk (20% weight)
            if contract_analysis:
                contract_risk = contract_analysis.get('risk_score', 50.0)
                risk_components.append(('contract', contract_risk, 0.20))
                result['contract_analysis'] = contract_analysis
                result['contract_risk'] = contract_risk
            
            # Honeypot risk (25% weight)
            if honeypot_analysis:
                honeypot_risk = honeypot_analysis.get('risk_score', 50.0)
                risk_components.append(('honeypot', honeypot_risk, 0.25))
                result['honeypot_analysis'] = honeypot_analysis
                result['honeypot_score'] = honeypot_risk
            
            # Calculate weighted overall risk
            if risk_components:
                weighted_risk = sum(risk * weight for _, risk, weight in risk_components)
                total_weight = sum(weight for _, _, weight in risk_components)
                
                if total_weight > 0:
                    result['overall_risk_score'] = weighted_risk / total_weight
            
            # Final safety determination
            if result['overall_risk_score'] > 80:
                result['safe_to_trade'] = False
                result['primary_risk'] = 'High overall risk score'
            elif any(analysis.get('risk_score', 0) > 90 for analysis in 
                    [liquidity_analysis, holder_analysis, contract_analysis, honeypot_analysis]):
                result['safe_to_trade'] = False
                result['primary_risk'] = 'Critical risk in one or more areas'
            
            # Add detailed analysis
            result['detailed_analysis'] = {
                'critical_checks': critical_result,
                'liquidity_analysis': liquidity_analysis,
                'holder_analysis': holder_analysis,
                'contract_analysis': contract_analysis,
                'honeypot_analysis': honeypot_analysis,
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error compiling security analysis: {e}")
            return {
                'safe_to_trade': False,
                'overall_risk_score': 100.0,
                'primary_risk': f'Analysis compilation failed: {str(e)}',
                'liquidity_risk': 100.0,
                'holder_risk': 100.0,
                'contract_risk': 100.0,
                'honeypot_score': 100.0,
            }
    
    def _update_check_stats(self, check_time: float):
        """Update performance statistics"""
        try:
            # Update check time categories
            if check_time < 2.0:
                self.check_stats['ultra_fast_checks'] += 1
            elif check_time < 5.0:
                self.check_stats['fast_checks'] += 1
            else:
                self.check_stats['slow_checks'] += 1
            
            # Update fastest time
            if check_time < self.check_stats['fastest_check_time']:
                self.check_stats['fastest_check_time'] = check_time
            
            # Update average time (rolling average)
            current_avg = self.check_stats['avg_check_time']
            total_checks = self.check_stats['total_checks']
            
            if total_checks == 1:
                self.check_stats['avg_check_time'] = check_time
            else:
                self.check_stats['avg_check_time'] = (current_avg * 0.9) + (check_time * 0.1)
                
        except Exception as e:
            self.logger.debug(f"Error updating check stats: {e}")
    
    def get_security_statistics(self) -> Dict:
        """Get security checker performance statistics"""
        total_checks = self.check_stats['total_checks']
        
        stats = {
            'total_checks': total_checks,
            'ultra_fast_checks': self.check_stats['ultra_fast_checks'],  # < 2 seconds
            'fast_checks': self.check_stats['fast_checks'],              # < 5 seconds
            'slow_checks': self.check_stats['slow_checks'],              # > 5 seconds
            'cache_hits': self.check_stats['cache_hits'],
            'avg_check_time': self.check_stats['avg_check_time'],
            'fastest_check_time': self.check_stats['fastest_check_time'],
            'cache_size': len(self.security_cache),
        }
        
        # Calculate percentages
        if total_checks > 0:
            stats['ultra_fast_percentage'] = (self.check_stats['ultra_fast_checks'] / total_checks) * 100
            stats['fast_percentage'] = (self.check_stats['fast_checks'] / total_checks) * 100
            stats['cache_hit_rate'] = (self.check_stats['cache_hits'] / total_checks) * 100
        else:
            stats['ultra_fast_percentage'] = 0.0
            stats['fast_percentage'] = 0.0
            stats['cache_hit_rate'] = 0.0
        
        return stats
    
    async def cleanup(self):
        """Clean up resources"""
        try:
            if self.session and not self.session.closed:
                await self.session.close()
            
            self.security_cache.clear()
            self.logger.info("🛑 UltraFastSecurityChecker cleaned up")
            
        except Exception as e:
            self.logger.error(f"Error during security checker cleanup: {e}")
    
    def clear_cache(self):
        """Clear security analysis cache"""
        self.security_cache.clear()
        self.logger.info("🧹 Security analysis cache cleared")