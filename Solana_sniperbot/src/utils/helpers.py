"""
Helper Functions - Utility functies voor de bot
"""

import asyncio
import json
import time
import hashlib
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal, ROUND_DOWN
import aiohttp
import logging


logger = logging.getLogger(__name__)


# =============================================================================
# TIME & DATE HELPERS
# =============================================================================

def get_current_timestamp() -> float:
    """Verkrijg huidige timestamp"""
    return time.time()


def get_current_datetime() -> datetime:
    """Verkrijg huidige datetime"""
    return datetime.now()


def format_timestamp(timestamp: float, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format timestamp naar string"""
    return datetime.fromtimestamp(timestamp).strftime(format_str)


def format_duration(seconds: float) -> str:
    """Format duration in menselijke taal"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    elif seconds < 86400:
        hours = seconds / 3600
        return f"{hours:.1f} hours"
    else:
        days = seconds / 86400
        return f"{days:.1f} days"


def is_within_time_range(timestamp: float, hours: float) -> bool:
    """Check of timestamp binnen X uren is"""
    current_time = time.time()
    return (current_time - timestamp) <= (hours * 3600)


# =============================================================================
# SOLANA HELPERS
# =============================================================================

def is_valid_solana_address(address: str) -> bool:
    """Valideer Solana wallet/token address"""
    if not isinstance(address, str):
        return False
    
    # Solana addresses zijn base58 encoded en 32-44 characters
    if len(address) < 32 or len(address) > 44:
        return False
    
    # Check voor geldige base58 characters
    base58_chars = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    return all(c in base58_chars for c in address)


def format_sol_amount(amount: float, decimals: int = 4) -> str:
    """Format SOL bedrag met juiste decimalen"""
    return f"{amount:.{decimals}f} SOL"


def format_token_amount(amount: float, decimals: int = 6) -> str:
    """Format token bedrag"""
    if amount >= 1_000_000:
        return f"{amount/1_000_000:.2f}M"
    elif amount >= 1_000:
        return f"{amount/1_000:.2f}K"
    else:
        return f"{amount:.{decimals}f}"


def lamports_to_sol(lamports: int) -> float:
    """Convert lamports naar SOL"""
    return lamports / 1_000_000_000


def sol_to_lamports(sol: float) -> int:
    """Convert SOL naar lamports"""
    return int(sol * 1_000_000_000)


def calculate_slippage(expected_amount: float, actual_amount: float) -> float:
    """Bereken slippage percentage"""
    if expected_amount == 0:
        return 0.0
    return ((expected_amount - actual_amount) / expected_amount) * 100


# =============================================================================
# FINANCIAL CALCULATIONS
# =============================================================================

def calculate_profit_percentage(entry_price: float, current_price: float) -> float:
    """Bereken profit percentage"""
    if entry_price == 0:
        return 0.0
    return ((current_price - entry_price) / entry_price) * 100


def calculate_profit_sol(entry_amount: float, entry_price: float, current_price: float) -> float:
    """Bereken profit in SOL"""
    if entry_price == 0:
        return 0.0
    return entry_amount * (current_price / entry_price) - entry_amount


def calculate_position_size(account_balance: float, risk_percentage: float, stop_loss_percentage: float) -> float:
    """Bereken position size op basis van risk management"""
    if stop_loss_percentage == 0:
        return 0.0
    
    risk_amount = account_balance * (risk_percentage / 100)
    position_size = risk_amount / (abs(stop_loss_percentage) / 100)
    
    return min(position_size, account_balance)


def calculate_compound_return(initial_amount: float, returns: List[float]) -> float:
    """Bereken compound return van lijst met returns"""
    final_amount = initial_amount
    for return_pct in returns:
        final_amount *= (1 + return_pct / 100)
    return ((final_amount - initial_amount) / initial_amount) * 100


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.0) -> float:
    """Bereken Sharpe ratio"""
    if not returns or len(returns) < 2:
        return 0.0
    
    import statistics
    
    avg_return = statistics.mean(returns)
    std_return = statistics.stdev(returns)
    
    if std_return == 0:
        return 0.0
    
    return (avg_return - risk_free_rate) / std_return


def calculate_max_drawdown(values: List[float]) -> float:
    """Bereken maximum drawdown"""
    if not values:
        return 0.0
    
    peak = values[0]
    max_drawdown = 0.0
    
    for value in values:
        if value > peak:
            peak = value
        
        drawdown = (peak - value) / peak * 100
        max_drawdown = max(max_drawdown, drawdown)
    
    return max_drawdown


# =============================================================================
# DATA VALIDATION & SANITIZATION
# =============================================================================

def sanitize_token_symbol(symbol: str) -> str:
    """Sanitize token symbol"""
    if not isinstance(symbol, str):
        return "UNKNOWN"
    
    # Remove special characters, keep alphanumeric only
    clean_symbol = re.sub(r'[^A-Za-z0-9]', '', symbol)
    
    # Limit length
    return clean_symbol[:10].upper()


