"""
Rugpull Analyzer - Detects potential rug pull risks
Analyzes liquidity, holder distribution, and other rug pull indicators
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta

from models.token import TokenInfo


@dataclass
class RugpullAnalysis:
    """Results of rugpull risk analysis"""
    risk_score: float  # 0-100, higher = more risky
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    liquidity_risk: float
    holder_risk: float
    activity_risk: float
    authority_risk: float
    overall_assessment: str
    warning_flags: List[str]
    protective_factors: List[str]
    confidence: float
    analysis_timestamp: datetime


class RugpullAnalyzer:
    """
    Advanced rugpull risk analysis system
    
    Features:
    - Liquidity analysis
    - Holder distribution analysis
    - Trading activity patterns
    - Authority and control analysis
    - Historical pattern matching
    """
    
    def __init__(self, solana_client=None):
        self.solana_client = solana_client
        self.logger = logging.getLogger(__name__)
        
        # Risk thresholds
        self.CRITICAL_RISK_THRESHOLD = 80
        self.HIGH_RISK_THRESHOLD = 60
        self.MEDIUM_RISK_THRESHOLD = 40
        
        # Analysis parameters
        self.MIN_LIQUIDITY_SOL = 5.0  # Minimum reasonable liquidity
        self.MAX_TOP_HOLDER_PERCENTAGE = 20.0  # Max percentage for top holder
        self.MIN_HOLDER_COUNT = 50  # Minimum number of holders
        
        self.logger.info("🔍 Rugpull Analyzer initialized")
    
    async def analyze_rugpull_risk(self, token_info: TokenInfo) -> RugpullAnalysis:
        """
        Comprehensive rugpull risk analysis
        
        Args:
            token_info: Token to analyze
            
        Returns:
            RugpullAnalysis with detailed risk assessment
        """
        try:
            self.logger.info(f"🔍 Analyzing rugpull risk: {token_info.symbol}")
            
            # Initialize analysis components
            liquidity_risk = 0.0
            holder_risk = 0.0
            activity_risk = 0.0
            authority_risk = 0.0
            warning_flags = []
            protective_factors = []
            
            # Run all analysis components
            liquidity_data = await self._analyze_liquidity_risk(token_info)
            liquidity_risk = liquidity_data['risk_score']
            warning_flags.extend(liquidity_data['warnings'])
            protective_factors.extend(liquidity_data['protections'])
            
            holder_data = await self._analyze_holder_distribution(token_info)
            holder_risk = holder_data['risk_score']
            warning_flags.extend(holder_data['warnings'])
            protective_factors.extend(holder_data['protections'])
            
            activity_data = await self._analyze_trading_activity(token_info)
            activity_risk = activity_data['risk_score']
            warning_flags.extend(activity_data['warnings'])
            protective_factors.extend(activity_data['protections'])
            
            authority_data = await self._analyze_authority_risk(token_info)
            authority_risk = authority_data['risk_score']
            warning_flags.extend(authority_data['warnings'])
            protective_factors.extend(authority_data['protections'])
            
            # Calculate overall risk score (weighted average)
            weights = {
                'liquidity': 0.3,
                'holder': 0.25,
                'activity': 0.25,
                'authority': 0.2
            }
            
            overall_risk = (
                liquidity_risk * weights['liquidity'] +
                holder_risk * weights['holder'] +
                activity_risk * weights['activity'] +
                authority_risk * weights['authority']
            )
            
            # Determine risk level
            risk_level = self._get_risk_level(overall_risk)
            
            # Generate overall assessment
            assessment = self._generate_assessment(overall_risk, warning_flags, protective_factors)
            
            # Calculate confidence based on data availability
            confidence = self._calculate_confidence(liquidity_data, holder_data, activity_data, authority_data)
            
            result = RugpullAnalysis(
                risk_score=overall_risk,
                risk_level=risk_level,
                liquidity_risk=liquidity_risk,
                holder_risk=holder_risk,
                activity_risk=activity_risk,
                authority_risk=authority_risk,
                overall_assessment=assessment,
                warning_flags=list(set(warning_flags)),  # Remove duplicates
                protective_factors=list(set(protective_factors)),
                confidence=confidence,
                analysis_timestamp=datetime.now()
            )
            
            # Log results
            self._log_analysis_results(token_info, result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error analyzing rugpull risk for {token_info.symbol}: {e}")
            
            # Return high-risk result on error
            return RugpullAnalysis(
                risk_score=100.0,
                risk_level="CRITICAL",
                liquidity_risk=100.0,
                holder_risk=100.0,
                activity_risk=100.0,
                authority_risk=100.0,
                overall_assessment="Analysis failed - assume high risk",
                warning_flags=[f"Analysis error: {str(e)}"],
                protective_factors=[],
                confidence=0.0,
                analysis_timestamp=datetime.now()
            )
    
    async def _analyze_liquidity_risk(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Analyze liquidity-related rugpull risks"""
        try:
            risk_score = 0.0
            warnings = []
            protections = []
            
            if not self.solana_client:
                warnings.append("No Solana client - liquidity analysis limited")
                return {'risk_score': 50.0, 'warnings': warnings, 'protections': protections}
            
            # Get liquidity pool information
            liquidity_info = await self.solana_client.get_liquidity_info(token_info.address)
            
            if not liquidity_info:
                warnings.append("Could not fetch liquidity information")
                return {'risk_score': 80.0, 'warnings': warnings, 'protections': protections}
            
            # Analyze liquidity amount
            sol_liquidity = liquidity_info.get('sol_liquidity', 0)
            token_liquidity = liquidity_info.get('token_liquidity', 0)
            
            if sol_liquidity < self.MIN_LIQUIDITY_SOL:
                risk_score += 30
                warnings.append(f"Low liquidity: {sol_liquidity:.2f} SOL")
            else:
                protections.append(f"Adequate liquidity: {sol_liquidity:.2f} SOL")
            
            # Analyze liquidity locks
            lp_lock_info = liquidity_info.get('lp_lock')
            if lp_lock_info:
                if lp_lock_info.get('locked', False):
                    lock_duration = lp_lock_info.get('duration_days', 0)
                    locked_percentage = lp_lock_info.get('locked_percentage', 0)
                    
                    if locked_percentage >= 80 and lock_duration >= 30:
                        protections.append(f"Strong LP lock: {locked_percentage}% for {lock_duration} days")
                        risk_score -= 20  # Reduce risk
                    elif locked_percentage >= 50:
                        protections.append(f"Partial LP lock: {locked_percentage}%")
                        risk_score -= 10
                    else:
                        warnings.append(f"Weak LP lock: only {locked_percentage}% locked")
                        risk_score += 15
                        
                    if lock_duration < 7:
                        warnings.append(f"Short lock duration: {lock_duration} days")
                        risk_score += 20
                else:
                    warnings.append("🚨 No liquidity lock detected!")
                    risk_score += 40
            else:
                warnings.append("Could not verify liquidity lock status")
                risk_score += 25
            
            # Analyze LP token distribution
            lp_holders = liquidity_info.get('lp_holders', [])
            if lp_holders:
                top_lp_holder = max(lp_holders, key=lambda h: h.get('percentage', 0))
                top_percentage = top_lp_holder.get('percentage', 0)
                
                if top_percentage > 80:
                    warnings.append(f"Single entity controls {top_percentage}% of LP tokens")
                    risk_score += 35
                elif top_percentage > 60:
                    warnings.append(f"High LP concentration: {top_percentage}%")
                    risk_score += 25
                else:
                    protections.append(f"Distributed LP ownership: top holder {top_percentage}%")
            
            # Analyze recent liquidity changes
            liquidity_history = liquidity_info.get('history', [])
            if liquidity_history:
                recent_changes = [h for h in liquidity_history if 
                                (datetime.now() - datetime.fromisoformat(h.get('timestamp', '2000-01-01'))).days <= 7]
                
                large_removals = [h for h in recent_changes if 
                                h.get('type') == 'remove' and h.get('amount', 0) > sol_liquidity * 0.2]
                
                if large_removals:
                    warnings.append(f"Recent large liquidity removals detected")
                    risk_score += 30
            
            # Ensure score bounds
            risk_score = max(0, min(100, risk_score))
            
            return {
                'risk_score': risk_score,
                'warnings': warnings,
                'protections': protections,
                'data': liquidity_info
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing liquidity risk: {e}")
            return {
                'risk_score': 80.0,
                'warnings': [f"Liquidity analysis error: {str(e)}"],
                'protections': []
            }
    
    async def _analyze_holder_distribution(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Analyze token holder distribution for rugpull risks"""
        try:
            risk_score = 0.0
            warnings = []
            protections = []
            
            if not self.solana_client:
                warnings.append("No Solana client - holder analysis limited")
                return {'risk_score': 50.0, 'warnings': warnings, 'protections': protections}
            
            # Get token holder information
            holder_info = await self.solana_client.get_token_holders(token_info.address, limit=100)
            
            if not holder_info:
                warnings.append("Could not fetch holder information")
                return {'risk_score': 70.0, 'warnings': warnings, 'protections': protections}
            
            holders = holder_info.get('holders', [])
            total_supply = holder_info.get('total_supply', 0)
            holder_count = len(holders)
            
            # Analyze holder count
            if holder_count < self.MIN_HOLDER_COUNT:
                risk_score += 25
                warnings.append(f"Low holder count: {holder_count}")
            else:
                protections.append(f"Good holder count: {holder_count}")
            
            # Analyze top holder concentration
            if holders:
                # Sort by balance descending
                sorted_holders = sorted(holders, key=lambda h: h.get('balance', 0), reverse=True)
                
                # Top holder analysis
                top_holder = sorted_holders[0]
                top_holder_percentage = (top_holder.get('balance', 0) / total_supply) * 100
                
                if top_holder_percentage > 50:
                    warnings.append(f"🚨 Top holder owns {top_holder_percentage:.1f}% of supply")
                    risk_score += 40
                elif top_holder_percentage > self.MAX_TOP_HOLDER_PERCENTAGE:
                    warnings.append(f"High concentration: top holder {top_holder_percentage:.1f}%")
                    risk_score += 25
                else:
                    protections.append(f"Reasonable top holder: {top_holder_percentage:.1f}%")
                
                # Top 10 holders analysis
                if len(sorted_holders) >= 10:
                    top_10_total = sum(h.get('balance', 0) for h in sorted_holders[:10])
                    top_10_percentage = (top_10_total / total_supply) * 100
                    
                    if top_10_percentage > 80:
                        warnings.append(f"Top 10 holders control {top_10_percentage:.1f}% of supply")
                        risk_score += 30
                    elif top_10_percentage > 60:
                        warnings.append(f"High top 10 concentration: {top_10_percentage:.1f}%")
                        risk_score += 15
                    else:
                        protections.append(f"Distributed ownership: top 10 hold {top_10_percentage:.1f}%")
                
                # Check for suspicious holder patterns
                await self._analyze_holder_patterns(sorted_holders, warnings, protections, risk_score)
            
            # Analyze holder growth
            holder_growth = await self._analyze_holder_growth(token_info)
            risk_score += holder_growth['risk_adjustment']
            warnings.extend(holder_growth['warnings'])
            protections.extend(holder_growth['protections'])
            
            risk_score = max(0, min(100, risk_score))
            
            return {
                'risk_score': risk_score,
                'warnings': warnings,
                'protections': protections,
                'data': holder_info
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing holder distribution: {e}")
            return {
                'risk_score': 70.0,
                'warnings': [f"Holder analysis error: {str(e)}"],
                'protections': []
            }
    
    async def _analyze_holder_patterns(self, holders: List[Dict], warnings: List[str], 
                                     protections: List[str], risk_score: float) -> float:
        """Analyze suspicious patterns in holder distribution"""
        try:
            # Check for similar balance patterns (possible sybil accounts)
            balance_groups = {}
            for holder in holders[:20]:  # Check top 20 holders
                balance = holder.get('balance', 0)
                balance_key = int(balance / 1000) * 1000  # Group by thousands
                
                if balance_key not in balance_groups:
                    balance_groups[balance_key] = []
                balance_groups[balance_key].append(holder)
            
            # Look for suspicious groupings
            for balance_key, group in balance_groups.items():
                if len(group) >= 5:  # 5 or more holders with similar balances
                    warnings.append(f"Suspicious pattern: {len(group)} holders with similar balances")
                    risk_score += 15
            
            # Check for new wallet patterns
            new_wallets = 0
            for holder in holders[:10]:
                # This would require additional API calls to check wallet creation date
                # For now, we'll use a placeholder
                if holder.get('is_new_wallet', False):
                    new_wallets += 1
            
            if new_wallets >= 5:
                warnings.append(f"Many new wallets in top holders: {new_wallets}")
                risk_score += 20
            
            return risk_score
            
        except Exception as e:
            self.logger.error(f"Error analyzing holder patterns: {e}")
            return risk_score
    
    async def _analyze_holder_growth(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Analyze holder growth patterns"""
        try:
            risk_adjustment = 0.0
            warnings = []
            protections = []
            
            if not self.solana_client:
                return {'risk_adjustment': 0, 'warnings': [], 'protections': []}
            
            # Get historical holder data (if available)
            holder_history = await self.solana_client.get_holder_history(token_info.address, days=7)
            
            if holder_history:
                current_count = holder_history[-1].get('holder_count', 0)
                week_ago_count = holder_history[0].get('holder_count', 0)
                
                if current_count > week_ago_count:
                    growth_rate = ((current_count - week_ago_count) / week_ago_count) * 100
                    
                    if growth_rate > 100:  # More than 100% growth in a week
                        protections.append(f"Strong holder growth: +{growth_rate:.1f}% this week")
                        risk_adjustment -= 10
                    elif growth_rate > 20:
                        protections.append(f"Good holder growth: +{growth_rate:.1f}%")
                        risk_adjustment -= 5
                elif current_count < week_ago_count:
                    decline_rate = ((week_ago_count - current_count) / week_ago_count) * 100
                    warnings.append(f"Holder count declining: -{decline_rate:.1f}%")
                    risk_adjustment += 15
            
            return {
                'risk_adjustment': risk_adjustment,
                'warnings': warnings,
                'protections': protections
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing holder growth: {e}")
            return {'risk_adjustment': 0, 'warnings': [], 'protections': []}
    
    async def _analyze_trading_activity(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Analyze trading activity patterns for rugpull risks"""
        try:
            risk_score = 0.0
            warnings = []
            protections = []
            
            if not self.solana_client:
                warnings.append("No Solana client - activity analysis limited")
                return {'risk_score': 40.0, 'warnings': warnings, 'protections': protections}
            
            # Get recent trading activity
            recent_trades = await self.solana_client.get_token_transactions(
                token_info.address, 
                limit=100,
                days=7
            )
            
            if not recent_trades:
                warnings.append("No recent trading activity found")
                risk_score += 30
                return {'risk_score': risk_score, 'warnings': warnings, 'protections': protections}
            
            # Analyze trade patterns
            buy_trades = [t for t in recent_trades if t.get('type') == 'buy']
            sell_trades = [t for t in recent_trades if t.get('type') == 'sell']
            
            # Buy/Sell ratio analysis
            total_trades = len(buy_trades) + len(sell_trades)
            buy_ratio = len(buy_trades) / total_trades if total_trades > 0 else 0
            
            if buy_ratio > 0.8:  # More than 80% buys
                warnings.append(f"Unusual buy/sell ratio: {buy_ratio*100:.1f}% buys")
                risk_score += 20
            elif buy_ratio < 0.3:  # Less than 30% buys
                warnings.append(f"Heavy selling pressure: {buy_ratio*100:.1f}% buys")
                risk_score += 25
            else:
                protections.append(f"Healthy buy/sell ratio: {buy_ratio*100:.1f}% buys")
            
            # Volume analysis
            total_volume = sum(t.get('amount_sol', 0) for t in recent_trades)
            avg_trade_size = total_volume / len(recent_trades) if recent_trades else 0
            
            # Check for whale activity
            large_trades = [t for t in recent_trades if t.get('amount_sol', 0) > 5.0]
            whale_ratio = len(large_trades) / len(recent_trades) if recent_trades else 0
            
            if whale_ratio > 0.3:  # More than 30% whale trades
                warnings.append(f"High whale activity: {whale_ratio*100:.1f}% large trades")
                risk_score += 15
            
            # Analyze recent large sells
            recent_large_sells = [t for t in sell_trades if 
                                t.get('amount_sol', 0) > 10.0 and 
                                (datetime.now() - datetime.fromisoformat(t.get('timestamp', '2000-01-01'))).hours <= 24]
            
            if recent_large_sells:
                warnings.append(f"Recent large sells detected: {len(recent_large_sells)} in 24h")
                risk_score += 20
            
            # Trading frequency analysis
            daily_trades = {}
            for trade in recent_trades:
                trade_date = datetime.fromisoformat(trade.get('timestamp', '2000-01-01')).date()
                if trade_date not in daily_trades:
                    daily_trades[trade_date] = 0
                daily_trades[trade_date] += 1
            
            if daily_trades:
                avg_daily_trades = sum(daily_trades.values()) / len(daily_trades)
                if avg_daily_trades < 5:
                    warnings.append(f"Low trading activity: {avg_daily_trades:.1f} trades/day")
                    risk_score += 15
                else:
                    protections.append(f"Active trading: {avg_daily_trades:.1f} trades/day")
            
            risk_score = max(0, min(100, risk_score))
            
            return {
                'risk_score': risk_score,
                'warnings': warnings,
                'protections': protections,
                'data': {
                    'total_trades': total_trades,
                    'buy_ratio': buy_ratio,
                    'total_volume': total_volume,
                    'avg_trade_size': avg_trade_size
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing trading activity: {e}")
            return {
                'risk_score': 60.0,
                'warnings': [f"Activity analysis error: {str(e)}"],
                'protections': []
            }
    
    async def _analyze_authority_risk(self, token_info: TokenInfo) -> Dict[str, Any]:
        """Analyze authority and control risks"""
        try:
            risk_score = 0.0
            warnings = []
            protections = []
            
            if not self.solana_client:
                warnings.append("No Solana client - authority analysis limited")
                return {'risk_score': 50.0, 'warnings': warnings, 'protections': protections}
            
            # Check mint authority
            mint_info = await self.solana_client.get_mint_info(token_info.address)
            
            if mint_info:
                mint_authority = mint_info.get('mint_authority')
                freeze_authority = mint_info.get('freeze_authority')
                
                # Mint authority check
                if mint_authority is None:
                    protections.append("✅ Mint authority renounced")
                    risk_score -= 15
                else:
                    warnings.append("🚨 Mint authority exists - new tokens can be created")
                    risk_score += 35
                
                # Freeze authority check (critical for rugpulls)
                if freeze_authority is None:
                    protections.append("✅ Freeze authority renounced")
                    risk_score -= 10
                else:
                    warnings.append("🚨 CRITICAL: Freeze authority exists - accounts can be frozen!")
                    risk_score += 50  # This is a critical risk
            
            # Check metadata authority
            metadata = await self.solana_client.get_token_metadata(token_info.address)
            
            if metadata:
                update_authority = metadata.get('update_authority')
                is_mutable = metadata.get('is_mutable', True)
                
                if update_authority == "11111111111111111111111111111111":  # Null/burned address
                    protections.append("✅ Metadata update authority renounced")
                    risk_score -= 5
                else:
                    warnings.append("⚠️ Metadata can still be updated")
                    risk_score += 10
                
                if not is_mutable:
                    protections.append("✅ Metadata is immutable")
                else:
                    warnings.append("⚠️ Metadata is mutable")
                    risk_score += 5
            
            # Check program authority (if token has custom program)
            program_info = await self.solana_client.get_program_info(token_info.address)
            
            if program_info:
                is_upgradeable = program_info.get('is_upgradeable', True)
                program_authority = program_info.get('upgrade_authority')
                
                if not is_upgradeable:
                    protections.append("✅ Token program is not upgradeable")
                elif program_authority is None:
                    protections.append("✅ Program upgrade authority burned")
                    risk_score -= 5
                else:
                    warnings.append("⚠️ Token program can be upgraded")
                    risk_score += 15
            
            risk_score = max(0, min(100, risk_score))
            
            return {
                'risk_score': risk_score,
                'warnings': warnings,
                'protections': protections,
                'data': {
                    'mint_info': mint_info,
                    'metadata': metadata,
                    'program_info': program_info
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing authority risk: {e}")
            return {
                'risk_score': 70.0,
                'warnings': [f"Authority analysis error: {str(e)}"],
                'protections': []
            }
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Convert risk score to risk level"""
        if risk_score >= self.CRITICAL_RISK_THRESHOLD:
            return "CRITICAL"
        elif risk_score >= self.HIGH_RISK_THRESHOLD:
            return "HIGH"
        elif risk_score >= self.MEDIUM_RISK_THRESHOLD:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_assessment(self, risk_score: float, warnings: List[str], protections: List[str]) -> str:
        """Generate overall risk assessment"""
        risk_level = self._get_risk_level(risk_score)
        
        if risk_level == "CRITICAL":
            assessment = f"🚨 CRITICAL RISK ({risk_score:.1f}/100): This token shows multiple severe rugpull indicators. " \
                        "Investment is extremely dangerous and likely to result in total loss."
        elif risk_level == "HIGH":
            assessment = f"⚠️ HIGH RISK ({risk_score:.1f}/100): This token has significant rugpull risk factors. " \
                        "Only invest with extreme caution and funds you can afford to lose completely."
        elif risk_level == "MEDIUM":
            assessment = f"🔶 MEDIUM RISK ({risk_score:.1f}/100): This token has some concerning risk factors. " \
                        "Proceed with caution and consider smaller position sizes."
        else:
            assessment = f"✅ LOW RISK ({risk_score:.1f}/100): This token shows relatively low rugpull risk. " \
                        "However, always maintain proper risk management."
        
        # Add key warnings
        if warnings:
            top_warnings = warnings[:3]  # Show top 3 warnings
            assessment += f" Key concerns: {', '.join(top_warnings)}"
        
        # Add key protections
        if protections:
            top_protections = protections[:2]  # Show top 2 protections
            assessment += f" Protective factors: {', '.join(top_protections)}"
        
        return assessment
    
    def _calculate_confidence(self, liquidity_data: Dict, holder_data: Dict, 
                            activity_data: Dict, authority_data: Dict) -> float:
        """Calculate confidence level based on data availability"""
        confidence_factors = 0
        max_factors = 8
        
        # Liquidity data availability
        if liquidity_data.get('data'):
            confidence_factors += 2
        
        # Holder data availability
        if holder_data.get('data'):
            confidence_factors += 2
        
        # Activity data availability
        if activity_data.get('data'):
            confidence_factors += 2
        
        # Authority data availability
        if authority_data.get('data'):
            confidence_factors += 2
        
        return confidence_factors / max_factors
    
    def _log_analysis_results(self, token_info: TokenInfo, result: RugpullAnalysis):
        """Log detailed analysis results"""
        try:
            risk_emoji = {
                "LOW": "✅",
                "MEDIUM": "🔶", 
                "HIGH": "⚠️",
                "CRITICAL": "🚨"
            }
            
            emoji = risk_emoji.get(result.risk_level, "❓")
            
            self.logger.info(f"{emoji} RUGPULL ANALYSIS: {token_info.symbol}")
            self.logger.info(f"   Overall Risk: {result.risk_score:.1f}/100 ({result.risk_level})")
            self.logger.info(f"   Liquidity Risk: {result.liquidity_risk:.1f}")
            self.logger.info(f"   Holder Risk: {result.holder_risk:.1f}")
            self.logger.info(f"   Activity Risk: {result.activity_risk:.1f}")
            self.logger.info(f"   Authority Risk: {result.authority_risk:.1f}")
            self.logger.info(f"   Confidence: {result.confidence:.1f}")
            
            if result.warning_flags:
                self.logger.info("   Key Warnings:")
                for warning in result.warning_flags[:5]:  # Show max 5 warnings
                    self.logger.info(f"     • {warning}")
            
            if result.protective_factors:
                self.logger.info("   Protective Factors:")
                for protection in result.protective_factors[:3]:  # Show max 3 protections
                    self.logger.info(f"     • {protection}")
                    
        except Exception as e:
            self.logger.error(f"Error logging analysis results: {e}")
    
    async def quick_rugpull_check(self, token_address: str) -> Dict[str, Any]:
        """
        Quick rugpull risk assessment for fast screening
        
        Args:
            token_address: Token address to check
            
        Returns:
            Dict with quick assessment
        """
        try:
            # Create minimal token info
            token_info = TokenInfo(
                address=token_address,
                symbol="QUICK",
                name="Quick Check",
                decimals=9
            )
            
            risk_factors = []
            risk_score = 0
            
            if self.solana_client:
                # Quick authority checks
                try:
                    mint_info = await self.solana_client.get_mint_info(token_address)
                    if mint_info:
                        if mint_info.get('mint_authority'):
                            risk_factors.append("Mint authority exists")
                            risk_score += 30
                        
                        if mint_info.get('freeze_authority'):
                            risk_factors.append("CRITICAL: Freeze authority exists")
                            risk_score += 50
                
                # Quick liquidity check
                    liquidity_info = await self.solana_client.get_liquidity_info(token_address)
                    if liquidity_info:
                        sol_liquidity = liquidity_info.get('sol_liquidity', 0)
                        if sol_liquidity < 2.0:
                            risk_factors.append("Very low liquidity")
                            risk_score += 25
                        
                        if not liquidity_info.get('lp_lock', {}).get('locked', False):
                            risk_factors.append("No liquidity lock")
                            risk_score += 35
                            
                except Exception as e:
                    risk_factors.append(f"Analysis error: {str(e)}")
                    risk_score += 20
            
            risk_level = self._get_risk_level(risk_score)
            
            return {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'safe_to_trade': risk_score < 60 and "CRITICAL" not in ' '.join(risk_factors)
            }
            
        except Exception as e:
            self.logger.error(f"Error in quick rugpull check: {e}")
            return {
                'risk_score': 100,
                'risk_level': 'CRITICAL',
                'risk_factors': [f'Check failed: {str(e)}'],
                'safe_to_trade': False
            }
    
    async def batch_analyze_rugpull(self, token_addresses: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Batch analyze rugpull risk for multiple tokens
        
        Args:
            token_addresses: List of token addresses
            
        Returns:
            Dict mapping addresses to quick assessments
        """
        results = {}
        
        # Process in batches to avoid API limits
        batch_size = 5
        for i in range(0, len(token_addresses), batch_size):
            batch = token_addresses[i:i + batch_size]
            
            # Process batch concurrently
            tasks = [self.quick_rugpull_check(address) for address in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Store results
            for address, result in zip(batch, batch_results):
                if isinstance(result, Exception):
                    results[address] = {
                        'risk_score': 100,
                        'risk_level': 'CRITICAL',
                        'risk_factors': [f'Analysis failed: {str(result)}'],
                        'safe_to_trade': False
                    }
                else:
                    results[address] = result
            
            # Delay between batches
            if i + batch_size < len(token_addresses):
                await asyncio.sleep(2)
        
        return results


class RugpullDatabase:
    """
    Database for tracking rugpull patterns and known scams
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.Database")
        self.known_rugpulls = {}
        self.risk_patterns = []
        
    def add_known_rugpull(self, token_address: str, details: Dict[str, Any]):
        """Add confirmed rugpull to database"""
        self.known_rugpulls[token_address] = {
            'timestamp': datetime.now(),
            'details': details
        }
        self.logger.warning(f"🚨 Rugpull confirmed: {token_address[:8]}...")
    
    def is_known_rugpull(self, token_address: str) -> bool:
        """Check if token is known rugpull"""
        return token_address in self.known_rugpulls
    
    def add_risk_pattern(self, pattern: Dict[str, Any]):
        """Add new risk pattern for future detection"""
        self.risk_patterns.append({
            'timestamp': datetime.now(),
            'pattern': pattern
        })
        self.logger.info("📊 New risk pattern added to database")
    
    def get_similar_patterns(self, analysis: RugpullAnalysis) -> List[Dict[str, Any]]:
        """Find similar historical patterns"""
        # This would implement pattern matching logic
        # For now, return empty list
        return []