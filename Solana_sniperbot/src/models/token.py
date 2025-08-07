"""
Token Models - Dataclasses voor token informatie
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class TokenStatus(Enum):
    DISCOVERED = "discovered"
    ANALYZING = "analyzing" 
    APPROVED = "approved"
    REJECTED = "rejected"
    TRADING = "trading"
    SOLD = "sold"


class Platform(Enum):
    RAYDIUM = "raydium"
    PUMPFUN = "pumpfun"
    ORCA = "orca"
    JUPITER = "jupiter"
    UNKNOWN = "unknown"


@dataclass
class TokenInfo:
    """Basis token informatie"""
    
    # Basic info
    address: str
    symbol: str
    name: str = ""
    decimals: int = 9
    
    # Discovery info
    discovered_at: datetime = None
    platform: Platform = Platform.UNKNOWN
    status: TokenStatus = TokenStatus.DISCOVERED
    
    # Market data
    price_usd: float = 0.0
    price_sol: float = 0.0
    market_cap: float = 0.0
    volume_24h: float = 0.0
    liquidity_usd: float = 0.0
    
    # Technical data
    total_supply: float = 0.0
    circulating_supply: float = 0.0
    holder_count: int = 0
    
    # Platform specific
    pool_address: Optional[str] = None
    creator_address: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.discovered_at is None:
            self.discovered_at = datetime.now()
        if self.metadata is None:
            self.metadata = {}
    
    def get_market_cap_category(self) -> str:
        """Categoriseer op basis van market cap"""
        if self.market_cap < 10000:
            return "micro"
        elif self.market_cap < 100000:
            return "small"
        elif self.market_cap < 1000000:
            return "medium"
        else:
            return "large"
    
    def get_age_hours(self) -> float:
        """Verkrijg leeftijd in uren sinds discovery"""
        if self.discovered_at:
            return (datetime.now() - self.discovered_at).total_seconds() / 3600
        return 0.0


@dataclass 
class TokenMetrics:
    """Uitgebreide token metrics voor analyse"""
    
    token_address: str
    timestamp: datetime
    
    # Price metrics
    price_change_1h: float = 0.0
    price_change_24h: float = 0.0
    volume_change_24h: float = 0.0
    
    # Liquidity metrics
    liquidity_sol: float = 0.0
    liquidity_usdc: float = 0.0
    liquidity_locked_percentage: float = 0.0
    
    # Holder metrics
    holder_count: int = 0
    top_10_holder_percentage: float = 0.0
    whale_activity_score: float = 0.0
    
    # Trading metrics
    buy_count_1h: int = 0
    sell_count_1h: int = 0
    buy_sell_ratio: float = 0.0
    unique_traders_1h: int = 0
    
    # Social metrics
    social_mentions: int = 0
    sentiment_score: float = 0.0
    
    # Technical indicators
    rsi: float = 50.0
    volume_profile_score: float = 0.0
    momentum_score: float = 0.0
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def calculate_composite_score(self) -> float:
        """Bereken samengestelde score voor token"""
        # Gewogen gemiddelde van verschillende metrics
        weights = {
            'liquidity': 0.3,
            'holder_distribution': 0.2,
            'trading_activity': 0.2,
            'momentum': 0.15,
            'sentiment': 0.15
        }
        
        # Normaliseer metrics naar 0-1 schaal
        liquidity_score = min(self.liquidity_usdc / 10000, 1.0)
        holder_score = max(0, 1.0 - (self.top_10_holder_percentage / 100))
        trading_score = min(self.unique_traders_1h / 100, 1.0)
        momentum_score = max(0, min(self.momentum_score / 100, 1.0))
        sentiment_score = max(0, (self.sentiment_score + 1) / 2)  # -1 to 1 -> 0 to 1
        
        composite = (
            liquidity_score * weights['liquidity'] +
            holder_score * weights['holder_distribution'] +
            trading_score * weights['trading_activity'] + 
            momentum_score * weights['momentum'] +
            sentiment_score * weights['sentiment']
        )
        
        return composite


@dataclass
class SecurityAnalysis:
    """Security analyse resultaten"""
    
    token_address: str
    analysis_time: datetime
    
    # Honeypot analysis
    is_honeypot: bool = False
    honeypot_score: float = 0.0  # 0-100, hoger = meer risico
    can_sell: bool = True
    
    # Rugpull analysis  
    rugpull_risk_score: float = 0.0  # 0-100, hoger = meer risico
    liquidity_locked: bool = False
    mint_disabled: bool = False
    freeze_disabled: bool = False
    
    # Contract analysis
    is_verified: bool = False
    has_malicious_functions: bool = False
    ownership_renounced: bool = False
    
    # Holder analysis
    creator_balance: float = 0.0
    top_holder_percentage: float = 0.0
    suspicious_transactions: int = 0
    
    # Overall assessment
    overall_risk_level: str = "unknown"  # low, medium, high, critical
    risk_factors: list = None
    
    def __post_init__(self):
        if self.analysis_time is None:
            self.analysis_time = datetime.now()
        if self.risk_factors is None:
            self.risk_factors = []
        
        # Calculate overall risk level
        self._calculate_risk_level()
    
    def _calculate_risk_level(self):
        """Bereken overall risk level"""
        risk_score = 0
        
        if self.is_honeypot:
            risk_score += 50
        
        risk_score += self.honeypot_score * 0.3
        risk_score += self.rugpull_risk_score * 0.4
        
        if not self.liquidity_locked:
            risk_score += 20
        
        if not self.mint_disabled:
            risk_score += 15
        
        if self.top_holder_percentage > 50:
            risk_score += 25
        
        if self.has_malicious_functions:
            risk_score += 40
        
        # Determine risk level
        if risk_score >= 80:
            self.overall_risk_level = "critical"
        elif risk_score >= 60:
            self.overall_risk_level = "high"  
        elif risk_score >= 30:
            self.overall_risk_level = "medium"
        else:
            self.overall_risk_level = "low"
    
    def is_safe_to_trade(self, max_honeypot_score: float = 20.0, max_rugpull_risk: float = 60.0) -> bool:
        """Controleer of token veilig is om te traden"""
        if self.is_honeypot:
            return False
        
        if self.honeypot_score > max_honeypot_score:
            return False
            
        if self.rugpull_risk_score > max_rugpull_risk:
            return False
        
        if self.overall_risk_level in ["critical", "high"]:
            return False
        
        return True# Leeg voorbeeldbestand
