"""
Analysis Models - Dataclasses voor analyse resultaten
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum


class AnalysisType(Enum):
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    SENTIMENT = "sentiment"
    SECURITY = "security"
    AI_PREDICTION = "ai_prediction"


class Recommendation(Enum):
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


@dataclass
class TechnicalAnalysis:
    """Technische analyse resultaten"""
    
    token_address: str
    timestamp: datetime
    
    # Price indicators
    rsi: float = 50.0  # Relative Strength Index (0-100)
    macd: float = 0.0  # MACD value
    macd_signal: float = 0.0
    bollinger_upper: float = 0.0
    bollinger_lower: float = 0.0
    bollinger_position: float = 0.5  # 0-1, where price is in Bollinger bands
    
    # Volume indicators
    volume_ratio: float = 1.0  # Current volume vs average
    volume_trend: str = "neutral"  # increasing, decreasing, neutral
    
    # Momentum indicators
    momentum_score: float = 0.0  # -100 to 100
    trend_strength: float = 0.0  # 0-100
    trend_direction: str = "sideways"  # up, down, sideways
    
    # Support/Resistance
    support_level: float = 0.0
    resistance_level: float = 0.0
"""
Analysis Models - Dataclasses voor analyse resultaten
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum


class AnalysisType(Enum):
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    SENTIMENT = "sentiment"
    SECURITY = "security"
    AI_PREDICTION = "ai_prediction"


class Recommendation(Enum):
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


@dataclass
class TechnicalAnalysis:
    """Technische analyse resultaten"""
    
    token_address: str
    timestamp: datetime
    
    # Price indicators
    rsi: float = 50.0  # Relative Strength Index (0-100)
    macd: float = 0.0  # MACD value
    macd_signal: float = 0.0
    bollinger_upper: float = 0.0
    bollinger_lower: float = 0.0
    bollinger_position: float = 0.5  # 0-1, where price is in Bollinger bands
    
    # Volume indicators
    volume_ratio: float = 1.0  # Current volume vs average
    volume_trend: str = "neutral"  # increasing, decreasing, neutral
    
    # Momentum indicators
    momentum_score: float = 0.0  # -100 to 100
    trend_strength: float = 0.0  # 0-100
    trend_direction: str = "sideways"  # up, down, sideways
    
    # Support/Resistance
    support_level: float = 0.0
    resistance_level: float = 0.0
    distance_to_support: float = 0.0  # percentage
    distance_to_resistance: float = 0.0  # percentage
    
    # Overall assessment
    fundamental_score: float = 50.0  # 0-100
    recommendation: Recommendation = Recommendation.HOLD
    confidence: float = 0.5
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        
        self._calculate_fundamental_score()
        self._determine_recommendation()
    
    def _calculate_fundamental_score(self):
        """Bereken overall fundamental score"""
        weights = {
            'team': 0.2,
            'technology': 0.25,
            'use_case': 0.2,
            'community': 0.15,
            'tokenomics': 0.2
        }
        
        tokenomics_score = (self.supply_score + self.distribution_score) / 2
        
        self.fundamental_score = (
            self.team_score * weights['team'] +
            self.technology_score * weights['technology'] +
            self.use_case_score * weights['use_case'] +
            self.community_score * weights['community'] +
            tokenomics_score * weights['tokenomics']
        )
        
        # Apply risk penalties
        risk_penalty = (self.centralization_risk + self.regulatory_risk + self.technical_risk) / 3
        self.fundamental_score *= (1 - risk_penalty / 200)  # Max 50% penalty
        
        self.fundamental_score = max(0, min(100, self.fundamental_score))
    
    def _determine_recommendation(self):
        """Bepaal aanbeveling op basis van fundamental score"""
        if self.fundamental_score >= 80:
            self.recommendation = Recommendation.STRONG_BUY
            self.confidence = 0.9
        elif self.fundamental_score >= 65:
            self.recommendation = Recommendation.BUY
            self.confidence = 0.7
        elif self.fundamental_score >= 45:
            self.recommendation = Recommendation.HOLD
            self.confidence = 0.5
        elif self.fundamental_score >= 30:
            self.recommendation = Recommendation.SELL
            self.confidence = 0.7
        else:
            self.recommendation = Recommendation.STRONG_SELL
            self.confidence = 0.9


