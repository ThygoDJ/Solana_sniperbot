"""
Constants - Bot constanten en configuratie waarden
"""

from enum import Enum


# =============================================================================
# SOLANA BLOCKCHAIN CONSTANTS
# =============================================================================

# Solana native mint (SOL)
NATIVE_SOL_MINT = "So11111111111111111111111111111111111111112"

# System program addresses
SYSTEM_PROGRAM_ID = "11111111111111111111111111111112"
TOKEN_PROGRAM_ID = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
ASSOCIATED_TOKEN_PROGRAM_ID = "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"

# Raydium program IDs
RAYDIUM_AMM_PROGRAM_ID = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"
RAYDIUM_AMM_PROGRAM_ID_V4 = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"

# Serum program IDs  
SERUM_PROGRAM_ID_V3 = "9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM"

# Jupiter program ID
JUPITER_PROGRAM_ID = "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4"

# Pump.fun constants
PUMPFUN_PROGRAM_ID = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"
PUMPFUN_FEE_RECIPIENT = "CebN5WGQ4jvEPvsVU4EoHEpgzq1VV17xL7rMQKhYzNPr"

# Popular DEX program IDs
ORCA_PROGRAM_ID = "9W959DqEETiGZocYWCQPaJ6sBmUzgfxXfqGeTEdp3aQP"
SABER_PROGRAM_ID = "SSwpkEEcbUqx4vtoEByFjSkhKdCT862DNVb52nZg1UZ"

# Lamports per SOL
LAMPORTS_PER_SOL = 1_000_000_000

# Common token decimals
DEFAULT_TOKEN_DECIMALS = 6
SOL_DECIMALS = 9


# =============================================================================
# TRADING CONSTANTS
# =============================================================================

class TradingLimits:
    """Trading limieten en defaults"""
    
    # Investment limits
    MIN_INVESTMENT_SOL = 0.001          # Minimum 0.001 SOL
    MAX_INVESTMENT_SOL = 100.0          # Maximum 100 SOL per trade
    DEFAULT_INVESTMENT_SOL = 0.1        # Default 0.1 SOL
    
    # Position limits
    MIN_POSITIONS = 1                   # Minimum 1 concurrent position
    MAX_POSITIONS = 50                  # Maximum 50 concurrent positions  
    DEFAULT_MAX_POSITIONS = 5           # Default 5 positions
    
    # Profit/Loss limits
    MIN_TAKE_PROFIT = 1.0              # Minimum 1% take profit
    MAX_TAKE_PROFIT = 10000.0          # Maximum 10000% take profit
    DEFAULT_TAKE_PROFIT = 50.0         # Default 50% take profit
    
    MIN_STOP_LOSS = -99.0              # Maximum 99% stop loss
    MAX_STOP_LOSS = 0.0                # Stop loss must be negative
    DEFAULT_STOP_LOSS = -30.0          # Default -30% stop loss
    
    # Slippage limits
    MIN_SLIPPAGE = 0.1                 # Minimum 0.1% slippage
    MAX_SLIPPAGE = 50.0                # Maximum 50% slippage
    DEFAULT_SLIPPAGE = 5.0             # Default 5% slippage
    
    # Time limits
    DEFAULT_POSITION_TIMEOUT_HOURS = 24 # Default 24 hour position timeout
    MAX_POSITION_TIMEOUT_HOURS = 168   # Max 1 week position timeout


class PaperTradingDefaults:
    """Paper trading defaults"""
    
    DEFAULT_BALANCE = 10.0             # Default 10 SOL paper balance
    MIN_BALANCE = 1.0                  # Minimum 1 SOL
    MAX_BALANCE = 10000.0              # Maximum 10000 SOL


# =============================================================================
# SECURITY CONSTANTS
# =============================================================================

