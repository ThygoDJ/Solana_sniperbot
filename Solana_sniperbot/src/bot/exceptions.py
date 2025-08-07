"""
Custom Exceptions - Bot-specifieke exception classes
"""

from typing import Any, Dict, Optional
from enum import Enum


class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BotBaseException(Exception):
    """Base exception voor alle bot errors"""
    
    def __init__(self, message: str, error_code: str = None, severity: ErrorSeverity = ErrorSeverity.MEDIUM, 
                 context: Dict[str, Any] = None):
        super().__init__(message)
        self.error_code = error_code
        self.severity = severity
        self.context = context or {}
        self.timestamp = None
        
        # Auto-set timestamp
        from datetime import datetime
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception naar dictionary"""
        return {
            'error_type': self.__class__.__name__,
            'message': str(self),
            'error_code': self.error_code,
            'severity': self.severity.value,
            'context': self.context,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


# =============================================================================
# CONFIGURATION EXCEPTIONS
# =============================================================================

class ConfigurationError(BotBaseException):
    """Configuratie gerelateerde errors"""
    
    def __init__(self, message: str, config_key: str = None, **kwargs):
        super().__init__(message, error_code="CONFIG_ERROR", **kwargs)
        self.config_key = config_key
        if config_key:
            self.context['config_key'] = config_key


class InvalidConfigValueError(ConfigurationError):
    """Ongeldige configuratie waarde"""
    
    def __init__(self, config_key: str, value: Any, expected_type: str = None):
        message = f"Invalid value for config '{config_key}': {value}"
        if expected_type:
            message += f" (expected {expected_type})"
        
        super().__init__(message, config_key=config_key, severity=ErrorSeverity.HIGH)
        self.context.update({
            'invalid_value': value,
            'expected_type': expected_type
        })


class MissingConfigError(ConfigurationError):
    """Ontbrekende configuratie"""
    
    def __init__(self, config_key: str):
        message = f"Required configuration missing: {config_key}"
        super().__init__(message, config_key=config_key, severity=ErrorSeverity.HIGH)


# =============================================================================
# TRADING EXCEPTIONS
# =============================================================================

class TradingError(BotBaseException):
    """Trading gerelateerde errors"""
    
    def __init__(self, message: str, token_address: str = None, **kwargs):
        super().__init__(message, error_code="TRADING_ERROR", **kwargs)
        self.token_address = token_address
        if token_address:
            self.context['token_address'] = token_address


class InsufficientBalanceError(TradingError):
    """Onvoldoende balance voor trade"""
    
    def __init__(self, required_amount: float, available_amount: float, token_address: str = None):
        message = f"Insufficient balance: required {required_amount:.6f} SOL, available {available_amount:.6f} SOL"
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.HIGH)
        self.context.update({
            'required_amount': required_amount,
            'available_amount': available_amount
        })


class SlippageExceededError(TradingError):
    """Slippage limiet overschreden"""
    
    def __init__(self, expected_price: float, actual_price: float, slippage_limit: float, token_address: str = None):
        slippage_pct = abs((actual_price - expected_price) / expected_price) * 100
        message = f"Slippage exceeded: {slippage_pct:.2f}% > {slippage_limit:.2f}% limit"
        
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'expected_price': expected_price,
            'actual_price': actual_price,
            'slippage_percentage': slippage_pct,
            'slippage_limit': slippage_limit
        })


class TradeExecutionError(TradingError):
    """Trade execution gefaald"""
    
    def __init__(self, trade_type: str, reason: str, token_address: str = None, transaction_hash: str = None):
        message = f"{trade_type} execution failed: {reason}"
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.HIGH)
        self.context.update({
            'trade_type': trade_type,
            'reason': reason,
            'transaction_hash': transaction_hash
        })


class PositionNotFoundError(TradingError):
    """Positie niet gevonden"""
    
    def __init__(self, position_id: str = None, token_address: str = None):
        message = f"Position not found"
        if position_id:
            message += f" (ID: {position_id})"
        if token_address:
            message += f" (Token: {token_address[:8]}...)"
        
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.MEDIUM)
        self.context['position_id'] = position_id


class MaxPositionsReachedError(TradingError):
    """Maximum aantal posities bereikt"""
    
    def __init__(self, current_positions: int, max_positions: int):
        message = f"Maximum positions reached: {current_positions}/{max_positions}"
        super().__init__(message, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'current_positions': current_positions,
            'max_positions': max_positions
        })


# =============================================================================
# SECURITY EXCEPTIONS
# =============================================================================

class SecurityError(BotBaseException):
    """Security gerelateerde errors"""
    
    def __init__(self, message: str, token_address: str = None, risk_score: float = None, **kwargs):
        super().__init__(message, error_code="SECURITY_ERROR", **kwargs)
        self.token_address = token_address
        self.risk_score = risk_score
        if token_address:
            self.context['token_address'] = token_address
        if risk_score is not None:
            self.context['risk_score'] = risk_score


class HoneypotDetectedError(SecurityError):
    """Honeypot gedetecteerd"""
    
    def __init__(self, token_address: str, honeypot_score: float, details: str = None):
        message = f"Honeypot detected: {token_address[:8]}... (score: {honeypot_score:.1f}%)"
        if details:
            message += f" - {details}"
        
        super().__init__(message, token_address=token_address, risk_score=honeypot_score, 
                        severity=ErrorSeverity.CRITICAL)
        self.context['honeypot_score'] = honeypot_score
        if details:
            self.context['details'] = details


class RugpullRiskError(SecurityError):
    """Hoog rugpull risico"""
    
    def __init__(self, token_address: str, risk_score: float, risk_factors: list = None):
        message = f"High rugpull risk: {token_address[:8]}... (score: {risk_score:.1f}%)"
        if risk_factors:
            message += f" - Factors: {', '.join(risk_factors)}"
        
        super().__init__(message, token_address=token_address, risk_score=risk_score,
                        severity=ErrorSeverity.HIGH)
        self.context['risk_factors'] = risk_factors or []


class ContractVerificationError(SecurityError):
    """Contract verificatie gefaald"""
    
    def __init__(self, token_address: str, verification_issues: list = None):
        message = f"Contract verification failed: {token_address[:8]}..."
        if verification_issues:
            message += f" - Issues: {', '.join(verification_issues)}"
        
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.HIGH)
        self.context['verification_issues'] = verification_issues or []


class SecurityCheckTimeoutError(SecurityError):
    """Security check timeout"""
    
    def __init__(self, check_type: str, token_address: str = None, timeout_seconds: int = None):
        message = f"Security check timeout: {check_type}"
        if token_address:
            message += f" for {token_address[:8]}..."
        if timeout_seconds:
            message += f" (timeout: {timeout_seconds}s)"
        
        super().__init__(message, token_address=token_address, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'check_type': check_type,
            'timeout_seconds': timeout_seconds
        })


# =============================================================================
# NETWORK EXCEPTIONS
# =============================================================================

class NetworkError(BotBaseException):
    """Network gerelateerde errors"""
    
    def __init__(self, message: str, endpoint: str = None, **kwargs):
        super().__init__(message, error_code="NETWORK_ERROR", **kwargs)
        self.endpoint = endpoint
        if endpoint:
            self.context['endpoint'] = endpoint


class RPCConnectionError(NetworkError):
    """RPC verbinding gefaald"""
    
    def __init__(self, endpoint: str, reason: str = None):
        message = f"RPC connection failed: {endpoint}"
        if reason:
            message += f" - {reason}"
        
        super().__init__(message, endpoint=endpoint, severity=ErrorSeverity.HIGH)
        self.context['reason'] = reason


class APIRateLimitError(NetworkError):
    """API rate limit bereikt"""
    
    def __init__(self, api_name: str, reset_time: int = None):
        message = f"API rate limit exceeded: {api_name}"
        if reset_time:
            message += f" (reset in {reset_time}s)"
        
        super().__init__(message, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'api_name': api_name,
            'reset_time': reset_time
        })


class NetworkTimeoutError(NetworkError):
    """Network timeout"""
    
    def __init__(self, operation: str, timeout_seconds: int, endpoint: str = None):
        message = f"Network timeout: {operation} ({timeout_seconds}s)"
        
        super().__init__(message, endpoint=endpoint, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'operation': operation,
            'timeout_seconds': timeout_seconds
        })


class InvalidResponseError(NetworkError):
    """Ongeldige API response"""
    
    def __init__(self, endpoint: str, expected_format: str = None, received_data: Any = None):
        message = f"Invalid response from: {endpoint}"
        if expected_format:
            message += f" (expected: {expected_format})"
        
        super().__init__(message, endpoint=endpoint, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'expected_format': expected_format,
            'received_data': str(received_data)[:200] if received_data else None
        })


# =============================================================================
# AI/ML EXCEPTIONS
# =============================================================================

class AIError(BotBaseException):
    """AI/ML gerelateerde errors"""
    
    def __init__(self, message: str, model_name: str = None, **kwargs):
        super().__init__(message, error_code="AI_ERROR", **kwargs)
        self.model_name = model_name
        if model_name:
            self.context['model_name'] = model_name


class ModelLoadingError(AIError):
    """Model laden gefaald"""
    
    def __init__(self, model_name: str, reason: str = None):
        message = f"Failed to load AI model: {model_name}"
        if reason:
            message += f" - {reason}"
        
        super().__init__(message, model_name=model_name, severity=ErrorSeverity.HIGH)
        self.context['reason'] = reason


class PredictionError(AIError):
    """AI prediction gefaald"""
    
    def __init__(self, model_name: str, token_address: str = None, reason: str = None):
        message = f"AI prediction failed: {model_name}"
        if token_address:
            message += f" for {token_address[:8]}..."
        if reason:
            message += f" - {reason}"
        
        super().__init__(message, model_name=model_name, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'token_address': token_address,
            'reason': reason
        })


class InsufficientDataError(AIError):
    """Onvoldoende data voor AI analyse"""
    
    def __init__(self, data_type: str, required_samples: int, available_samples: int):
        message = f"Insufficient {data_type} data: {available_samples}/{required_samples} samples"
        
        super().__init__(message, severity=ErrorSeverity.LOW)
        self.context.update({
            'data_type': data_type,
            'required_samples': required_samples,
            'available_samples': available_samples
        })


class ModelAccuracyError(AIError):
    """Model accuracy te laag"""
    
    def __init__(self, model_name: str, accuracy: float, min_accuracy: float):
        message = f"Model accuracy too low: {model_name} ({accuracy:.2%} < {min_accuracy:.2%})"
        
        super().__init__(message, model_name=model_name, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'accuracy': accuracy,
            'min_accuracy': min_accuracy
        })


# =============================================================================
# BLOCKCHAIN EXCEPTIONS
# =============================================================================

class BlockchainError(BotBaseException):
    """Blockchain gerelateerde errors"""
    
    def __init__(self, message: str, transaction_hash: str = None, **kwargs):
        super().__init__(message, error_code="BLOCKCHAIN_ERROR", **kwargs)
        self.transaction_hash = transaction_hash
        if transaction_hash:
            self.context['transaction_hash'] = transaction_hash


class TransactionError(BlockchainError):
    """Transactie error"""
    
    def __init__(self, transaction_hash: str, error_message: str, error_code: int = None):
        message = f"Transaction failed: {transaction_hash[:8]}... - {error_message}"
        
        super().__init__(message, transaction_hash=transaction_hash, severity=ErrorSeverity.HIGH)
        self.context.update({
            'error_message': error_message,
            'blockchain_error_code': error_code
        })


class InsufficientGasError(BlockchainError):
    """Onvoldoende gas/fees"""
    
    def __init__(self, required_fee: float, available_balance: float):
        message = f"Insufficient gas: required {required_fee:.6f} SOL, available {available_balance:.6f} SOL"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context.update({
            'required_fee': required_fee,
            'available_balance': available_balance
        })


class InvalidAddressError(BlockchainError):
    """Ongeldig Solana address"""
    
    def __init__(self, address: str, address_type: str = "unknown"):
        message = f"Invalid {address_type} address: {address}"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context.update({
            'invalid_address': address,
            'address_type': address_type
        })


class TokenNotFoundError(BlockchainError):
    """Token niet gevonden op blockchain"""
    
    def __init__(self, token_address: str):
        message = f"Token not found on blockchain: {token_address}"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context['token_address'] = token_address


# =============================================================================
# DATA EXCEPTIONS
# =============================================================================

class DataError(BotBaseException):
    """Data gerelateerde errors"""
    
    def __init__(self, message: str, data_source: str = None, **kwargs):
        super().__init__(message, error_code="DATA_ERROR", **kwargs)
        self.data_source = data_source
        if data_source:
            self.context['data_source'] = data_source


class DataValidationError(DataError):
    """Data validatie gefaald"""
    
    def __init__(self, field_name: str, value: Any, validation_rule: str, data_source: str = None):
        message = f"Data validation failed: {field_name}={value} (rule: {validation_rule})"
        
        super().__init__(message, data_source=data_source, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'field_name': field_name,
            'invalid_value': value,
            'validation_rule': validation_rule
        })


class DataCorruptionError(DataError):
    """Data corruptie gedetecteerd"""
    
    def __init__(self, file_path: str, corruption_type: str = None):
        message = f"Data corruption detected: {file_path}"
        if corruption_type:
            message += f" ({corruption_type})"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context.update({
            'file_path': file_path,
            'corruption_type': corruption_type
        })


class CacheError(DataError):
    """Cache gerelateerde error"""
    
    def __init__(self, operation: str, cache_key: str = None, reason: str = None):
        message = f"Cache {operation} failed"
        if cache_key:
            message += f" for key: {cache_key}"
        if reason:
            message += f" - {reason}"
        
        super().__init__(message, severity=ErrorSeverity.LOW)
        self.context.update({
            'operation': operation,
            'cache_key': cache_key,
            'reason': reason
        })


# =============================================================================
# MONITORING EXCEPTIONS
# =============================================================================

class MonitoringError(BotBaseException):
    """Monitoring gerelateerde errors"""
    
    def __init__(self, message: str, platform: str = None, **kwargs):
        super().__init__(message, error_code="MONITORING_ERROR", **kwargs)
        self.platform = platform
        if platform:
            self.context['platform'] = platform


class TokenDiscoveryError(MonitoringError):
    """Token discovery gefaald"""
    
    def __init__(self, platform: str, reason: str = None):
        message = f"Token discovery failed on {platform}"
        if reason:
            message += f": {reason}"
        
        super().__init__(message, platform=platform, severity=ErrorSeverity.MEDIUM)
        self.context['reason'] = reason


class PriceDataError(MonitoringError):
    """Prijs data ophalen gefaald"""
    
    def __init__(self, token_address: str, data_source: str = None, reason: str = None):
        message = f"Failed to get price data for {token_address[:8]}..."
        if data_source:
            message += f" from {data_source}"
        if reason:
            message += f": {reason}"
        
        super().__init__(message, severity=ErrorSeverity.MEDIUM)
        self.context.update({
            'token_address': token_address,
            'data_source': data_source,
            'reason': reason
        })


# =============================================================================
# SYSTEM EXCEPTIONS
# =============================================================================

class SystemError(BotBaseException):
    """Systeem gerelateerde errors"""
    
    def __init__(self, message: str, component: str = None, **kwargs):
        super().__init__(message, error_code="SYSTEM_ERROR", **kwargs)
        self.component = component
        if component:
            self.context['component'] = component


class ResourceExhaustionError(SystemError):
    """Systeem resources uitgeput"""
    
    def __init__(self, resource_type: str, current_usage: float, limit: float):
        message = f"{resource_type} exhaustion: {current_usage:.1f}% (limit: {limit:.1f}%)"
        
        super().__init__(message, severity=ErrorSeverity.CRITICAL)
        self.context.update({
            'resource_type': resource_type,
            'current_usage': current_usage,
            'limit': limit
        })


class DiskSpaceError(SystemError):
    """Onvoldoende disk ruimte"""
    
    def __init__(self, available_gb: float, required_gb: float, path: str = None):
        message = f"Insufficient disk space: {available_gb:.2f}GB available, {required_gb:.2f}GB required"
        if path:
            message += f" at {path}"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context.update({
            'available_gb': available_gb,
            'required_gb': required_gb,
            'path': path
        })


class MemoryError(SystemError):
    """Memory gerelateerde errors"""
    
    def __init__(self, operation: str, memory_mb: float, available_mb: float):
        message = f"Memory error in {operation}: {memory_mb:.1f}MB required, {available_mb:.1f}MB available"
        
        super().__init__(message, severity=ErrorSeverity.HIGH)
        self.context.update({
            'operation': operation,
            'required_memory_mb': memory_mb,
            'available_memory_mb': available_mb
        })


# =============================================================================
# EXCEPTION HANDLER UTILITIES
# =============================================================================

class ExceptionHandler:
    """Utility class voor exception handling"""
    
    @staticmethod
    def log_exception(exception: Exception, logger = None) -> None:
        """Log exception met juiste level"""
        if logger is None:
            import logging
            logger = logging.getLogger(__name__)
        
        if isinstance(exception, BotBaseException):
            # Use severity to determine log level
            if exception.severity == ErrorSeverity.CRITICAL:
                logger.critical(f"CRITICAL ERROR: {exception}")
            elif exception.severity == ErrorSeverity.HIGH:
                logger.error(f"ERROR: {exception}")
            elif exception.severity == ErrorSeverity.MEDIUM:
                logger.warning(f"WARNING: {exception}")
            else:
                logger.info(f"INFO: {exception}")
            
            # Log context if available
            if exception.context:
                logger.debug(f"Context: {exception.context}")
        else:
            # Standard exception
            logger.error(f"Unexpected error: {exception}")
    
    @staticmethod
    def should_retry(exception: Exception) -> bool:
        """Bepaal of operatie retry moet worden"""
        if isinstance(exception, BotBaseException):
            # Retry op netwerk errors, maar niet op security errors
            if isinstance(exception, (NetworkError, APIRateLimitError)):
                return True
            elif isinstance(exception, (SecurityError, ConfigurationError)):
                return False
            elif exception.severity in [ErrorSeverity.LOW, ErrorSeverity.MEDIUM]:
                return True
        
        return False
    
    @staticmethod
    def get_retry_delay(exception: Exception, attempt: int) -> float:
        """Verkrijg retry delay in seconden"""
        base_delay = 1.0
        
        if isinstance(exception, APIRateLimitError):
            # Longer delay for rate limits  
            base_delay = 60.0
        elif isinstance(exception, NetworkTimeoutError):
            base_delay = 5.0
        elif isinstance(exception, BotBaseException):
            if exception.severity == ErrorSeverity.HIGH:
                base_delay = 10.0
        
        # Exponential backoff
        return min(base_delay * (2 ** attempt), 300)  # Max 5 minutes
    
    @staticmethod
    def format_error_message(exception: Exception) -> str:
        """Format error message voor gebruiker"""
        if isinstance(exception, BotBaseException):
            # Use custom formatting for bot exceptions
            severity_emoji = {
                ErrorSeverity.LOW: "ℹ️",
                ErrorSeverity.MEDIUM: "⚠️", 
                ErrorSeverity.HIGH: "❌",
                ErrorSeverity.CRITICAL: "🚨"
            }
            
            emoji = severity_emoji.get(exception.severity, "❌")
            return f"{emoji} {exception}"
        else:
            return f"❌ {exception}"


# =============================================================================
# CUSTOM EXCEPTION CONTEXT MANAGER
# =============================================================================

class ExceptionContext:
    """Context manager voor enhanced exception handling"""
    
    def __init__(self, operation: str, logger = None, suppress_errors: bool = False):
        self.operation = operation
        self.logger = logger
        self.suppress_errors = suppress_errors
        self.start_time = None
    
    def __enter__(self):
        import time
        self.start_time = time.time()
        if self.logger:
            self.logger.debug(f"Starting operation: {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        duration = time.time() - self.start_time if self.start_time else 0
        
        if exc_type is None:
            # Success
            if self.logger:
                self.logger.debug(f"Operation completed: {self.operation} ({duration:.3f}s)")
        else:
            # Exception occurred
            if self.logger:
                ExceptionHandler.log_exception(exc_val, self.logger)
                self.logger.error(f"Operation failed: {self.operation} ({duration:.3f}s)")
            
            # Return True to suppress the exception if requested
            return self.suppress_errors


# =============================================================================
# EXCEPTION FACTORY
# =============================================================================

class ExceptionFactory:
    """Factory voor het maken van specifieke exceptions"""
    
    @staticmethod
    def create_trading_error(error_type: str, **kwargs) -> TradingError:
        """Maak trading error op basis van type"""
        error_classes = {
            'insufficient_balance': InsufficientBalanceError,
            'slippage_exceeded': SlippageExceededError,
            'trade_execution': TradeExecutionError,
            'position_not_found': PositionNotFoundError,
            'max_positions': MaxPositionsReachedError
        }
        
        error_class = error_classes.get(error_type, TradingError)
        return error_class(**kwargs)
    
    @staticmethod
    def create_security_error(error_type: str, **kwargs) -> SecurityError:
        """Maak security error op basis van type"""
        error_classes = {
            'honeypot': HoneypotDetectedError,
            'rugpull': RugpullRiskError,
            'contract_verification': ContractVerificationError,
            'security_timeout': SecurityCheckTimeoutError
        }
        
        error_class = error_classes.get(error_type, SecurityError)
        return error_class(**kwargs)
    
    @staticmethod
    def create_network_error(error_type: str, **kwargs) -> NetworkError:
        """Maak network error op basis van type"""
        error_classes = {
            'rpc_connection': RPCConnectionError,
            'api_rate_limit': APIRateLimitError,
            'network_timeout': NetworkTimeoutError,
            'invalid_response': InvalidResponseError
        }
        
        error_class = error_classes.get(error_type, NetworkError)
        return error_class(**kwargs)


# Export all exception classes
__all__ = [
    # Base classes
    'BotBaseException', 'ErrorSeverity',
    
    # Configuration exceptions
    'ConfigurationError', 'InvalidConfigValueError', 'MissingConfigError',
    
    # Trading exceptions
    'TradingError', 'InsufficientBalanceError', 'SlippageExceededError',
    'TradeExecutionError', 'PositionNotFoundError', 'MaxPositionsReachedError',
    
    # Security exceptions
    'SecurityError', 'HoneypotDetectedError', 'RugpullRiskError',
    'ContractVerificationError', 'SecurityCheckTimeoutError',
    
    # Network exceptions
    'NetworkError', 'RPCConnectionError', 'APIRateLimitError',
    'NetworkTimeoutError', 'InvalidResponseError',
    
    # AI exceptions
    'AIError', 'ModelLoadingError', 'PredictionError',
    'InsufficientDataError', 'ModelAccuracyError',
    
    # Blockchain exceptions
    'BlockchainError', 'TransactionError', 'InsufficientGasError',
    'InvalidAddressError', 'TokenNotFoundError',
    
    # Data exceptions
    'DataError', 'DataValidationError', 'DataCorruptionError', 'CacheError',
    
    # Monitoring exceptions
    'MonitoringError', 'TokenDiscoveryError', 'PriceDataError',
    
    # System exceptions
    'SystemError', 'ResourceExhaustionError', 'DiskSpaceError', 'MemoryError',
    
    # Utilities
    'ExceptionHandler', 'ExceptionContext', 'ExceptionFactory'
]


if __name__ == "__main__":
    print("🚨 Testing Bot Exceptions...")
    
    # Test verschillende exception types
    try:
        raise HoneypotDetectedError("test_token_address", 85.5, "Cannot sell token")
    except BotBaseException as e:
        print(f"✅ Honeypot Exception: {e}")
        print(f"   Severity: {e.severity.value}")
        print(f"   Context: {e.context}")
    
    try:
        raise InsufficientBalanceError(1.0, 0.5, "test_token")
    except BotBaseException as e:
        print(f"✅ Balance Exception: {e}")
        ExceptionHandler.log_exception(e)
    
    # Test exception factory
    network_error = ExceptionFactory.create_network_error(
        'rpc_connection', 
        endpoint="https://test.com",
        reason="Connection timeout"
    )
    print(f"✅ Factory Exception: {network_error}")
    
    print("🎯 Exception testing completed!")