@dataclass
class SentimentAnalysis:
    """Sentiment analyse resultaten"""
    
    token_address: str
    timestamp: datetime
    
    # Social media sentiment
    twitter_sentiment: float = 0.0  # -1 to 1
    reddit_sentiment: float = 0.0  # -1 to 1
    telegram_sentiment: float = 0.0  # -1 to 1
    discord_sentiment: float = 0.0  # -1 to 1
    
    # Sentiment metrics
    overall_sentiment: float = 0.0  # -1 to 1
    sentiment_strength: float = 0.0  # 0-1, how strong is the sentiment
    sentiment_trend: str = "neutral"  # improving, declining, neutral
    
    # Social metrics
    social_volume: int = 0  # Total mentions
    social_engagement: float = 0.0  # Engagement rate
    influencer_sentiment: float = 0.0  # Sentiment from key influencers
    
    # Fear & Greed indicators
    fear_greed_index: float = 50.0  # 0-100
    fomo_level: float = 0.0  # 0-100
    
    # News sentiment
    news_sentiment: float = 0.0  # -1 to 1
    news_volume: int = 0
    
    # Overall assessment
    sentiment_score: float = 50.0  # 0-100
    recommendation: Recommendation = Recommendation.HOLD
    confidence: float = 0.5
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        
        self._calculate_overall_sentiment()
        self._calculate_sentiment_score()
        self._determine_recommendation()
    
    def _calculate_overall_sentiment(self):
        """Bereken overall sentiment"""
        sentiments = [
            self.twitter_sentiment,
            self.reddit_sentiment,
            self.telegram_sentiment,
            self.discord_sentiment,
            self.news_sentiment
        ]
        
        # Weighted average (Twitter and Reddit have more weight)
        weights = [0.3, 0.25, 0.2, 0.15, 0.1]
        
        weighted_sentiment = sum(s * w for s, w in zip(sentiments, weights))
        self.overall_sentiment = max(-1, min(1, weighted_sentiment))
    
    def _calculate_sentiment_score(self):
        """Convert sentiment to 0-100 score"""
        # Convert -1 to 1 sentiment to 0-100 score
        base_score = (self.overall_sentiment + 1) * 50
        
        # Adjust for sentiment strength
        if self.sentiment_strength > 0.7:
            if self.overall_sentiment > 0:
                base_score += 10  # Strong positive sentiment bonus
            else:
                base_score -= 10  # Strong negative sentiment penalty
        
        # Adjust for social volume
        if self.social_volume > 1000:
            base_score += 5  # High volume bonus
        
        # Adjust for FOMO level
        if self.fomo_level > 80:
            base_score += 15  # High FOMO bonus
        elif self.fomo_level < 20:
            base_score -= 10  # Low interest penalty
        
        self.sentiment_score = max(0, min(100, base_score))
    
    def _determine_recommendation(self):
        """Bepaal aanbeveling op basis van sentiment"""
        if self.sentiment_score >= 80:
            self.recommendation = Recommendation.STRONG_BUY
            self.confidence = min(0.9, self.sentiment_strength)
        elif self.sentiment_score >= 65:
            self.recommendation = Recommendation.BUY
            self.confidence = min(0.7, self.sentiment_strength)
        elif self.sentiment_score >= 45:
            self.recommendation = Recommendation.HOLD
            self.confidence = 0.5
        elif self.sentiment_score >= 30:
            self.recommendation = Recommendation.SELL
            self.confidence = min(0.7, self.sentiment_strength)
        else:
            self.recommendation = Recommendation.STRONG_SELL
            self.confidence = min(0.9, self.sentiment_strength)


