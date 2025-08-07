"""
Logging Utilities - Gecentraliseerde logging setup
"""

import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(
    log_level: str = "INFO",
    log_file: str = None,
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    console_output: bool = True
) -> logging.Logger:
    """
    Setup gecentraliseerde logging voor de bot
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Path naar log file (None = auto generate)
        max_file_size: Max grootte van log file in bytes
        backup_count: Aantal backup files te behouden
        console_output: Of output ook naar console moet
    
    Returns:
        Configured logger instance
    """
    
    # Create logs directory if it doesn't exist
    log_dir = Path("data/logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate log file name if not provided
    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d")
        log_file = log_dir / f"solana_bot_{timestamp}.log"
    else:
        log_file = Path(log_file)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Create formatter
    formatter = BotLogFormatter()
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, log_level.upper()))
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Console handler (if enabled)
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(BotConsoleFormatter())
        root_logger.addHandler(console_handler)
    
    # Create separate loggers for different components
    setup_component_loggers(log_dir, log_level)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info("="*60)
    logger.info("🤖 Solana Sniping Bot - Logging Initialized")
    logger.info(f"📝 Log Level: {log_level}")
    logger.info(f"📁 Log File: {log_file}")
    logger.info(f"🖥️  Console Output: {console_output}")
    logger.info("="*60)
    
    return root_logger


def setup_component_loggers(log_dir: Path, log_level: str):
    """Setup separate loggers voor verschillende componenten"""
    
    components = [
        'trading',
        'security', 
        'monitoring',
        'ai',
        'blockchain'
    ]
    
    for component in components:
        logger = logging.getLogger(f"solana_bot.{component}")
        logger.setLevel(getattr(logging, log_level.upper()))
        
        # Component-specific file handler
        log_file = log_dir / f"{component}.log"
        handler = RotatingFileHandler(
            log_file,
            maxBytes=5 * 1024 * 1024,  # 5MB per component
            backupCount=3,
            encoding='utf-8'
        )
        handler.setFormatter(BotLogFormatter())
        logger.addHandler(handler)
        
        # Prevent duplicate messages in root logger
        logger.propagate = True


class BotLogFormatter(logging.Formatter):
    """Custom formatter voor bot logs"""
    
    def __init__(self):
        super().__init__()
        
        # Color codes
        self.COLORS = {
            'DEBUG': '\033[36m',    # Cyan
            'INFO': '\033[32m',     # Green
            'WARNING': '\033[33m',  # Yellow
            'ERROR': '\033[31m',    # Red
            'CRITICAL': '\033[35m', # Magenta
            'RESET': '\033[0m'      # Reset
        }
    
    def format(self, record):
        # Create formatted timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        
        # Get level emoji
        level_emoji = self.get_level_emoji(record.levelname)
        
        # Format message
        message = record.getMessage()
        
        # Add component info if available
        component = getattr(record, 'component', '')
        if component:
            component = f"[{component}] "
        
        # Create log line
        log_line = f"{timestamp} {level_emoji} {record.levelname:<8} {component}{record.name}: {message}"
        
        # Add exception info if present
        if record.exc_info:
            log_line += "\n" + self.formatException(record.exc_info)
        
        return log_line
    
    def get_level_emoji(self, level_name: str) -> str:
        """Verkrijg emoji voor log level"""
        emojis = {
            'DEBUG': '🔍',
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'ERROR': '❌',
            'CRITICAL': '🚨'
        }
        return emojis.get(level_name, '📝')


class BotConsoleFormatter(logging.Formatter):
    """Console formatter met kleuren en emojis"""
    
    def __init__(self):
        super().__init__()
        
        # Color codes
        self.COLORS = {
            'DEBUG': '\033[36m',    # Cyan
            'INFO': '\033[32m',     # Green  
            'WARNING': '\033[33m',  # Yellow
            'ERROR': '\033[31m',    # Red
            'CRITICAL': '\033[35m', # Magenta
            'RESET': '\033[0m'      # Reset
        }
    
    def format(self, record):
        # Get color and emoji
        level_color = self.COLORS.get(record.levelname, '')
        reset_color = self.COLORS['RESET']
        level_emoji = self.get_level_emoji(record.levelname)
        
        # Create short timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S')
        
        # Shorten logger name for console
        logger_name = self.shorten_logger_name(record.name)
        
        # Format message with colors
        message = record.getMessage()
        
        # Create console line
        console_line = f"{level_color}{timestamp} {level_emoji} {logger_name}: {message}{reset_color}"
        
        return console_line
    
    def get_level_emoji(self, level_name: str) -> str:
        """Verkrijg emoji voor log level"""
        emojis = {
            'DEBUG': '🔍',
            'INFO': 'ℹ️', 
            'WARNING': '⚠️',
            'ERROR': '❌',
            'CRITICAL': '🚨'
        }
        return emojis.get(level_name, '📝')
    
    def shorten_logger_name(self, name: str) -> str:
        """Verkort logger naam voor console output"""
        parts = name.split('.')
        if len(parts) > 2:
            return f"{parts[0]}.{parts[-1]}"
        return name