class SecurityThresholds:
    """Security check thresholds"""
    
    # Honeypot detection
    MAX_HONEYPOT_SCORE = 30.0          # Maximum acceptable honeypot score
    HONEYPOT_CHECK_TIMEOUT = 30        # Seconds to wait for honeypot check
    
    # Rugpull detection  
    MAX_RUGPULL_RISK = 70.0            # Maximum acceptable rugpull risk
    MIN_LIQUIDITY_USD = 1000.0         # Minimum liquidity required
    MAX_HOLDER_CONCENTRATION = 50.0     # Max % tokens held by top 10 holders
    
    # Contract security
    REQUIRE_VERIFIED_CONTRACT = False   # Require verified contracts
    REQUIRE_LIQUIDITY_LOCKED = True    # Require locked liquidity
    REQUIRE_MINT_DISABLED = False      # Require disabled minting
    
    # AI confidence
    MIN_AI_CONFIDENCE = 0.6            # Minimum AI confidence score
    DEFAULT_AI_CONFIDENCE = 0.7        # Default AI confidence threshold


class RiskLevels(Enum):
    """Risk level classificaties"""
    
    VERY_LOW = "very_low"
    LOW = "low"  
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"
    CRITICAL = "critical"


# Risk score thresholds
RISK_THRESHOLDS = {
    RiskLevels.VERY_LOW: (0, 15),
    RiskLevels.LOW: (15, 30),
    RiskLevels.MEDIUM: (30, 50),
    RiskLevels.HIGH: (50, 75),
    RiskLevels.VERY_HIGH: (75, 90),
    RiskLevels.CRITICAL: (90, 100)
}


# =============================================================================
# MONITORING CONSTANTS
# =============================================================================

class MonitoringConfig:
    """Monitoring configuratie"""
    
    # Scan intervals (seconds)
    DEFAULT_SCAN_INTERVAL = 10         # Scan every 10 seconds
    MIN_SCAN_INTERVAL = 5              # Minimum 5 seconds
    MAX_SCAN_INTERVAL = 300            # Maximum 5 minutes
    
    # Position monitoring
    POSITION_CHECK_INTERVAL = 10       # Check positions every 10 seconds
    PRICE_UPDATE_INTERVAL = 5          # Update prices every 5 seconds
    
    # Token discovery
    MAX_TOKENS_PER_SCAN = 100          # Max tokens to process per scan
    NEW_TOKEN_AGE_HOURS = 24           # Consider tokens "new" if < 24h old
    
    # Platform monitoring
    PLATFORMS_TO_MONITOR = [
        "raydium",
        "pumpfun", 
        "orca",
        "jupiter"
    ]


class TokenFilters:
    """Token filtering criteria"""
    
    # Market cap filters
    MIN_MARKET_CAP_USD = 1000.0        # Minimum $1000 market cap
    MAX_MARKET_CAP_USD = 10_000_000.0  # Maximum $10M market cap
    
    # Volume filters  
    MIN_VOLUME_24H_USD = 500.0         # Minimum $500 24h volume
    MIN_VOLUME_1H_USD = 50.0           # Minimum $50 1h volume
    
    # Liquidity filters
    MIN_LIQUIDITY_USD = 1000.0         # Minimum $1000 liquidity
    MIN_LIQUIDITY_SOL = 5.0            # Minimum 5 SOL liquidity
    
    # Holder filters
    MIN_HOLDERS = 10                   # Minimum 10 holders
    MAX_TOP_HOLDER_PCT = 50.0          # Max 50% held by single holder
    
    # Age filters
    MIN_TOKEN_AGE_MINUTES = 5          # Token must be at least 5min old
    MAX_TOKEN_AGE_HOURS = 168          # Token must be less than 1 week old


# =============================================================================
# API CONSTANTS
# =============================================================================

class APIEndpoints:
    """API endpoints voor verschillende services"""
    
    # Solana RPC endpoints
    MAINNET_RPC_ENDPOINTS = [
        "https://api.mainnet-beta.solana.com",
        "https://solana-api.projectserum.com", 
        "https://rpc.ankr.com/solana",
        "https://solana.publicnode.com"
    ]
    
    # Price data APIs
    COINGECKO_API = "https://api.coingecko.com/api/v3"
    COINMARKETCAP_API = "https://pro-api.coinmarketcap.com/v1"
    DEXSCREENER_API = "https://api.dexscreener.com/latest"
    
    # Solana-specific APIs
    BIRDEYE_API = "https://public-api.birdeye.so"
    SOLSCAN_API = "https://api.solscan.io"
    HELIUS_API = "https://api.helius.xyz/v0"
    
    # DEX APIs
    RAYDIUM_API = "https://api.raydium.io/v2"
    JUPITER_API = "https://quote-api.jup.ag/v6"
    ORCA_API = "https://api.orca.so"