@dataclass
class AIAnalysis:
    """AI/ML analyse resultaten"""
    
    token_address: str
    timestamp: datetime
    model_version: str = "v1.0"
    
    # ML predictions
    price_prediction_1h: float = 0.0  # Predicted price change %
    price_prediction_24h: float = 0.0
    volatility_prediction: float = 0.0  # Expected volatility
    
    # Pattern recognition
    detected_patterns: List[str] = None
    pattern_confidence: float = 0.0
    historical_pattern_success_rate: float = 0.0
    
    # Risk assessment
    ml_risk_score: float = 50.0  # 0-100
    anomaly_score: float = 0.0  # 0-100, higher = more anomalous
    market_regime: str = "normal"  # bull, bear, volatile, normal
    
    # Feature importance
    top_features: Dict[str, float] = None  # Feature -> importance
    
    # Model confidence
    prediction_confidence: float = 0.5
    model_accuracy: float = 0.0  # Historical accuracy of this model
    
    # Overall assessment
    ai_score: float = 50.0  # 0-100
    recommendation: Recommendation = Recommendation.HOLD
    confidence: float = 0.5
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.detected_patterns is None:
            self.detected_patterns = []
        if self.top_features is None:
            self.top_features = {}
        
        self._calculate_ai_score()
        self._determine_recommendation()
    
    def _calculate_ai_score(self):
        """Bereken AI score op basis van predictions"""
        score = 50.0  # Neutral baseline
        
        # Price prediction contribution
        if self.price_prediction_24h > 10:  # Predicted gain > 10%
            score += min(30, self.price_prediction_24h)
        elif self.price_prediction_24h < -10:  # Predicted loss > 10%
            score += max(-30, self.price_prediction_24h)
        
        # Pattern confidence contribution
        score += self.pattern_confidence * 20
        
        # Historical success rate contribution
        score += (self.historical_pattern_success_rate - 0.5) * 40
        
        # Risk penalty
        score -= (self.ml_risk_score - 50) * 0.4
        
        # Anomaly penalty
        if self.anomaly_score > 70:
            score -= 20
        
        # Model accuracy bonus
        score += (self.model_accuracy - 0.5) * 20
        
        self.ai_score = max(0, min(100, score))
    
    def _determine_recommendation(self):
        """Bepaal aanbeveling op basis van AI analysis"""
        # Base recommendation on AI score
        if self.ai_score >= 80:
            self.recommendation = Recommendation.STRONG_BUY
        elif self.ai_score >= 65:
            self.recommendation = Recommendation.BUY
        elif self.ai_score >= 45:
            self.recommendation = Recommendation.HOLD
        elif self.ai_score >= 30:
            self.recommendation = Recommendation.SELL
        else:
            self.recommendation = Recommendation.STRONG_SELL
        
        # Adjust confidence based on model metrics
        base_confidence = self.prediction_confidence
        
        # Boost confidence for strong patterns
        if self.pattern_confidence > 0.8:
            base_confidence += 0.1
        
        # Boost confidence for high model accuracy
        if self.model_accuracy > 0.7:
            base_confidence += 0.1
        
        # Reduce confidence for high anomaly score
        if self.anomaly_score > 70:
            base_confidence -= 0.2
        
        self.confidence = max(0.1, min(0.95, base_confidence))