class TradingLogger:
    """Gespecialiseerde logger voor trading activiteiten"""
    
    def __init__(self):
        self.logger = logging.getLogger('solana_bot.trading')
        
        # Add component marker
        self.logger = logging.LoggerAdapter(self.logger, {'component': 'TRADING'})
    
    def log_token_discovery(self, token_symbol: str, platform: str, market_cap: float):
        """Log nieuwe token discovery"""
        self.logger.info(
            f"🔍 NEW TOKEN: {token_symbol} | Platform: {platform} | "
            f"Market Cap: ${market_cap:,.0f}"
        )
    
    def log_scan_results(self, tokens_found: int, platform: str, scan_time: float):
        """Log scan resultaten"""
        self.logger.debug(
            f"📡 SCAN COMPLETE: {platform} | Found: {tokens_found} tokens | "
            f"Time: {scan_time:.2f}s"
        )
    
    def log_filter_result(self, token_symbol: str, filter_name: str, passed: bool, reason: str = ""):
        """Log filter resultaat"""
        emoji = "✅" if passed else "❌"
        self.logger.debug(
            f"{emoji} FILTER: {token_symbol} | {filter_name} | "
            f"Result: {'PASS' if passed else 'FAIL'} {reason}"
        )


class AILogger:
    """Gespecialiseerde logger voor AI beslissingen"""
    
    def __init__(self):
        self.logger = logging.getLogger('solana_bot.ai')
        self.logger = logging.LoggerAdapter(self.logger, {'component': 'AI'})
    
    def log_ai_decision(self, token_symbol: str, decision: bool, confidence: float, reason: str):
        """Log AI beslissing"""
        emoji = "🧠✅" if decision else "🧠❌"
        self.logger.info(
            f"{emoji} AI DECISION: {token_symbol} | Decision: {'BUY' if decision else 'SKIP'} | "
            f"Confidence: {confidence:.2%} | Reason: {reason}"
        )
    
    def log_pattern_detection(self, token_symbol: str, patterns: list, confidence: float):
        """Log pattern detectie"""
        self.logger.info(
            f"📊 PATTERNS: {token_symbol} | Detected: {', '.join(patterns)} | "
            f"Confidence: {confidence:.2%}"
        )
    
    def log_model_update(self, model_name: str, accuracy: float, samples: int):
        """Log model update"""
        self.logger.info(
            f"🔄 MODEL UPDATE: {model_name} | Accuracy: {accuracy:.2%} | "
            f"Training Samples: {samples}"
        )


def get_component_logger(component: str) -> logging.Logger:
    """Verkrijg logger voor specifiek component"""
    component_loggers = {
        'trading': TradingLogger(),
        'security': SecurityLogger(), 
        'monitoring': MonitoringLogger(),
        'ai': AILogger()
    }
    
    return component_loggers.get(component, logging.getLogger(f'solana_bot.{component}'))


def log_performance_metrics(duration: float, function_name: str, success: bool = True):
    """Log performance metrics van functies"""
    logger = logging.getLogger('solana_bot.performance')
    emoji = "⚡" if duration < 1.0 else "⏱️" if duration < 5.0 else "🐌"
    status = "SUCCESS" if success else "FAILED"
    
    logger.debug(
        f"{emoji} PERFORMANCE: {function_name} | Duration: {duration:.3f}s | Status: {status}"
    )


def log_system_status(cpu_percent: float, memory_percent: float, disk_percent: float):
    """Log systeem status"""
    logger = logging.getLogger('solana_bot.system')
    
    # Determine status emoji based on resource usage
    cpu_emoji = "🔥" if cpu_percent > 80 else "⚡" if cpu_percent > 60 else "💚"
    mem_emoji = "🔴" if memory_percent > 80 else "🟡" if memory_percent > 60 else "💚"
    disk_emoji = "⚠️" if disk_percent > 80 else "💚"
    
    logger.info(
        f"📊 SYSTEM STATUS: CPU {cpu_emoji}{cpu_percent:.1f}% | "
        f"RAM {mem_emoji}{memory_percent:.1f}% | "
        f"Disk {disk_emoji}{disk_percent:.1f}%"
    )


class PerformanceTimer:
    """Context manager voor performance timing"""
    
    def __init__(self, function_name: str, logger: logging.Logger = None):
        self.function_name = function_name
        self.logger = logger or logging.getLogger('solana_bot.performance')
        self.start_time = None
        self.success = True
    
    def __enter__(self):
        import time
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        duration = time.time() - self.start_time
        
        if exc_type is not None:
            self.success = False
        
        log_performance_metrics(duration, self.function_name, self.success)
        
        return False  # Don't suppress exceptions


def setup_file_logging_only(log_file: str, log_level: str = "INFO") -> logging.Logger:
    """Setup logging alleen naar file (voor background processes)"""
    
    # Ensure log directory exists
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Setup logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # File handler only
    handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    handler.setFormatter(BotLogFormatter())
    logger.addHandler(handler)
    
    return logger