class APILimits:
    """API rate limits"""
    
    # Rate limits (requests per minute)
    COINGECKO_FREE_LIMIT = 50
    COINGECKO_PRO_LIMIT = 500
    BIRDEYE_LIMIT = 100
    SOLSCAN_LIMIT = 200
    HELIUS_LIMIT = 100
    
    # Request timeouts (seconds)
    DEFAULT_TIMEOUT = 30
    QUICK_TIMEOUT = 10
    SLOW_TIMEOUT = 60


# =============================================================================
# LOGGING CONSTANTS
# =============================================================================

class LogLevels(Enum):
    """Logging levels"""
    
    DEBUG = "DEBUG"
    INFO = "INFO" 
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogConfig:
    """Logging configuratie"""
    
    # Default settings
    DEFAULT_LOG_LEVEL = LogLevels.INFO
    DEFAULT_LOG_FILE = "data/logs/solana_bot.log"
    
    # File settings
    MAX_LOG_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    LOG_RETENTION_DAYS = 30
    
    # Component loggers
    COMPONENT_LOGGERS = [
        "trading",
        "security", 
        "monitoring",
        "ai",
        "blockchain"
    ]


# =============================================================================
# PERFORMANCE CONSTANTS
# =============================================================================

class PerformanceThresholds:
    """Performance thresholds"""
    
    # Function execution time warnings (seconds)
    SLOW_FUNCTION_THRESHOLD = 5.0
    VERY_SLOW_FUNCTION_THRESHOLD = 10.0
    
    # Memory usage warnings (MB)
    HIGH_MEMORY_THRESHOLD = 500
    CRITICAL_MEMORY_THRESHOLD = 1000
    
    # System resource warnings (%)
    HIGH_CPU_THRESHOLD = 80.0
    HIGH_MEMORY_USAGE_THRESHOLD = 80.0
    HIGH_DISK_USAGE_THRESHOLD = 90.0


# =============================================================================
# ERROR CODES
# =============================================================================

class ErrorCodes(Enum):
    """Standaard error codes"""
    
    # General errors
    UNKNOWN_ERROR = "E001"
    CONFIGURATION_ERROR = "E002"
    VALIDATION_ERROR = "E003"
    
    # Trading errors
    INSUFFICIENT_BALANCE = "T001"
    INVALID_TOKEN = "T002"
    TRADE_EXECUTION_FAILED = "T003"
    POSITION_NOT_FOUND = "T004"
    SLIPPAGE_EXCEEDED = "T005"
    
    # Security errors
    HONEYPOT_DETECTED = "S001"
    HIGH_RUGPULL_RISK = "S002"
    CONTRACT_NOT_VERIFIED = "S003"
    SUSPICIOUS_ACTIVITY = "S004"
    
    # Network errors
    RPC_CONNECTION_FAILED = "N001"
    API_RATE_LIMITED = "N002"
    NETWORK_TIMEOUT = "N003"
    INVALID_RESPONSE = "N004"
    
    # AI errors
    MODEL_LOADING_FAILED = "A001"
    PREDICTION_FAILED = "A002"
    INSUFFICIENT_DATA = "A003"


# =============================================================================
# UI CONSTANTS
# =============================================================================

class UIConfig:
    """User interface configuratie"""
    
    # Console colors (ANSI codes)
    COLORS = {
        'GREEN': '\033[92m',
        'RED': '\033[91m', 
        'YELLOW': '\033[93m',
        'BLUE': '\033[94m',
        'PURPLE': '\033[95m',
        'CYAN': '\033[96m',
        'WHITE': '\033[97m',
        'RESET': '\033[0m',
        'BOLD': '\033[1m'
    }
    
    # Emojis
    EMOJIS = {
        'SUCCESS': '✅',
        'ERROR': '❌', 
        'WARNING': '⚠️',
        'INFO': 'ℹ️',
        'MONEY': '💰',
        'CHART_UP': '📈',
        'CHART_DOWN': '📉',
        'ROBOT': '🤖',
        'SHIELD': '🛡️',
        'FIRE': '🔥',
        'ROCKET': '🚀',
        'STOP': '🛑'
    }
    
    # Progress indicators
    PROGRESS_CHARS = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']


# =============================================================================
# FILE PATHS
# =============================================================================

