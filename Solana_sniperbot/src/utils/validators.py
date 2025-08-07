"""
Input Validators - Validatie functies voor bot inputs
"""

import re
import logging
from typing import Any, Dict, List, Optional, Union, Tuple
from decimal import Decimal, InvalidOperation
from datetime import datetime
from models.config import TradingMode


logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception voor validatie fouten"""
    pass


class ValidationResult:
    """Resultaat van validatie"""
    
    def __init__(self, is_valid: bool, message: str = "", sanitized_value: Any = None):
        self.is_valid = is_valid
        self.message = message
        self.sanitized_value = sanitized_value
    
    def __bool__(self):
        return self.is_valid


# =============================================================================
# BASIC TYPE VALIDATORS
# =============================================================================

def validate_string(value: Any, min_length: int = 0, max_length: int = 1000, 
                   pattern: str = None, required: bool = True) -> ValidationResult:
    """Valideer string input"""
    
    if value is None:
        if required:
            return ValidationResult(False, "String is required")
        else:
            return ValidationResult(True, "", "")
    
    if not isinstance(value, str):
        value = str(value)
    
    # Length validation
    if len(value) < min_length:
        return ValidationResult(False, f"String must be at least {min_length} characters")
    
    if len(value) > max_length:
        return ValidationResult(False, f"String must be at most {max_length} characters")
    
    # Pattern validation
    if pattern and not re.match(pattern, value):
        return ValidationResult(False, f"String does not match required pattern")
    
    return ValidationResult(True, "", value.strip())


def validate_number(value: Any, min_val: float = None, max_val: float = None, 
                   allow_negative: bool = True, decimal_places: int = None) -> ValidationResult:
    """Valideer numerieke input"""
    
    if value is None:
        return ValidationResult(False, "Number is required")
    
    try:
        if isinstance(value, str):
            # Remove whitespace en komma's
            value = value.strip().replace(',', '')
            
        num_value = float(value)
        
        # Check for NaN or infinity
        if not isinstance(num_value, (int, float)) or str(num_value).lower() in ['nan', 'inf', '-inf']:
            return ValidationResult(False, "Invalid number format")
        
        # Negative check
        if not allow_negative and num_value < 0:
            return ValidationResult(False, "Number cannot be negative")
        
        # Range validation
        if min_val is not None and num_value < min_val:
            return ValidationResult(False, f"Number must be at least {min_val}")
        
        if max_val is not None and num_value > max_val:
            return ValidationResult(False, f"Number must be at most {max_val}")
        
        # Decimal places validation
        if decimal_places is not None:
            rounded_value = round(num_value, decimal_places)
            return ValidationResult(True, "", rounded_value)
        
        return ValidationResult(True, "", num_value)
        
    except (ValueError, TypeError, InvalidOperation):
        return ValidationResult(False, "Invalid number format")


def validate_integer(value: Any, min_val: int = None, max_val: int = None) -> ValidationResult:
    """Valideer integer input"""
    
    if value is None:
        return ValidationResult(False, "Integer is required")
    
    try:
        if isinstance(value, str):
            value = value.strip()
        
        int_value = int(float(value))  # Handle "5.0" -> 5
        
        # Range validation
        if min_val is not None and int_value < min_val:
            return ValidationResult(False, f"Integer must be at least {min_val}")
        
        if max_val is not None and int_value > max_val:
            return ValidationResult(False, f"Integer must be at most {max_val}")
        
        return ValidationResult(True, "", int_value)
        
    except (ValueError, TypeError):
        return ValidationResult(False, "Invalid integer format")


def validate_boolean(value: Any) -> ValidationResult:
    """Valideer boolean input"""
    
    if isinstance(value, bool):
        return ValidationResult(True, "", value)
    
    if isinstance(value, str):
        value_lower = value.lower().strip()
        if value_lower in ['true', '1', 'yes', 'y', 'on', 'enable', 'enabled']:
            return ValidationResult(True, "", True)
        elif value_lower in ['false', '0', 'no', 'n', 'off', 'disable', 'disabled']:
            return ValidationResult(True, "", False)
    
    if isinstance(value, (int, float)):
        return ValidationResult(True, "", bool(value))
    
    return ValidationResult(False, "Invalid boolean format")


# =============================================================================
# TRADING SPECIFIC VALIDATORS
# =============================================================================

def validate_sol_amount(value: Any, min_amount: float = 0.001, max_amount: float = 1000.0) -> ValidationResult:
    """Valideer SOL bedrag"""
    
    result = validate_number(value, min_val=min_amount, max_val=max_amount, 
                           allow_negative=False, decimal_places=6)
    
    if not result.is_valid:
        return result
    
    # Check for dust amounts
    if result.sanitized_value < 0.000001:
        return ValidationResult(False, "SOL amount too small (minimum 0.000001)")
    
    return ValidationResult(True, f"Valid SOL amount: {result.sanitized_value:.6f}", result.sanitized_value)


def validate_percentage(value: Any, min_pct: float = -100.0, max_pct: float = 1000.0) -> ValidationResult:
    """Valideer percentage waarde"""
    
    result = validate_number(value, min_val=min_pct, max_val=max_pct, decimal_places=2)
    
    if not result.is_valid:
        return result
    
    return ValidationResult(True, f"Valid percentage: {result.sanitized_value:.2f}%", result.sanitized_value)


def validate_slippage(value: Any) -> ValidationResult:
    """Valideer slippage tolerance"""
    
    result = validate_number(value, min_val=0.1, max_val=50.0, allow_negative=False, decimal_places=2)
    
    if not result.is_valid:
        return result
    
    # Warning voor hoge slippage
    if result.sanitized_value > 20.0:
        return ValidationResult(True, f"⚠️ High slippage ({result.sanitized_value:.2f}%) - consider reducing", 
                              result.sanitized_value)
    
    return ValidationResult(True, f"Valid slippage: {result.sanitized_value:.2f}%", result.sanitized_value)


def validate_trading_mode(value: Any) -> ValidationResult:
    """Valideer trading mode"""
    
    if isinstance(value, TradingMode):
        return ValidationResult(True, "", value)
    
    if isinstance(value, str):
        mode_mapping = {
            'paper': TradingMode.PAPER_TRADING,
            'paper_trading': TradingMode.PAPER_TRADING,
            'live': TradingMode.LIVE_TRADING,
            'live_trading': TradingMode.LIVE_TRADING
        }
        
        mode_key = value.lower().strip()
        if mode_key in mode_mapping:
            return ValidationResult(True, "", mode_mapping[mode_key])
    
    return ValidationResult(False, "Invalid trading mode. Use 'paper' or 'live'")


def validate_position_count(value: Any) -> ValidationResult:
    """Valideer aantal posities"""
    
    result = validate_integer(value, min_val=1, max_val=50)
    
    if not result.is_valid:
        return result
    
    # Warning voor veel posities
    if result.sanitized_value > 20:
        return ValidationResult(True, f"⚠️ Many positions ({result.sanitized_value}) may be hard to manage", 
                              result.sanitized_value)
    
    return ValidationResult(True, f"Valid position count: {result.sanitized_value}", result.sanitized_value)


# =============================================================================
# SOLANA SPECIFIC VALIDATORS
# =============================================================================

def validate_solana_address(value: Any, address_type: str = "any") -> ValidationResult:
    """Valideer Solana address"""
    
    if value is None:
        return ValidationResult(False, "Solana address is required")
    
    if not isinstance(value, str):
        return ValidationResult(False, "Solana address must be a string")
    
    address = value.strip()
    
    # Length check (Solana addresses zijn 32-44 chars in base58)
    if len(address) < 32 or len(address) > 44:
        return ValidationResult(False, f"Invalid address length: {len(address)} (expected 32-44)")
    
    # Base58 character check
    base58_chars = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    if not all(c in base58_chars for c in address):
        return ValidationResult(False, "Address contains invalid characters (not base58)")
    
    # Specific address type validation
    if address_type == "token" and address == "11111111111111111111111111111112":
        return ValidationResult(False, "System program address is not a valid token address")
    
    return ValidationResult(True, f"Valid Solana address: {address[:8]}...{address[-4:]}", address)


def validate_private_key(value: Any) -> ValidationResult:
    """Valideer Solana private key"""
    
    if value is None:
        return ValidationResult(False, "Private key is required for live trading")
    
    if not isinstance(value, str):
        return ValidationResult(False, "Private key must be a string")
    
    key = value.strip()
    
    # Check different formats
    if len(key) == 88:  # Base58 encoded
        base58_chars = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
        if all(c in base58_chars for c in key):
            return ValidationResult(True, "Valid private key (base58)", key)
    
    elif len(key) == 128:  # Hex encoded
        if all(c in "0123456789abcdefABCDEF" for c in key):
            return ValidationResult(True, "Valid private key (hex)", key)
    
    elif key.startswith('[') and key.endswith(']'):  # Array format
        try:
            import json
            key_array = json.loads(key)
            if isinstance(key_array, list) and len(key_array) == 64:
                return ValidationResult(True, "Valid private key (array)", key)
        except json.JSONDecodeError:
            pass
    
    return ValidationResult(False, "Invalid private key format")


def validate_rpc_endpoint(value: Any) -> ValidationResult:
    """Valideer RPC endpoint"""
    
    if value is None:
        return ValidationResult(False, "RPC endpoint is required")
    
    if not isinstance(value, str):
        return ValidationResult(False, "RPC endpoint must be a string")
    
    endpoint = value.strip()
    
    # URL format check
    url_pattern = r'^https?://[a-zA-Z0-9.-]+(?:\.[a-zA-Z]{2,})?(?::\d+)?(?:/.*)?
    if not re.match(url_pattern, endpoint):
        return ValidationResult(False, "Invalid URL format")
    
    # Should be HTTPS for security
    if not endpoint.startswith('https://'):
        return ValidationResult(True, "⚠️ Consider using HTTPS endpoint for security", endpoint)
    
    return ValidationResult(True, f"Valid RPC endpoint: {endpoint}", endpoint)


# =============================================================================
# SECURITY VALIDATORS
# =============================================================================

def validate_confidence_score(value: Any) -> ValidationResult:
    """Valideer confidence score (0.0 - 1.0)"""
    
    result = validate_number(value, min_val=0.0, max_val=1.0, allow_negative=False, decimal_places=3)
    
    if not result.is_valid:
        return result
    
    confidence_level = "Very Low" if result.sanitized_value < 0.3 else \
                      "Low" if result.sanitized_value < 0.5 else \
                      "Medium" if result.sanitized_value < 0.7 else \
                      "High" if result.sanitized_value < 0.9 else "Very High"
    
    return ValidationResult(True, f"Confidence: {result.sanitized_value:.1%} ({confidence_level})", 
                          result.sanitized_value)


def validate_risk_score(value: Any, risk_type: str = "general") -> ValidationResult:
    """Valideer risk score (0-100)"""
    
    result = validate_number(value, min_val=0.0, max_val=100.0, allow_negative=False, decimal_places=1)
    
    if not result.is_valid:
        return result
    
    # Risk level bepaling
    if result.sanitized_value < 20:
        risk_level = "Very Low"
        emoji = "🟢"
    elif result.sanitized_value < 40:
        risk_level = "Low"
        emoji = "🟡"
    elif result.sanitized_value < 60:
        risk_level = "Medium"
        emoji = "🟠"
    elif result.sanitized_value < 80:
        risk_level = "High"
        emoji = "🔴"
    else:
        risk_level = "Very High"
        emoji = "🚨"
    
    message = f"{emoji} {risk_type.title()} Risk: {result.sanitized_value:.1f}% ({risk_level})"
    
    return ValidationResult(True, message, result.sanitized_value)


# =============================================================================
# COMPOSITE VALIDATORS
# =============================================================================

def validate_bot_config(config_dict: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """Valideer complete bot configuratie"""
    
    errors = []
    sanitized_config = {}
    
    # Trading mode
    mode_result = validate_trading_mode(config_dict.get('trading_mode'))
    if mode_result.is_valid:
        sanitized_config['trading_mode'] = mode_result.sanitized_value
    else:
        errors.append(f"Trading Mode: {mode_result.message}")
    
    # Investment amount
    investment_result = validate_sol_amount(config_dict.get('investment_amount_sol'))
    if investment_result.is_valid:
        sanitized_config['investment_amount_sol'] = investment_result.sanitized_value
    else:
        errors.append(f"Investment Amount: {investment_result.message}")
    
    # Take profit percentage
    tp_result = validate_percentage(config_dict.get('take_profit_percentage'), min_pct=1.0, max_pct=1000.0)
    if tp_result.is_valid:
        sanitized_config['take_profit_percentage'] = tp_result.sanitized_value
    else:
        errors.append(f"Take Profit: {tp_result.message}")
    
    # Stop loss percentage
    sl_result = validate_percentage(config_dict.get('stop_loss_percentage'), min_pct=-99.0, max_pct=0.0)
    if sl_result.is_valid:
        sanitized_config['stop_loss_percentage'] = sl_result.sanitized_value
    else:
        errors.append(f"Stop Loss: {sl_result.message}")
    
    # Max positions
    pos_result = validate_position_count(config_dict.get('max_concurrent_positions'))
    if pos_result.is_valid:
        sanitized_config['max_concurrent_positions'] = pos_result.sanitized_value
    else:
        errors.append(f"Max Positions: {pos_result.message}")
    
    # Slippage
    slip_result = validate_slippage(config_dict.get('slippage_tolerance'))
    if slip_result.is_valid:
        sanitized_config['slippage_tolerance'] = slip_result.sanitized_value
    else:
        errors.append(f"Slippage: {slip_result.message}")
    
    # RPC endpoint
    rpc_result = validate_rpc_endpoint(config_dict.get('rpc_endpoint'))
    if rpc_result.is_valid:
        sanitized_config['rpc_endpoint'] = rpc_result.sanitized_value
    else:
        errors.append(f"RPC Endpoint: {rpc_result.message}")
    
    # Private key (only for live trading)
    if sanitized_config.get('trading_mode') == TradingMode.LIVE_TRADING:
        key_result = validate_private_key(config_dict.get('wallet_private_key'))
        if key_result.is_valid:
            sanitized_config['wallet_private_key'] = key_result.sanitized_value
        else:
            errors.append(f"Private Key: {key_result.message}")
    
    # Paper trading balance
    if sanitized_config.get('trading_mode') == TradingMode.PAPER_TRADING:
        balance_result = validate_sol_amount(config_dict.get('paper_trading_balance', 10.0), 
                                           min_amount=1.0, max_amount=10000.0)
        if balance_result.is_valid:
            sanitized_config['paper_trading_balance'] = balance_result.sanitized_value
        else:
            errors.append(f"Paper Balance: {balance_result.message}")
    
    # Security settings
    honeypot_result = validate_risk_score(config_dict.get('max_honeypot_score', 20.0), "honeypot")
    if honeypot_result.is_valid:
        sanitized_config['max_honeypot_score'] = honeypot_result.sanitized_value
    else:
        errors.append(f"Honeypot Threshold: {honeypot_result.message}")
    
    rugpull_result = validate_risk_score(config_dict.get('max_rugpull_risk', 60.0), "rugpull")
    if rugpull_result.is_valid:
        sanitized_config['max_rugpull_risk'] = rugpull_result.sanitized_value  
    else:
        errors.append(f"Rugpull Threshold: {rugpull_result.message}")
    
    confidence_result = validate_confidence_score(config_dict.get('min_ai_confidence', 0.7))
    if confidence_result.is_valid:
        sanitized_config['min_ai_confidence'] = confidence_result.sanitized_value
    else:
        errors.append(f"AI Confidence: {confidence_result.message}")
    
    is_valid = len(errors) == 0
    return is_valid, errors, sanitized_config


def validate_token_data(token_dict: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """Valideer token data"""
    
    errors = []
    sanitized_token = {}
    
    # Address (required)
    addr_result = validate_solana_address(token_dict.get('address'), 'token')
    if addr_result.is_valid:
        sanitized_token['address'] = addr_result.sanitized_value
    else:
        errors.append(f"Token Address: {addr_result.message}")
    
    # Symbol (required)
    symbol_result = validate_string(token_dict.get('symbol'), min_length=1, max_length=20)
    if symbol_result.is_valid:
        # Sanitize symbol
        symbol = re.sub(r'[^A-Za-z0-9]', '', symbol_result.sanitized_value).upper()
        sanitized_token['symbol'] = symbol[:10]  # Max 10 chars
    else:
        errors.append(f"Token Symbol: {symbol_result.message}")
    
    # Price (optional, maar als aanwezig moet het valid zijn)
    if 'price_usd' in token_dict:
        price_result = validate_number(token_dict['price_usd'], min_val=0.0, allow_negative=False)
        if price_result.is_valid:
            sanitized_token['price_usd'] = price_result.sanitized_value
        else:
            errors.append(f"Price USD: {price_result.message}")
    
    # Market cap (optional)
    if 'market_cap' in token_dict:
        mc_result = validate_number(token_dict['market_cap'], min_val=0.0, allow_negative=False)
        if mc_result.is_valid:
            sanitized_token['market_cap'] = mc_result.sanitized_value
        else:
            errors.append(f"Market Cap: {mc_result.message}")
    
    # Liquidity (optional)
    if 'liquidity_usd' in token_dict:
        liq_result = validate_number(token_dict['liquidity_usd'], min_val=0.0, allow_negative=False)
        if liq_result.is_valid:
            sanitized_token['liquidity_usd'] = liq_result.sanitized_value
        else:
            errors.append(f"Liquidity: {liq_result.message}")
    
    is_valid = len(errors) == 0
    return is_valid, errors, sanitized_token


# =============================================================================
# VALIDATION DECORATORS
# =============================================================================

def validate_input(**validators):
    """Decorator voor functie input validatie"""
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Valideer kwargs
            for param_name, validator_func in validators.items():
                if param_name in kwargs:
                    result = validator_func(kwargs[param_name])
                    if not result.is_valid:
                        raise ValidationError(f"Parameter '{param_name}': {result.message}")
                    kwargs[param_name] = result.sanitized_value
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


# =============================================================================
# INTERACTIVE VALIDATION
# =============================================================================

def get_validated_input(prompt: str, validator_func, max_attempts: int = 3) -> Any:
    """Vraag input van gebruiker met validatie"""
    
    for attempt in range(max_attempts):
        try:
            user_input = input(f"{prompt}: ").strip()
            
            result = validator_func(user_input)
            if result.is_valid:
                if result.message:
                    print(f"✅ {result.message}")
                return result.sanitized_value
            else:
                print(f"❌ {result.message}")
                if attempt < max_attempts - 1:
                    print(f"Please try again ({max_attempts - attempt - 1} attempts left)")
        
        except KeyboardInterrupt:
            print("\n👋 Input cancelled by user")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    
    print(f"❌ Max attempts ({max_attempts}) exceeded")
    return None


# =============================================================================
# TESTING FUNCTIONS
# =============================================================================

def test_validators():
    """Test alle validation functies"""
    print("🧪 Testing validation functions...")
    
    # Test basic validators
    print("\n📝 Testing basic validators:")
    print(f"String: {validate_string('test', min_length=2)}")
    print(f"Number: {validate_number('123.45', min_val=0, max_val=1000)}")
    print(f"Integer: {validate_integer('42', min_val=1, max_val=100)}")
    print(f"Boolean: {validate_boolean('true')}")
    
    # Test trading validators
    print("\n💰 Testing trading validators:")
    print(f"SOL amount: {validate_sol_amount('0.1')}")
    print(f"Percentage: {validate_percentage('50.5')}")
    print(f"Slippage: {validate_slippage('5.0')}")
    
    # Test Solana validators
    print("\n🌐 Testing Solana validators:")
    test_address = "11111111111111111111111111111112"
    print(f"Solana address: {validate_solana_address(test_address)}")
    print(f"RPC endpoint: {validate_rpc_endpoint('https://api.mainnet-beta.solana.com')}")
    
    # Test config validation
    print("\n⚙️ Testing config validation:")
    test_config = {
        'trading_mode': 'paper',
        'investment_amount_sol': '0.1',
        'take_profit_percentage': '50',
        'stop_loss_percentage': '-30',
        'max_concurrent_positions': '5',
        'slippage_tolerance': '5.0',
        'rpc_endpoint': 'https://api.mainnet-beta.solana.com',
        'paper_trading_balance': '10.0',
        'max_honeypot_score': '20.0',
        'max_rugpull_risk': '60.0',
        'min_ai_confidence': '0.7'
    }
    
    is_valid, errors, sanitized = validate_bot_config(test_config)
    print(f"Config valid: {is_valid}")
    if errors:
        print(f"Errors: {errors}")
    else:
        print(f"Sanitized keys: {list(sanitized.keys())}")
    
    print("\n✅ Validation tests completed!")


if __name__ == "__main__":
    test_validators()