def cleanup_old_logs(log_dir: str = "data/logs", days_to_keep: int = 30):
    """Cleanup oude log bestanden"""
    import time
    from pathlib import Path
    
    logger = logging.getLogger(__name__)
    log_path = Path(log_dir)
    
    if not log_path.exists():
        return
    
    cutoff_time = time.time() - (days_to_keep * 24 * 3600)
    deleted_count = 0
    
    for log_file in log_path.glob("*.log*"):
        if log_file.stat().st_mtime < cutoff_time:
            try:
                log_file.unlink()
                deleted_count += 1
            except Exception as e:
                logger.warning(f"Failed to delete old log file {log_file}: {e}")
    
    if deleted_count > 0:
        logger.info(f"🧹 Cleaned up {deleted_count} old log files")


# Convenience functions
def get_trading_logger() -> TradingLogger:
    """Verkrijg trading logger"""
    return TradingLogger()


def get_security_logger() -> SecurityLogger:
    """Verkrijg security logger"""  
    return SecurityLogger()


def get_monitoring_logger() -> MonitoringLogger:
    """Verkrijg monitoring logger"""
    return MonitoringLogger()


def get_ai_logger() -> AILogger:
    """Verkrijg AI logger"""
    return AILogger()


# Test function
def test_logging():
    """Test alle logging functies"""
    setup_logging("DEBUG")
    
    # Test verschillende loggers
    trading_logger = get_trading_logger()
    trading_logger.log_buy_order("TEST", 0.1, 0.00001, 0.85)
    
    security_logger = get_security_logger()
    security_logger.log_honeypot_check("test_address", False, 15.5)
    
    monitoring_logger = get_monitoring_logger()
    monitoring_logger.log_token_discovery("TEST", "raydium", 50000)
    
    ai_logger = get_ai_logger()
    ai_logger.log_ai_decision("TEST", True, 0.85, "Strong technical indicators")
    
    # Test performance timer
    with PerformanceTimer("test_function"):
        import time
        time.sleep(0.1)
    
    print("✅ Logging test completed - check data/logs/ directory")


if __name__ == "__main__":
    test_logging()_buy_order(self, token_symbol: str, amount: float, price: float, confidence: float):
        """Log buy order"""
        self.logger.info(
            f"🟢 BUY ORDER: {token_symbol} | Amount: {amount:.4f} SOL | "
            f"Price: {price:.8f} | AI Confidence: {confidence:.2%}"
        )
    
    def log_sell_order(self, token_symbol: str, amount: float, price: float, profit_pct: float):
        """Log sell order"""
        emoji = "💚" if profit_pct > 0 else "❤️"
        self.logger.info(
            f"{emoji} SELL ORDER: {token_symbol} | Amount: {amount:.4f} SOL | "
            f"Price: {price:.8f} | P&L: {profit_pct:+.2f}%"
        )
    
    def log_position_update(self, token_symbol: str, current_price: float, profit_pct: float):
        """Log position update"""
        self.logger.debug(
            f"📊 POSITION UPDATE: {token_symbol} | Price: {current_price:.8f} | "
            f"P&L: {profit_pct:+.2f}%"
        )
    
    def log_security_alert(self, token_symbol: str, alert_type: str, details: str):
        """Log security alert"""
        self.logger.warning(
            f"🛡️ SECURITY ALERT: {token_symbol} | Type: {alert_type} | Details: {details}"
        )


class SecurityLogger:
    """Gespecialiseerde logger voor security events"""
    
    def __init__(self):
        self.logger = logging.getLogger('solana_bot.security')
        self.logger = logging.LoggerAdapter(self.logger, {'component': 'SECURITY'})
    
    def log_honeypot_check(self, token_address: str, is_honeypot: bool, score: float):
        """Log honeypot check"""
        emoji = "❌" if is_honeypot else "✅"
        self.logger.info(
            f"{emoji} HONEYPOT CHECK: {token_address[:8]}... | "
            f"Is Honeypot: {is_honeypot} | Score: {score:.1f}%"
        )
    
    def log_rugpull_analysis(self, token_address: str, risk_score: float, factors: list):
        """Log rugpull analysis"""
        risk_level = "HIGH" if risk_score > 60 else "MEDIUM" if risk_score > 30 else "LOW"
        emoji = "🚨" if risk_score > 60 else "⚠️" if risk_score > 30 else "✅"
        
        self.logger.info(
            f"{emoji} RUGPULL ANALYSIS: {token_address[:8]}... | "
            f"Risk: {risk_level} ({risk_score:.1f}%) | Factors: {', '.join(factors)}"
        )


class MonitoringLogger:
    """Gespecialiseerde logger voor monitoring activiteiten"""
    
    def __init__(self):
        self.logger = logging.getLogger('solana_bot.monitoring')
        self.logger = logging.LoggerAdapter(self.logger, {'component': 'MONITOR'})
    
    def log