class FilePaths:
    """Standaard bestandspaden"""
    
    # Base directories
    DATA_DIR = "data"
    LOGS_DIR = "data/logs"
    CACHE_DIR = "data/cache"
    EXPORTS_DIR = "data/exports"
    BACKUPS_DIR = "data/backups"
    CONFIG_DIR = "config"
    
    # Config files
    MAIN_CONFIG = "config/settings.json"
    LOGGING_CONFIG = "config/logging.conf"
    
    # Data files
    SCANNED_TOKENS_CACHE = "data/cache/scanned_tokens.json"
    BLACKLIST_TOKENS = "data/cache/blacklisted_tokens.json"
    AI_MODEL_CACHE = "data/cache/ai_models"
    
    # Log files
    MAIN_LOG = "data/logs/solana_bot.log"
    TRADING_LOG = "data/logs/trading.log"
    SECURITY_LOG = "data/logs/security.log"
    ERROR_LOG = "data/logs/errors.log"


# =============================================================================
# TIME CONSTANTS
# =============================================================================

class TimeConstants:
    """Tijd gerelateerde constanten"""
    
    # Intervals in seconds
    SECOND = 1
    MINUTE = 60
    HOUR = 3600
    DAY = 86400
    WEEK = 604800
    
    # Common intervals
    QUICK_UPDATE = 5          # 5 seconds
    NORMAL_UPDATE = 30        # 30 seconds  
    SLOW_UPDATE = 300         # 5 minutes
    
    # Timeouts
    QUICK_TIMEOUT = 10        # 10 seconds
    NORMAL_TIMEOUT = 30       # 30 seconds
    LONG_TIMEOUT = 120        # 2 minutes
    
    # Retry delays
    RETRY_DELAY_SHORT = 1     # 1 second
    RETRY_DELAY_NORMAL = 5    # 5 seconds
    RETRY_DELAY_LONG = 30     # 30 seconds


# =============================================================================
# MATHEMATICAL CONSTANTS
# =============================================================================

class MathConstants:
    """Wiskundige constanten"""
    
    # Percentage calculations
    PERCENT_TO_DECIMAL = 0.01
    DECIMAL_TO_PERCENT = 100
    
    # Price precision
    PRICE_DECIMALS = 8
    SOL_AMOUNT_DECIMALS = 6
    PERCENTAGE_DECIMALS = 2
    
    # Statistical thresholds
    STATISTICAL_SIGNIFICANCE = 0.05
    CONFIDENCE_INTERVAL = 0.95
    
    # AI/ML constants
    MIN_TRAINING_SAMPLES = 100
    DEFAULT_TEST_SPLIT = 0.2
    DEFAULT_VALIDATION_SPLIT = 0.1


# =============================================================================
# VERSION INFO
# =============================================================================

class VersionInfo:
    """Versie informatie"""
    
    BOT_VERSION = "1.0.0"
    API_VERSION = "v1"
    CONFIG_VERSION = "1.0"
    
    SUPPORTED_PYTHON_VERSIONS = ["3.8", "3.9", "3.10", "3.11", "3.12"]
    REQUIRED_PYTHON_VERSION = "3.8.0"
    
    LAST_UPDATED = "2024-01-01"
    
    # Feature flags
    FEATURES = {
        'PAPER_TRADING': True,
        'LIVE_TRADING': True,
        'AI_PREDICTIONS': True,
        'SECURITY_CHECKS': True,
        'MULTI_DEX_SUPPORT': True,
        'TELEGRAM_NOTIFICATIONS': False,  # Future feature
        'WEB_INTERFACE': False,           # Future feature
        'BACKTESTING': False              # Future feature
    }


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_risk_level(score: float) -> RiskLevels:
    """Verkrijg risk level op basis van score"""
    for level, (min_score, max_score) in RISK_THRESHOLDS.items():
        if min_score <= score < max_score:
            return level
    return RiskLevels.CRITICAL


def get_color_for_percentage(percentage: float) -> str:
    """Verkrijg kleur voor percentage waarde"""
    if percentage > 0:
        return UIConfig.COLORS['GREEN']
    elif percentage < 0:
        return UIConfig.COLORS['RED']
    else:
        return UIConfig.COLORS['YELLOW']