def validate_percentage(value: float, min_val: float = -100, max_val: float = 1000) -> bool:
    """Valideer percentage waarde"""
    return isinstance(value, (int, float)) and min_val <= value <= max_val


def validate_positive_number(value: Union[int, float]) -> bool:
    """Valideer positief getal"""
    return isinstance(value, (int, float)) and value > 0


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp waarde tussen min en max"""
    return max(min_val, min(value, max_val))


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Veilige deling met fallback"""
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default


# =============================================================================
# STRING UTILITIES
# =============================================================================

def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate string met suffix"""
    if not isinstance(text, str):
        text = str(text)
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def format_number(number: Union[int, float], precision: int = 2) -> str:
    """Format nummer met duizendtallen separators"""
    try:
        if isinstance(number, float):
            return f"{number:,.{precision}f}"
        else:
            return f"{number:,}"
    except (ValueError, TypeError):
        return str(number)


def extract_numbers_from_string(text: str) -> List[float]:
    """Extract alle nummers uit string"""
    pattern = r'-?\d+\.?\d*'
    matches = re.findall(pattern, text)
    return [float(match) for match in matches]


def generate_unique_id(prefix: str = "", length: int = 8) -> str:
    """Genereer unieke ID"""
    import uuid
    unique_part = str(uuid.uuid4())[:length]
    return f"{prefix}{unique_part}" if prefix else unique_part


# =============================================================================
# HTTP & API HELPERS
# =============================================================================

async def make_http_request(
    url: str,
    method: str = "GET",
    headers: Dict = None,
    data: Dict = None,
    params: Dict = None,
    timeout: int = 30,
    retries: int = 3
) -> Optional[Dict]:
    """Maak HTTP request met retry logic"""
    
    if headers is None:
        headers = {'User-Agent': 'Solana-Bot/1.0'}
    
    for attempt in range(retries):
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as session:
                async with session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                    params=params
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.warning(f"HTTP {response.status} for {url}")
                        
        except asyncio.TimeoutError:
            logger.warning(f"Timeout for {url} (attempt {attempt + 1})")
        except Exception as e:
            logger.error(f"HTTP error for {url} (attempt {attempt + 1}): {e}")
        
        if attempt < retries - 1:
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
    
    return None


def build_query_string(params: Dict[str, Any]) -> str:
    """Build query string van parameters"""
    if not params:
        return ""
    
    query_parts = []
    for key, value in params.items():
        if value is not None:
            query_parts.append(f"{key}={value}")
    
    return "&".join(query_parts)


# =============================================================================
# CACHING UTILITIES
# =============================================================================

class SimpleCache:
    """Eenvoudige in-memory cache"""
    
    def __init__(self, default_ttl: int = 300):  # 5 minutes default
        self.cache = {}
        self.default_ttl = default_ttl
    
    def get(self, key: str) -> Optional[Any]:
        """Verkrijg waarde uit cache"""
        if key in self.cache:
            value, expiry = self.cache[key]
            if time.time() < expiry:
                return value
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Zet waarde in cache"""
        if ttl is None:
            ttl = self.default_ttl
        
        expiry = time.time() + ttl
        self.cache[key] = (value, expiry)
    
    def clear(self) -> None:
        """Clear hele cache"""
        self.cache.clear()
    
    def clean_expired(self) -> int:
        """Remove expired entries"""
        current_time = time.time()
        expired_keys = [
            key for key, (_, expiry) in self.cache.items()
            if current_time >= expiry
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        return len(expired_keys)


# Global cache instance
_global_cache = SimpleCache()


def cache_get(key: str) -> Optional[Any]:
    """Verkrijg waarde uit global cache"""
    return _global_cache.get(key)


def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    """Zet waarde in global cache"""
    _global_cache.set(key, value, ttl)


def cache_clear() -> None:
    """Clear global cache"""
    _global_cache.clear()


# =============================================================================
# FILE & DATA UTILITIES
# =============================================================================

def safe_json_load(file_path: str, default: Any = None) -> Any:
    """Veilig JSON bestand laden"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, Exception) as e:
        logger.warning(f"Failed to load JSON from {file_path}: {e}")
        return default


def safe_json_save(data: Any, file_path: str) -> bool:
    """Veilig JSON bestand opslaan"""
    try:
        import os
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Failed to save JSON to {file_path}: {e}")
        return False


def get_file_size(file_path: str) -> int:
    """Verkrijg bestandsgrootte in bytes"""
    try:
        import os
        return os.path.getsize(file_path)
    except (FileNotFoundError, OSError):
        return 0


def ensure_directory(directory: str) -> bool:
    """Zorg dat directory bestaat"""
    try:
        import os
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Failed to create directory {directory}: {e}")
        return False


# =============================================================================
# HASH & CRYPTO UTILITIES
# =============================================================================

def hash_string(text: str, algorithm: str = "sha256") -> str:
    """Hash string met opgegeven algorithm"""
    hash_obj = hashlib.new(algorithm)
    hash_obj.update(text.encode('utf-8'))
    return hash_obj.hexdigest()


def generate_signature(data: str, secret: str) -> str:
    """Genereer HMAC signature"""
    import hmac
    return hmac.new(
        secret.encode('utf-8'),
        data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


# =============================================================================
# ASYNC UTILITIES
# =============================================================================

async def run_with_timeout(coro, timeout_seconds: float, default=None):
    """Run coroutine met timeout"""
    try:
        return await asyncio.wait_for(coro, timeout=timeout_seconds)
    except asyncio.TimeoutError:
        logger.warning(f"Operation timed out after {timeout_seconds}s")
        return default


async def batch_process(items: List[Any], batch_size: int, process_func, delay: float = 0):
    """Process items in batches met optionele delay"""
    results = []
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        
        # Process batch
        batch_results = []
        for item in batch:
            result = await process_func(item)
            batch_results.append(result)
        
        results.extend(batch_results)
        
        # Optional delay between batches
        if delay > 0 and i + batch_size < len(items):
            await asyncio.sleep(delay)
    
    return results


class RateLimiter:
    """Rate limiter voor API calls"""
    
    def __init__(self, max_calls: int, time_window: float):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = []
    
    async def acquire(self):
        """Acquire rate limit slot"""
        now = time.time()
        
        # Remove old calls outside time window
        self.calls = [call_time for call_time in self.calls if now - call_time < self.time_window]
        
        # If we're at the limit, wait
        if len(self.calls) >= self.max_calls:
            sleep_time = self.time_window - (now - self.calls[0])
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
                return await self.acquire()
        
        # Record this call
        self.calls.append(now)


# =============================================================================
# TESTING UTILITIES
# =============================================================================

def create_mock_token_info(symbol: str = "TEST", price: float = 0.001) -> Dict:
    """Maak mock token info voor testing"""
    return {
        'address': f"mock_address_{hash_string(symbol)[:8]}",
        'symbol': symbol,
        'name': f"Test Token {symbol}",
        'price_usd': price,
        'market_cap': price * 1000000,
        'volume_24h': price * 10000,
        'liquidity_usd': price * 50000,
        'discovered_at': datetime.now().isoformat()
    }


def generate_mock_price_series(initial_price: float, steps: int, volatility: float = 0.05) -> List[float]:
    """Genereer mock prijs serie voor testing"""
    import random
    
    prices = [initial_price]
    current_price = initial_price
    
    for _ in range(steps - 1):
        change = random.uniform(-volatility, volatility)
        current_price *= (1 + change)
        prices.append(current_price)
    
    return prices


# =============================================================================
# SYSTEM UTILITIES
# =============================================================================

def get_system_stats() -> Dict[str, float]:
    """Verkrijg systeem statistieken"""
    try:
        import psutil
        
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
            'network_sent': psutil.net_io_counters().bytes_sent,
            'network_recv': psutil.net_io_counters().bytes_recv
        }
    except ImportError:
        return {
            'cpu_percent': 0.0,
            'memory_percent': 0.0,
            'disk_percent': 0.0,
            'network_sent': 0,
            'network_recv': 0
        }


def check_disk_space(path: str = ".", min_gb: float = 1.0) -> bool:
    """Check of er genoeg disk space is"""
    try:
        import shutil
        total, used, free = shutil.disk_usage(path)
        free_gb = free / (1024**3)
        return free_gb >= min_gb
    except Exception:
        return True  # Assume OK if we can't check


# =============================================================================
# MAIN TESTING FUNCTION
# =============================================================================

def test_helpers():
    """Test alle helper functies"""
    print("🧪 Testing helper functions...")
    
    # Test time helpers
    print(f"Current timestamp: {get_current_timestamp()}")
    print(f"Formatted time: {format_timestamp(time.time())}")
    print(f"Duration format: {format_duration(3661)}")
    
    # Test Solana helpers
    test_address = "11111111111111111111111111111112"
    print(f"Valid Solana address: {is_valid_solana_address(test_address)}")
    print(f"Format SOL: {format_sol_amount(1.23456789)}")
    
    # Test financial calculations
    print(f"Profit %: {calculate_profit_percentage(100, 150)}")
    print(f"Sharpe ratio: {calculate_sharpe_ratio([10, -5, 15, 8, -2])}")
    
    # Test cache
    cache_set("test_key", "test_value", 10)
    print(f"Cache get: {cache_get('test_key')}")
    
    # Test system stats
    stats = get_system_stats()
    print(f"System stats: CPU {stats['cpu_percent']:.1f}%, RAM {stats['memory_percent']:.1f}%")
    
    print("✅ Helper functions test completed!")


if __name__ == "__main__":
    test_helpers()