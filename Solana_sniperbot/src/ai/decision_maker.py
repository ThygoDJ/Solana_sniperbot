"""
AI Decision Maker - Makes intelligent trading decisions
Gebruikt machine learning en heuristics voor investment beslissingen
"""

import logging
import time
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import asdict
import numpy as np

from ..models.config import BotConfig
from ..models.token import TokenInfo


class AIDecisionMaker:
    """
    AI-powered beslissingsmaker voor trading
    
    Features:
    - Multi-factor analysis
    - Risk-adjusted scoring
    - Pattern recognition
    - Adaptive learning (future)
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config: Optional[BotConfig] = None
        
        # Decision weights (kunnen worden aangepast op basis van performance)
        self.weights = {
            'security_score': 0.35,      # Security is most important
            'liquidity_score': 0.20,     # Liquidity for exit ability
            'timing_score': 0.15,        # Market timing
            'momentum_score': 0.15,      # Price momentum
            'fundamentals_score': 0.10,  # Basic fundamentals
            'sentiment_score': 0.05,     # Market sentiment
        }
        
        # Historical performance tracking
        self.decision_history: List[Dict] = []
        self.performance_metrics = {
            'total_decisions': 0,
            'positive_outcomes': 0,
            'negative_outcomes': 0,
            'accuracy': 0.0,
            'avg_confidence': 0.0,
        }
        
        # Adaptive thresholds
        self.dynamic_thresholds = {
            'min_confidence': 0.7,
            'max_risk_tolerance': 60.0,
            'momentum_threshold': 0.1,
        }
        
    def configure(self, config: BotConfig):
        """Configureer AI met bot settings"""
        self.config = config
        
        # Adjust weights based on trading mode
        if config.trading_mode.value == 'live':
            # More conservative for live trading
            self.weights['security_score'] = 0.45
            self.weights['liquidity_score'] = 0.25
            self.dynamic_thresholds['min_confidence'] = 0.8
        
        self.logger.info("✅ AI Decision Maker configured")
    
    def should_invest(self, token_info: TokenInfo, security_result: Dict) -> Dict:
        """Hoofdfunctie - bepaal of er geïnvesteerd moet worden"""
        try:
            start_time = time.time()
            
            # Bereken alle scores
            scores = self._calculate_all_scores(token_info, security_result)
            
            # Gewogen totaalscore
            weighted_score = self._calculate_weighted_score(scores)
            
            # Bepaal confidence level
            confidence = self._calculate_confidence(scores, security_result)
            
            # Finale beslissing
            decision = self._make_final_decision(weighted_score, confidence, security_result)
            
            # Log decision
            decision_record = {
                'timestamp': time.time(),
                'token_address': token_info.address,
                'token_symbol': token_info.symbol,
                'scores': scores,
                'weighted_score': weighted_score,
                'confidence': confidence,
                'decision': decision['decision'],
                'reason': decision['reason'],
                'processing_time': time.time() - start_time,
            }
            
            self.decision_history.append(decision_record)
            self.performance_metrics['total_decisions'] += 1
            self.performance_metrics['avg_confidence'] = self._update_avg_confidence(confidence)
            
            # Return result
            result = {
                'decision': decision['decision'],
                'confidence': confidence,
                'reason': decision['reason'],
                'scores': scores,
                'weighted_score': weighted_score,
                'processing_time': decision_record['processing_time'],
            }
            
            self.logger.debug(f"🧠 AI Decision for {token_info.symbol}: {decision['decision']} ({confidence:.2f})")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in AI decision making: {e}")
            return {
                'decision': False,
                'confidence': 0.0,
                'reason': f'AI analysis failed: {str(e)}',
                'scores': {},
                'weighted_score': 0.0,
                'processing_time': 0.0,
            }
    
    def _calculate_all_scores(self, token_info: TokenInfo, security_result: Dict) -> Dict:
        """Bereken alle component scores"""
        scores = {}
        
        # Security Score (inverse of risk)
        scores['security_score'] = self._calculate_security_score(security_result)
        
        # Liquidity Score
        scores['liquidity_score'] = self._calculate_liquidity_score(security_result)
        
        # Timing Score
        scores['timing_score'] = self._calculate_timing_score(token_info)
        
        # Momentum Score
        scores['momentum_score'] = self._calculate_momentum_score(token_info)
        
        # Fundamentals Score
        scores['fundamentals_score'] = self._calculate_fundamentals_score(token_info, security_result)
        
        # Sentiment Score
        scores['sentiment_score'] = self._calculate_sentiment_score(token_info)
        
        return scores
    
    def _calculate_security_score(self, security_result: Dict) -> float:
        """Bereken security score (0-100, hoger is beter)"""
        try:
            # Inverse van overall risk score
            overall_risk = security_result.get('overall_risk_score', 100.0)
            security_score = 100.0 - overall_risk
            
            # Extra penalties voor specifieke risico's
            honeypot_score = security_result.get('honeypot_score', 0.0)
            if honeypot_score > 50:
                security_score *= 0.5  # Halveer score bij hoog honeypot risico
            
            # Bonus voor geverifieerd contract
            if security_result.get('contract_verified', False):
                security_score = min(security_score * 1.1, 100.0)
            
            return max(security_score, 0.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating security score: {e}")
            return 0.0
    
    def _calculate_liquidity_score(self, security_result: Dict) -> float:
        """Bereken liquidity score"""
        try:
            liquidity_analysis = security_result.get('liquidity_analysis', {})
            
            score = 50.0  # Base score
            
            # Liquidity amount score
            liquidity_usd = liquidity_analysis.get('total_liquidity_usd', 0.0)
            if liquidity_usd > 50000:
                score += 30.0
            elif liquidity_usd > 20000:
                score += 20.0
            elif liquidity_usd > 5000:
                score += 10.0
            else:
                score -= 20.0  # Low liquidity penalty
            
            # Liquidity lock bonus
            if liquidity_analysis.get('liquidity_locked', False):
                lock_days = liquidity_analysis.get('lock_duration_days', 0)
                if lock_days > 30:
                    score += 20.0
                elif lock_days > 7:
                    score += 10.0
                else:
                    score += 5.0
            else:
                score -= 15.0  # No lock penalty
            
            return min(max(score, 0.0), 100.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating liquidity score: {e}")
            return 30.0  # Conservative default
    
    def _calculate_timing_score(self, token_info: TokenInfo) -> float:
        """Bereken timing score gebaseerd op token age - OPTIMIZED FOR ULTRA-EARLY DETECTION"""
        try:
            age_seconds = time.time() - token_info.created_at
            age_minutes = age_seconds / 60
            
            # PREMIUM SCORE voor eerste 4 seconden (ultra-early detection)
            if age_seconds <= 4:
                return 100.0  # Maximum score voor eerste 4 seconden
            elif age_seconds <= 10:
                return 95.0   # Nog steeds excellent voor eerste 10 seconden
            elif age_seconds <= 30:
                return 90.0   # Zeer goed voor eerste 30 seconden
            elif age_minutes <= 2:
                return 85.0   # Goed voor eerste 2 minuten
            elif age_minutes <= 5:
                return 75.0   # Redelijk voor eerste 5 minuten
            elif age_minutes <= 15:
                return 60.0   # Acceptabel voor eerste 15 minuten
            elif age_minutes <= 60:
                return 40.0   # Matig voor eerste uur
            else:
                return 20.0   # Laag voor oudere tokens
            
        except Exception as e:
            self.logger.error(f"Error calculating timing score: {e}")
            return 40.0
    
    def _calculate_momentum_score(self, token_info: TokenInfo) -> float:
        """Bereken momentum score (placeholder - zou echte price data gebruiken)"""
        try:
            # In productie zou je hier echte prijs data analyseren
            # Voor nu: basis scoring op beschikbare data
            
            score = 50.0  # Neutral base
            
            # Newer tokens krijgen momentum bonus (assumption of early discovery)
            age_seconds = time.time() - token_info.created_at
            age_minutes = age_seconds / 60
            
            # ULTRA-HIGH momentum bonus voor brand new tokens
            if age_seconds <= 5:
                score += 40.0  # Maximum momentum bonus
            elif age_seconds <= 30:
                score += 30.0
            elif age_minutes <= 2:
                score += 20.0
            elif age_minutes <= 10:
                score += 10.0
            
            # Token met locked liquidity krijgt vertrouwen bonus
            if token_info.liquidity_locked:
                score += 15.0
            
            return min(score, 100.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating momentum score: {e}")
            return 50.0
    
    def _calculate_fundamentals_score(self, token_info: TokenInfo, security_result: Dict) -> float:
        """Bereken fundamentals score"""
        try:
            score = 50.0  # Base score
            
            # Holder distribution
            holder_analysis = security_result.get('holder_analysis', {})
            whale_risk = holder_analysis.get('whale_risk', 'High')
            
            if whale_risk == 'Low':
                score += 25.0
            elif whale_risk == 'Medium':
                score += 10.0
            else:  # High
                score -= 15.0
            
            # Total holders count
            total_holders = holder_analysis.get('total_holders', 0)
            if total_holders > 1000:
                score += 15.0
            elif total_holders > 500:
                score += 10.0
            elif total_holders > 100:
                score += 5.0
            else:
                score -= 10.0
            
            # Token supply analysis
            if token_info.total_supply > 0:
                # Prefer reasonable supply amounts
                supply_billions = token_info.total_supply / 1_000_000_000
                if 0.1 <= supply_billions <= 100:  # 100M to 100B tokens
                    score += 10.0
                elif supply_billions > 1000:  # Too many tokens
                    score -= 10.0
            
            return min(max(score, 0.0), 100.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating fundamentals score: {e}")
            return 40.0
    
    def _calculate_sentiment_score(self, token_info: TokenInfo) -> float:
        """Bereken sentiment score (placeholder)"""
        try:
            # In productie zou je hier social media sentiment analyseren
            # Voor nu: basis scoring op token naam/symbol
            
            score = 50.0  # Neutral
            
            # Positieve woorden in naam/symbol
            positive_words = ['moon', 'rocket', 'safe', 'gem', 'diamond', 'gold']
            negative_words = ['scam', 'rug', 'fake', 'ponzi', 'honeypot']
            
            name_lower = token_info.name.lower()
            symbol_lower = token_info.symbol.lower()
            text = f"{name_lower} {symbol_lower}"
            
            for word in positive_words:
                if word in text:
                    score += 5.0
            
            for word in negative_words:
                if word in text:
                    score -= 20.0
            
            # Check voor generieke namen (meestal minder interessant)
            generic_patterns = ['token', 'coin', 'finance', 'defi']
            for pattern in generic_patterns:
                if pattern in name_lower:
                    score -= 5.0
            
            return min(max(score, 0.0), 100.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating sentiment score: {e}")
            return 50.0
    
    def _calculate_weighted_score(self, scores: Dict) -> float:
        """Bereken gewogen totaalscore"""
        try:
            weighted_score = 0.0
            total_weight = 0.0
            
            for score_type, score_value in scores.items():
                weight = self.weights.get(score_type, 0.0)
                weighted_score += score_value * weight
                total_weight += weight
            
            # Normalize
            if total_weight > 0:
                weighted_score = weighted_score / total_weight
            
            return min(max(weighted_score, 0.0), 100.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating weighted score: {e}")
            return 0.0
    
    def _calculate_confidence(self, scores: Dict, security_result: Dict) -> float:
        """Bereken confidence level van beslissing"""
        try:
            # Base confidence van score consistentie
            score_values = list(scores.values())
            if not score_values:
                return 0.0
            
            score_std = np.std(score_values) if len(score_values) > 1 else 0.0
            score_mean = np.mean(score_values)
            
            # Lower standard deviation = higher confidence
            consistency_factor = max(0.0, 1.0 - (score_std / 50.0))  # Normalize to 0-1
            
            # Base confidence van gemiddelde score
            base_confidence = score_mean / 100.0
            
            # Security confidence factor
            security_confidence = 1.0
            if not security_result.get('safe_to_trade', True):
                security_confidence = 0.3
            elif security_result.get('overall_risk_score', 0.0) > 70:
                security_confidence = 0.5
            
            # Combine factors
            confidence = base_confidence * consistency_factor * security_confidence
            
            return min(max(confidence, 0.0), 1.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating confidence: {e}")
            return 0.0
    
    def _make_final_decision(self, weighted_score: float, confidence: float, security_result: Dict) -> Dict:
        """Maak finale invest/skip beslissing"""
        try:
            # Hard stops
            if not security_result.get('safe_to_trade', True):
                return {
                    'decision': False,
                    'reason': 'Security analysis flagged as unsafe'
                }
            
            if security_result.get('honeypot_score', 0.0) > 80:
                return {
                    'decision': False,
                    'reason': 'High honeypot risk detected'
                }
            
            # Confidence threshold
            min_confidence = self.config.min_ai_confidence if self.config else 0.7
            if confidence < min_confidence:
                return {
                    'decision': False,
                    'reason': f'Low confidence ({confidence:.2f} < {min_confidence})'
                }
            
            # Score threshold (adaptive)
            min_score = self._get_adaptive_score_threshold()
            if weighted_score < min_score:
                return {
                    'decision': False,
                    'reason': f'Low weighted score ({weighted_score:.1f} < {min_score})'
                }
            
            # Positive decision
            return {
                'decision': True,
                'reason': f'Strong signals: Score {weighted_score:.1f}, Confidence {confidence:.2f}'
            }
            
        except Exception as e:
            self.logger.error(f"Error in final decision making: {e}")
            return {
                'decision': False,
                'reason': f'Decision making failed: {str(e)}'
            }
    
    def _get_adaptive_score_threshold(self) -> float:
        """Adaptieve score threshold gebaseerd op recente performance"""
        base_threshold = 60.0  # Base minimum score
        
        # Adjust based on recent performance
        if len(self.decision_history) > 10:
            recent_decisions = self.decision_history[-10:]
            
            # If recent accuracy is low, be more conservative
            recent_accuracy = self._calculate_recent_accuracy(recent_decisions)
            if recent_accuracy < 0.5:
                base_threshold += 10.0  # Raise threshold
            elif recent_accuracy > 0.8:
                base_threshold -= 5.0   # Lower threshold slightly
        
        return max(base_threshold, 50.0)  # Never go below 50
    
    def _calculate_recent_accuracy(self, recent_decisions: List[Dict]) -> float:
        """Bereken recente accuracy (placeholder - zou outcome tracking nodig hebben)"""
        # In productie zou je hier echte outcomes tracken
        # Voor nu: return neutral accuracy
        return 0.6
    
    def _update_avg_confidence(self, new_confidence: float) -> float:
        """Update rolling average confidence"""
        current_avg = self.performance_metrics['avg_confidence']
        total_decisions = self.performance_metrics['total_decisions']
        
        # Weighted average with more weight on recent decisions
        if total_decisions == 1:
            return new_confidence
        else:
            return (current_avg * 0.9) + (new_confidence * 0.1)
    
    # Rest van de methoden blijven hetzelfde...
    def update_decision_outcome(self, token_address: str, outcome: str, profit_percentage: float):
        """Update decision outcome voor learning"""
        try:
            # Vind de originele beslissing
            for decision in reversed(self.decision_history):
                if decision['token_address'] == token_address:
                    decision['outcome'] = outcome
                    decision['profit_percentage'] = profit_percentage
                    decision['outcome_time'] = time.time()
                    
                    # Update performance metrics
                    if outcome == 'profit':
                        self.performance_metrics['positive_outcomes'] += 1
                    elif outcome == 'loss':
                        self.performance_metrics['negative_outcomes'] += 1
                    
                    # Recalculate accuracy
                    total_outcomes = (self.performance_metrics['positive_outcomes'] + 
                                    self.performance_metrics['negative_outcomes'])
                    if total_outcomes > 0:
                        self.performance_metrics['accuracy'] = (
                            self.performance_metrics['positive_outcomes'] / total_outcomes
                        )
                    
                    self.logger.info(f"📊 Updated outcome for {token_address}: {outcome} ({profit_percentage:+.1f}%)")
                    break
                    
        except Exception as e:
            self.logger.error(f"Error updating decision outcome: {e}")
    
    def get_performance_report(self) -> Dict:
        """Verkrijg performance rapport"""
        try:
            report = {
                'total_decisions': self.performance_metrics['total_decisions'],
                'positive_outcomes': self.performance_metrics['positive_outcomes'],
                'negative_outcomes': self.performance_metrics['negative_outcomes'],
                'accuracy': self.performance_metrics['accuracy'],
                'avg_confidence': self.performance_metrics['avg_confidence'],
            }
            
            # Analyse decision patterns
            if self.decision_history:
                # Most common reasons
                reasons = {}
                for decision in self.decision_history:
                    reason = decision.get('reason', 'Unknown')
                    reasons[reason] = reasons.get(reason, 0) + 1
                
                report['common_rejection_reasons'] = dict(sorted(reasons.items(), key=lambda x: x[1], reverse=True)[:5])
                
                # Average scores
                all_scores = {}
                for decision in self.decision_history:
                    scores = decision.get('scores', {})
                    for score_type, score_value in scores.items():
                        if score_type not in all_scores:
                            all_scores[score_type] = []
                        all_scores[score_type].append(score_value)
                
                avg_scores = {}
                for score_type, score_list in all_scores.items():
                    if score_list:
                        avg_scores[score_type] = sum(score_list) / len(score_list)
                
                report['average_scores'] = avg_scores
                
                # Processing time statistics
                processing_times = [d.get('processing_time', 0) for d in self.decision_history]
                if processing_times:
                    report['avg_processing_time'] = sum(processing_times) / len(processing_times)
                    report['max_processing_time'] = max(processing_times)
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating performance report: {e}")
            return {'error': str(e)}