def format_sol_display(amount: float) -> str:
    """Format SOL bedrag voor display"""
    return f"{amount:.{MathConstants.SOL_AMOUNT_DECIMALS}f} SOL"


def format_percentage_display(percentage: float) -> str:
    """Format percentage voor display"""
    color = get_color_for_percentage(percentage)
    reset = UIConfig.COLORS['RESET']
    return f"{color}{percentage:+.{MathConstants.PERCENTAGE_DECIMALS}f}%{reset}"


def is_feature_enabled(feature_name: str) -> bool:
    """Check of feature enabled is"""
    return VersionInfo.FEATURES.get(feature_name, False)


# =============================================================================
# TESTING CONSTANTS
# =============================================================================

class TestConstants:
    """Constants voor testing"""
    
    # Mock data
    MOCK_TOKEN_ADDRESS = "mock_token_123456789"
    MOCK_WALLET_ADDRESS = "mock_wallet_123456789"
    MOCK_PRIVATE_KEY = "mock_private_key_for_testing_only"
    
    # Test amounts
    TEST_SOL_AMOUNT = 0.01
    TEST_INVESTMENT = 0.1
    TEST_BALANCE = 10.0
    
    # Test thresholds (more lenient for testing)
    TEST_MIN_CONFIDENCE = 0.5
    TEST_MAX_RISK_SCORE = 80.0
    
    # Test timeouts (shorter for faster tests)
    TEST_TIMEOUT = 5
    TEST_RETRY_ATTEMPTS = 2


# Export all classes and constants
__all__ = [
    # Solana constants
    'NATIVE_SOL_MINT', 'SYSTEM_PROGRAM_ID', 'TOKEN_PROGRAM_ID',
    'RAYDIUM_AMM_PROGRAM_ID', 'JUPITER_PROGRAM_ID', 'PUMPFUN_PROGRAM_ID',
    'LAMPORTS_PER_SOL', 'DEFAULT_TOKEN_DECIMALS', 'SOL_DECIMALS',
    
    # Classes
    'TradingLimits', 'PaperTradingDefaults', 'SecurityThresholds',
    'RiskLevels', 'MonitoringConfig', 'TokenFilters', 'APIEndpoints',
    'APILimits', 'LogLevels', 'LogConfig', 'PerformanceThresholds',
    'ErrorCodes', 'UIConfig', 'FilePaths', 'TimeConstants',
    'MathConstants', 'VersionInfo', 'TestConstants',
    
    # Helper functions
    'get_risk_level', 'get_color_for_percentage', 'format_sol_display',
    'format_percentage_display', 'is_feature_enabled',
    
    # Dictionaries
    'RISK_THRESHOLDS'
]


if __name__ == "__main__":
    print("🔧 Solana Sniping Bot Constants")
    print(f"📋 Version: {VersionInfo.BOT_VERSION}")
    print(f"🐍 Python: {VersionInfo.REQUIRED_PYTHON_VERSION}+")
    print(f"📅 Updated: {VersionInfo.LAST_UPDATED}")
    print("\n✨ Available Features:")
    for feature, enabled in VersionInfo.FEATURES.items():
        status = "✅" if enabled else "❌"
        print(f"   {status} {feature}")
    
    print(f"\n💰 Trading Limits:")
    print(f"   Min Investment: {TradingLimits.MIN_INVESTMENT_SOL} SOL")
    print(f"   Max Investment: {TradingLimits.MAX_INVESTMENT_SOL} SOL") 
    print(f"   Default Investment: {TradingLimits.DEFAULT_INVESTMENT_SOL} SOL")
    
    print(f"\n🛡️ Security Thresholds:")
    print(f"   Max Honeypot Score: {SecurityThresholds.MAX_HONEYPOT_SCORE}%")
    print(f"   Max Rugpull Risk: {SecurityThresholds.MAX_RUGPULL_RISK}%")
    print(f"   Min AI Confidence: {SecurityThresholds.MIN_AI_CONFIDENCE}")
    
    print(f"\n📊 Monitoring:")
    print(f"   Scan Interval: {MonitoringConfig.DEFAULT_SCAN_INTERVAL}s")
    print(f"   Platforms: {', '.join(MonitoringConfig.PLATFORMS_TO_MONITOR)}")
    
    print("\n🎯 All constants loaded successfully!")