@dataclass
class CompositeAnalysis:
    """Samengestelde analyse van alle analyse types"""
    
    token_address: str
    timestamp: datetime
    
    # Component analyses
    technical: Optional[TechnicalAnalysis] = None
    fundamental: Optional[FundamentalAnalysis] = None
    sentiment: Optional[SentimentAnalysis] = None
    security: Optional[Dict] = None  # From SecurityAnalysis model
    ai: Optional[AIAnalysis] = None
    
    # Composite scores
    composite_score: float = 50.0  # 0-100
    composite_confidence: float = 0.5
    
    # Final recommendation
    final_recommendation: Recommendation = Recommendation.HOLD
    recommendation_reasons: List[str] = None
    
    # Risk assessment
    overall_risk_level: str = "medium"
    risk_factors: List[str] = None
    
    # Investment thesis
    bull_case: List[str] = None
    bear_case: List[str] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.recommendation_reasons is None:
            self.recommendation_reasons = []
        if self.risk_factors is None:
            self.risk_factors = []
        if self.bull_case is None:
            self.bull_case = []
        if self.bear_case is None:
            self.bear_case = []
        
        self._calculate_composite_score()
        self._determine_final_recommendation()
        self._generate_investment_thesis()
    
    def _calculate_composite_score(self):
        """Bereken composite score van alle analyses"""
        scores = []
        weights = []
        confidences = []
        
        if self.technical:
            scores.append(self.technical.technical_score)
            weights.append(0.25)
            confidences.append(self.technical.confidence)
        
        if self.fundamental:
            scores.append(self.fundamental.fundamental_score)
            weights.append(0.20)
            confidences.append(self.fundamental.confidence)
        
        if self.sentiment:
            scores.append(self.sentiment.sentiment_score)
            weights.append(0.15)
            confidences.append(self.sentiment.confidence)
        
        if self.ai:
            scores.append(self.ai.ai_score)
            weights.append(0.30)
            confidences.append(self.ai.confidence)
        
        if self.security:
            # Convert security score (lower is better for security)
            security_score = 100 - (self.security.get('honeypot_score', 0) + 
                                  self.security.get('rugpull_risk_score', 0)) / 2
            scores.append(max(0, security_score))
            weights.append(0.10)
            confidences.append(0.8)  # High confidence in security analysis
        
        if scores:
            # Normalize weights
            total_weight = sum(weights)
            normalized_weights = [w / total_weight for w in weights]
            
            # Calculate weighted score
            self.composite_score = sum(s * w for s, w in zip(scores, normalized_weights))
            
            # Calculate composite confidence
            self.composite_confidence = sum(c * w for c, w in zip(confidences, normalized_weights))
        
        self.composite_score = max(0, min(100, self.composite_score))
        self.composite_confidence = max(0.1, min(0.95, self.composite_confidence))
    
    def _determine_final_recommendation(self):
        """Bepaal finale aanbeveling"""
        # Base recommendation on composite score
        if self.composite_score >= 80:
            self.final_recommendation = Recommendation.STRONG_BUY
        elif self.composite_score >= 65:
            self.final_recommendation = Recommendation.BUY
        elif self.composite_score >= 45:
            self.final_recommendation = Recommendation.HOLD
        elif self.composite_score >= 30:
            self.final_recommendation = Recommendation.SELL
        else:
            self.final_recommendation = Recommendation.STRONG_SELL
        
        # Security override - never recommend buy if security is bad
        if self.security:
            if (self.security.get('is_honeypot', False) or 
                self.security.get('honeypot_score', 0) > 50 or
                self.security.get('rugpull_risk_score', 0) > 80):
                self.final_recommendation = Recommendation.STRONG_SELL
                self.recommendation_reasons.append("Critical security risks detected")
        
        # Generate recommendation reasons
        self._generate_recommendation_reasons()
    
    def _generate_recommendation_reasons(self):
        """Genereer redenen voor aanbeveling"""
        self.recommendation_reasons = []
        
        if self.technical and self.technical.technical_score > 70:
            self.recommendation_reasons.append(
                f"Strong technical indicators (score: {self.technical.technical_score:.0f})"
            )
        
        if self.sentiment and self.sentiment.sentiment_score > 70:
            self.recommendation_reasons.append(
                f"Positive market sentiment (score: {self.sentiment.sentiment_score:.0f})"
            )
        
        if self.ai and self.ai.ai_score > 70:
            self.recommendation_reasons.append(
                f"AI model predicts positive outcome (confidence: {self.ai.confidence:.1%})"
            )
        
        if self.fundamental and self.fundamental.fundamental_score > 70:
            self.recommendation_reasons.append(
                f"Strong fundamentals (score: {self.fundamental.fundamental_score:.0f})"
            )
        
        # Add negative reasons for sell recommendations
        if self.final_recommendation in [Recommendation.SELL, Recommendation.STRONG_SELL]:
            if self.security:
                honeypot_score = self.security.get('honeypot_score', 0)
                if honeypot_score > 30:
                    self.recommendation_reasons.append(f"High honeypot risk ({honeypot_score:.0f}%)")
    
    def _generate_investment_thesis(self):
        """Genereer investment thesis"""
        # Bull case
        if self.technical and self.technical.technical_score > 60:
            self.bull_case.append("Strong technical momentum")
        
        if self.sentiment and self.sentiment.overall_sentiment > 0.3:
            self.bull_case.append("Positive community sentiment")
        
        if self.ai and self.ai.price_prediction_24h > 20:
            self.bull_case.append(f"AI predicts {self.ai.price_prediction_24h:.0f}% price increase")
        
        # Bear case
        if self.security:
            if self.security.get('rugpull_risk_score', 0) > 60:
                self.bear_case.append("High rugpull risk detected")
            
            if not self.security.get('liquidity_locked', True):
                self.bear_case.append("Liquidity not locked")
        
        if self.technical and self.technical.technical_score < 40:
            self.bear_case.append("Weak technical indicators")
        
        if self.sentiment and self.sentiment.overall_sentiment < -0.3:
            self.bear_case.append("Negative market sentiment")
    
    def should_invest(self, min_score: float = 65, min_confidence: float = 0.6) -> bool:
        """Bepaal of investeren aanbevolen wordt"""
        return (self.composite_score >= min_score and 
                self.composite_confidence >= min_confidence and
                self.final_recommendation in [Recommendation.BUY, Recommendation.STRONG_BUY])
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Verkrijg samenvatting van analyse"""
        return {
            'token_address': self.token_address,
            'composite_score': self.composite_score,
            'composite_confidence': self.composite_confidence,
            'final_recommendation': self.final_recommendation.value,
            'recommendation_reasons': self.recommendation_reasons,
            'overall_risk_level': self.overall_risk_level,
            'bull_case': self.bull_case,
            'bear_case': self.bear_case,
            'analysis_timestamp': self.timestamp.isoformat(),
            'component_scores': {
                'technical': self.technical.technical_score if self.technical else None,
                'fundamental': self.fundamental.fundamental_score if self.fundamental else None,
                'sentiment': self.sentiment.sentiment_score if self.sentiment else None,
                'ai': self.ai.ai_score if self.ai else None,
                'security': 100 - (self.security.get('honeypot_score', 0) + 
                                 self.security.get('rugpull_risk_score', 0)) / 2 if self.security else None
            }
        } assessment
    technical_score: float = 50.0  # 0-100
    recommendation: Recommendation = Recommendation.HOLD
    confidence: float = 0.5
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        
        self._calculate_technical_score()
        self._determine_recommendation()
    
    def _calculate_technical_score(self):
        """Bereken overall technical score"""
        score = 50.0  # Neutral baseline
        
        # RSI contribution
        if self.rsi < 30:  # Oversold
            score += 20
        elif self.rsi > 70:  # Overbought
            score -= 20
        else:
            score += (50 - abs(self.rsi - 50)) / 5  # Closer to 50 is better
        
        # MACD contribution
        if self.macd > self.macd_signal:
            score += 10
        else:
            score -= 10
        
        # Volume contribution
        if self.volume_ratio > 1.5:  # High volume
            score += 15
        elif self.volume_ratio < 0.5:  # Low volume
            score -= 10
        
        # Momentum contribution
        score += self.momentum_score * 0.2
        
        # Trend strength contribution
        if self.trend_direction == "up":
            score += self.trend_strength * 0.3
        elif self.trend_direction == "down":
            score -= self.trend_strength * 0.3
        
        self.technical_score = max(0, min(100, score))
    
    def _determine_recommendation(self):
        """Bepaal aanbeveling op basis van technical score"""
        if self.technical_score >= 80:
            self.recommendation = Recommendation.STRONG_BUY
            self.confidence = 0.9
        elif self.technical_score >= 65:
            self.recommendation = Recommendation.BUY
            self.confidence = 0.7
        elif self.technical_score >= 45:
            self.recommendation = Recommendation.HOLD
            self.confidence = 0.5
        elif self.technical_score >= 30:
            self.recommendation = Recommendation.SELL
            self.confidence = 0.7
        else:
            self.recommendation = Recommendation.STRONG_SELL
            self.confidence = 0.9


@dataclass
class FundamentalAnalysis:
    """Fundamentele analyse resultaten"""
    
    token_address: str
    timestamp: datetime
    
    # Project fundamentals
    team_score: float = 50.0  # 0-100
    technology_score: float = 50.0  # 0-100
    use_case_score: float = 50.0  # 0-100
    community_score: float = 50.0  # 0-100
    
    # Tokenomics
    supply_score: float = 50.0  # How good is the supply model
    distribution_score: float = 50.0  # How well distributed are tokens
    inflation_rate: float = 0.0  # Annual inflation percentage
    
    # Market metrics
    holder_growth_rate: float = 0.0  # Daily holder growth
    transaction_growth_rate: float = 0.0  # Daily transaction growth
    liquidity_score: float = 50.0  # Liquidity quality score
    
    # Risk factors
    centralization_risk: float = 50.0  # 0-100, higher is more centralized
    regulatory_risk: float = 50.0  # 0-100, higher is more risk
    technical_risk: float = 50.0  # 0-100, smart contract risks
    
    # Overall