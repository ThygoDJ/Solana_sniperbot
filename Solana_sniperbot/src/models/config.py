"""
Configuration Models - Dataclasses voor bot configuratie
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TradingMode(Enum):
    PAPER_TRADING = "paper_trading"
    LIVE_TRADING = "live_trading"


@dataclass
class BotConfig:
    """Hoofdconfiguratie voor de bot"""
    
    # Trading mode
    trading_mode: TradingMode = TradingMode.PAPER_TRADING
    
    # Wallet settings
    wallet_private_key: Optional[str] = None
    
    # Paper trading settings
    paper_trading_balance: float = 10.0
    
    # Trading parameters
    investment_amount_sol: float = 0.1
    slippage_tolerance: float = 5.0
    take_profit_percentage: float = 50.0
    stop_loss_percentage: float = -30.0
    max_concurrent_positions: int = 5
    
    # Network settings
    rpc_endpoint: str = "https://api.mainnet-beta.solana.com"
    
    # Security settings
    max_honeypot_score: float = 20.0
    max_rugpull_risk: float = 60.0
    min_ai_confidence: float = 0.7
    
    # Monitoring settings
    scan_interval_seconds: int = 10
    position_monitor_interval: int = 10
    
    # Risk management
    daily_loss_limit_multiplier: float = 10.0  # Max 10x investment per day
    
    def validate(self) -> bool:
        """Valideer configuratie"""
        if self.investment_amount_sol <= 0:
            return False
        if self.paper_trading_balance <= 0:
            return False
        if self.take_profit_percentage <= 0:
            return False
        if self.stop_loss_percentage >= 0:
            return False
        if self.max_concurrent_positions <= 0:
            return False
        return True
    
    def get_daily_loss_limit(self) -> float:
        """Bereken dagelijkse verlies limiet"""
        return self.investment_amount_sol * self.daily_loss_limit_multiplier


@dataclass
class SecurityConfig:
    """Security gerelateerde configuratie"""
    
    honeypot_check_enabled: bool = True
    rugpull_check_enabled: bool = True
    contract_verification_enabled: bool = True
    
    # Thresholds
    max_honeypot_score: float = 20.0
    max_rugpull_risk: float = 60.0
    min_liquidity_usd: float = 1000.0
    max_holder_concentration: float = 50.0  # Max % tokens held by top holders
    
    # Timeout settings
    security_check_timeout: int = 30  # seconds


@dataclass
class AIConfig:
    """AI/ML gerelateerde configuratie"""
    
    ai_enabled: bool = True
    min_confidence: float = 0.7
    use_pattern_analysis: bool = True
    use_sentiment_analysis: bool = True
    
    # Model settings
    model_update_interval: int = 3600  # seconds
    training_data_limit: int = 1000  # max training samples


@dataclass
class MonitoringConfig:
    """Monitoring gerelateerde configuratie"""
    
    platforms_to_monitor: list = None
    scan_interval: int = 10  # seconds
    max_tokens_per_scan: int = 50
    
    # Platform specific
    raydium_enabled: bool = True
    pumpfun_enabled: bool = True
    
    # Filters
    min_market_cap: float = 1000.0  # USD
    max_market_cap: float = 1000000.0  # USD
    min_volume_24h: float = 500.0  # USD
    
    def __post_init__(self):
        if self.platforms_to_monitor is None:
            self.platforms_to_monitor = ["raydium", "pumpfun"]# Leeg voorbeeldbestand
