"""
Main Configuration - Configuratie management voor de bot
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
import logging

from models.config import BotConfig, TradingMode, SecurityConfig, AIConfig, MonitoringConfig
from utils.validators import validate_bot_config


logger = logging.getLogger(__name__)


class ConfigManager:
    """Configuratie manager voor de bot"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_file = self.config_dir / "settings.json"
        self.backup_dir = self.config_dir / "backups"
        
        # Ensure directories exist
        self.config_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Current config
        self._current_config: Optional[BotConfig] = None
    
    def load_config(self, config_file: str = None) -> BotConfig:
        """Laad configuratie van bestand"""
        if config_file:
            config_path = Path(config_file)
        else:
            config_path = self.config_file
        
        try:
            if config_path.exists():
                logger.info(f"Loading configuration from: {config_path}")
                
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # Validate configuration
                is_valid, errors, sanitized = validate_bot_config(config_data)
                
                if not is_valid:
                    logger.error(f"Invalid configuration: {errors}")
                    raise ValueError(f"Configuration validation failed: {', '.join(errors)}")
                
                # Convert string back to enum
                if 'trading_mode' in sanitized:
                    if isinstance(sanitized['trading_mode'], str):
                        sanitized['trading_mode'] = TradingMode(sanitized['trading_mode'])
                
                # Create config object
                config = BotConfig(**sanitized)
                self._current_config = config
                
                logger.info(f"✅ Configuration loaded successfully ({config.trading_mode.value} mode)")
                return config
            
            else:
                logger.info("No configuration file found, using defaults")
                return self.create_default_config()
                
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            logger.info("Using default configuration")
            return self.create_default_config()
    
    def save_config(self, config: BotConfig, backup: bool = True) -> bool:
        """Sla configuratie op naar bestand"""
        try:
            # Create backup if requested
            if backup and self.config_file.exists():
                self._create_backup()
            
            # Convert config to dict
            config_dict = asdict(config)
            
            # Convert enum to string for JSON serialization
            if 'trading_mode' in config_dict:
                config_dict['trading_mode'] = config_dict['trading_mode'].value
            
            # Don't save private key for security
            if 'wallet_private_key' in config_dict and config_dict['wallet_private_key']:
                config_dict['wallet_private_key'] = "***CONFIGURED***"
            
            # Save to file
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            self._current_config = config
            logger.info(f"✅ Configuration saved to: {self.config_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def create_default_config(self) -> BotConfig:
        """Maak default configuratie"""
        config = BotConfig(
            trading_mode=TradingMode.PAPER_TRADING,
            paper_trading_balance=10.0,
            investment_amount_sol=0.1,
            take_profit_percentage=50.0,
            stop_loss_percentage=-30.0,
            max_concurrent_positions=5,
            slippage_tolerance=5.0,
            rpc_endpoint="https://api.mainnet-beta.solana.com",
            max_honeypot_score=20.0,
            max_rugpull_risk=60.0,
            min_ai_confidence=0.7
        )
        
        # Save default config
        self.save_config(config, backup=False)
        self._current_config = config
        
        logger.info("✅ Default configuration created")
        return config
    
    def get_current_config(self) -> Optional[BotConfig]:
        """Verkrijg huidige configuratie"""
        return self._current_config
    
    def update_config(self, **kwargs) -> bool:
        """Update configuratie parameters"""
        if not self._current_config:
            logger.error("No current configuration to update")
            return False
        
        try:
            # Create new config with updated values
            current_dict = asdict(self._current_config)
            current_dict.update(kwargs)
            
            # Validate updated config
            is_valid, errors, sanitized = validate_bot_config(current_dict)
            
            if not is_valid:
                logger.error(f"Invalid configuration update: {errors}")
                return False
            
            # Create and save updated config
            updated_config = BotConfig(**sanitized)
            return self.save_config(updated_config)
            
        except Exception as e:
            logger.error(f"Failed to update configuration: {e}")
            return False
    
    def _create_backup(self) -> None:
        """Maak backup van huidige configuratie"""
        try:
            from datetime import datetime
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self.backup_dir / f"settings_backup_{timestamp}.json"
            
            # Copy current config to backup
            import shutil
            shutil.copy2(self.config_file, backup_file)
            
            logger.debug(f"Configuration backup created: {backup_file}")
            
            # Keep only last 10 backups
            self._cleanup_old_backups()
            
        except Exception as e:
            logger.warning(f"Failed to create configuration backup: {e}")
    
    def _cleanup_old_backups(self, keep_count: int = 10) -> None:
        """Cleanup oude backup bestanden"""
        try:
            backup_files = list(self.backup_dir.glob("settings_backup_*.json"))
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Remove old backups
            for backup_file in backup_files[keep_count:]:
                backup_file.unlink()
                logger.debug(f"Removed old backup: {backup_file}")
                
        except Exception as e:
            logger.warning(f"Failed to cleanup old backups: {e}")
    
    def restore_backup(self, backup_file: str = None) -> bool:
        """Herstel configuratie van backup"""
        try:
            if backup_file:
                backup_path = Path(backup_file)
            else:
                # Use most recent backup
                backup_files = list(self.backup_dir.glob("settings_backup_*.json"))
                if not backup_files:
                    logger.error("No backup files found")
                    return False
                
                backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                backup_path = backup_files[0]
            
            if not backup_path.exists():
                logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Load backup
            config = self.load_config(str(backup_path))
            
            # Save as current config
            success = self.save_config(config, backup=False)
            
            if success:
                logger.info(f"✅ Configuration restored from backup: {backup_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to restore backup: {e}")
            return False
    
    def export_config(self, export_file: str) -> bool:
        """Exporteer configuratie naar bestand"""
        try:
            if not self._current_config:
                logger.error("No configuration to export")
                return False
            
            export_path = Path(export_file)
            export_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create export data
            export_data = {
                'version': '1.0',
                'exported_at': datetime.now().isoformat(),
                'config': asdict(self._current_config)
            }
            
            # Convert enum to string
            if 'trading_mode' in export_data['config']:
                export_data['config']['trading_mode'] = export_data['config']['trading_mode'].value
            
            # Remove sensitive data
            if 'wallet_private_key' in export_data['config']:
                export_data['config']['wallet_private_key'] = None
            
            # Save export
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Configuration exported to: {export_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export configuration: {e}")
            return False
    
    def import_config(self, import_file: str) -> bool:
        """Importeer configuratie van bestand"""
        try:
            import_path = Path(import_file)
            
            if not import_path.exists():
                logger.error(f"Import file not found: {import_path}")
                return False
            
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # Extract config data
            if 'config' in import_data:
                config_data = import_data['config']
            else:
                config_data = import_data
            
            # Validate and load
            is_valid, errors, sanitized = validate_bot_config(config_data)
            
            if not is_valid:
                logger.error(f"Invalid imported configuration: {errors}")
                return False
            
            # Create and save config
            config = BotConfig(**sanitized)
            success = self.save_config(config)
            
            if success:
                logger.info(f"✅ Configuration imported from: {import_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to import configuration: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset configuratie naar defaults"""
        try:
            # Create backup first
            if self.config_file.exists():
                self._create_backup()
            
            # Create default config
            default_config = self.create_default_config()
            
            logger.info("✅ Configuration reset to defaults")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset configuration: {e}")
            return False
    
    def validate_current_config(self) -> tuple[bool, list[str]]:
        """Valideer huidige configuratie"""
        if not self._current_config:
            return False, ["No configuration loaded"]
        
        config_dict = asdict(self._current_config)
        is_valid, errors, _ = validate_bot_config(config_dict)
        
        return is_valid, errors
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Verkrijg configuratie samenvatting"""
        if not self._current_config:
            return {'status': 'No configuration loaded'}
        
        config = self._current_config
        
        return {
            'status': 'Loaded',
            'trading_mode': config.trading_mode.value,
            'investment_per_token': f"{config.investment_amount_sol} SOL",
            'take_profit': f"{config.take_profit_percentage}%",
            'stop_loss': f"{config.stop_loss_percentage}%",
            'max_positions': config.max_concurrent_positions,
            'slippage_tolerance': f"{config.slippage_tolerance}%",
            'paper_balance': f"{config.paper_trading_balance} SOL" if config.trading_mode == TradingMode.PAPER_TRADING else "N/A",
            'rpc_endpoint': config.rpc_endpoint,
            'security': {
                'max_honeypot_score': f"{config.max_honeypot_score}%",
                'max_rugpull_risk': f"{config.max_rugpull_risk}%",
                'min_ai_confidence': f"{config.min_ai_confidence:.1%}"
            }
        }


# =============================================================================
# ENVIRONMENT CONFIGURATION
# =============================================================================

class EnvironmentConfig:
    """Environment variables configuratie"""
    
    @staticmethod
    def load_from_env() -> Dict[str, Any]:
        """Laad configuratie van environment variables"""
        env_config = {}
        
        # Trading settings
        if os.getenv('TRADING_MODE'):
            env_config['trading_mode'] = os.getenv('TRADING_MODE')
        
        if os.getenv('INVESTMENT_AMOUNT_SOL'):
            env_config['investment_amount_sol'] = float(os.getenv('INVESTMENT_AMOUNT_SOL'))
        
        if os.getenv('TAKE_PROFIT_PERCENTAGE'):
            env_config['take_profit_percentage'] = float(os.getenv('TAKE_PROFIT_PERCENTAGE'))
        
        if os.getenv('STOP_LOSS_PERCENTAGE'):
            env_config['stop_loss_percentage'] = float(os.getenv('STOP_LOSS_PERCENTAGE'))
        
        if os.getenv('MAX_CONCURRENT_POSITIONS'):
            env_config['max_concurrent_positions'] = int(os.getenv('MAX_CONCURRENT_POSITIONS'))
        
        if os.getenv('SLIPPAGE_TOLERANCE'):
            env_config['slippage_tolerance'] = float(os.getenv('SLIPPAGE_TOLERANCE'))
        
        # Paper trading
        if os.getenv('PAPER_TRADING_BALANCE'):
            env_config['paper_trading_balance'] = float(os.getenv('PAPER_TRADING_BALANCE'))
        
        # Network settings
        if os.getenv('SOLANA_RPC_ENDPOINT'):
            env_config['rpc_endpoint'] = os.getenv('SOLANA_RPC_ENDPOINT')
        
        if os.getenv('SOLANA_PRIVATE_KEY'):
            env_config['wallet_private_key'] = os.getenv('SOLANA_PRIVATE_KEY')
        
        # Security settings
        if os.getenv('MAX_HONEYPOT_SCORE'):
            env_config['max_honeypot_score'] = float(os.getenv('MAX_HONEYPOT_SCORE'))
        
        if os.getenv('MAX_RUGPULL_RISK'):
            env_config['max_rugpull_risk'] = float(os.getenv('MAX_RUGPULL_RISK'))
        
        if os.getenv('MIN_AI_CONFIDENCE'):
            env_config['min_ai_confidence'] = float(os.getenv('MIN_AI_CONFIDENCE'))
        
        return env_config
    
    @staticmethod
    def create_env_template(file_path: str = ".env.example") -> bool:
        """Maak .env template bestand"""
        try:
            template_content = """
# Solana Sniping Bot Configuration
# Copy this file to .env and customize your settings

# Trading Mode (paper_trading or live_trading)
TRADING_MODE=paper_trading

# Investment Settings
INVESTMENT_AMOUNT_SOL=0.1
TAKE_PROFIT_PERCENTAGE=50.0
STOP_LOSS_PERCENTAGE=-30.0
MAX_CONCURRENT_POSITIONS=5
SLIPPAGE_TOLERANCE=5.0

# Paper Trading
PAPER_TRADING_BALANCE=10.0

# Solana Network
SOLANA_RPC_ENDPOINT=https://api.mainnet-beta.solana.com
# SOLANA_PRIVATE_KEY=your_private_key_here (only for live trading)

# Security Thresholds
MAX_HONEYPOT_SCORE=20.0
MAX_RUGPULL_RISK=60.0
MIN_AI_CONFIDENCE=0.7

# Logging
LOG_LEVEL=INFO
LOG_FILE=data/logs/bot.log

# API Keys (optional)
# BIRDEYE_API_KEY=your_api_key
# HELIUS_API_KEY=your_api_key
# SOLSCAN_API_KEY=your_api_key
""".strip()
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(template_content)
            
            logger.info(f"✅ Environment template created: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create environment template: {e}")
            return False


# =============================================================================
# CONFIGURATION PROFILES
# =============================================================================

class ConfigurationProfiles:
    """Voorgedefinieerde configuratie profielen"""
    
    @staticmethod
    def get_conservative_profile() -> BotConfig:
        """Conservatief trading profiel"""
        return BotConfig(
            trading_mode=TradingMode.PAPER_TRADING,
            paper_trading_balance=10.0,
            investment_amount_sol=0.05,
            take_profit_percentage=25.0,
            stop_loss_percentage=-15.0,
            max_concurrent_positions=3,
            slippage_tolerance=3.0,
            max_honeypot_score=15.0,
            max_rugpull_risk=40.0,
            min_ai_confidence=0.8,
            rpc_endpoint="https://api.mainnet-beta.solana.com"
        )
    
    @staticmethod
    def get_moderate_profile() -> BotConfig:
        """Gematigd trading profiel"""
        return BotConfig(
            trading_mode=TradingMode.PAPER_TRADING,
            paper_trading_balance=10.0,
            investment_amount_sol=0.1,
            take_profit_percentage=50.0,
            stop_loss_percentage=-30.0,
            max_concurrent_positions=5,
            slippage_tolerance=5.0,
            max_honeypot_score=20.0,
            max_rugpull_risk=60.0,
            min_ai_confidence=0.7,
            rpc_endpoint="https://api.mainnet-beta.solana.com"
        )
    
    @staticmethod
    def get_aggressive_profile() -> BotConfig:
        """Agressief trading profiel"""
        return BotConfig(
            trading_mode=TradingMode.PAPER_TRADING,
            paper_trading_balance=10.0,
            investment_amount_sol=0.2,
            take_profit_percentage=100.0,
            stop_loss_percentage=-50.0,
            max_concurrent_positions=10,
            slippage_tolerance=10.0,
            max_honeypot_score=30.0,
            max_rugpull_risk=75.0,
            min_ai_confidence=0.6,
            rpc_endpoint="https://api.mainnet-beta.solana.com"
        )
    
    @staticmethod
    def get_beginner_profile() -> BotConfig:
        """Beginner-vriendelijk profiel"""
        return BotConfig(
            trading_mode=TradingMode.PAPER_TRADING,
            paper_trading_balance=5.0,
            investment_amount_sol=0.01,
            take_profit_percentage=20.0,
            stop_loss_percentage=-10.0,
            max_concurrent_positions=2,
            slippage_tolerance=2.0,
            max_honeypot_score=10.0,
            max_rugpull_risk=30.0,
            min_ai_confidence=0.9,
            rpc_endpoint="https://api.mainnet-beta.solana.com"
        )
    
    @staticmethod
    def list_profiles() -> Dict[str, str]:
        """Lijst beschikbare profielen"""
        return {
            'conservative': 'Low risk, small positions, high security thresholds',
            'moderate': 'Balanced risk/reward, default settings',
            'aggressive': 'High risk/reward, larger positions, looser security',
            'beginner': 'Very safe settings for learning'
        }
    
    @staticmethod
    def get_profile(profile_name: str) -> Optional[BotConfig]:
        """Verkrijg profiel op naam"""
        profiles = {
            'conservative': ConfigurationProfiles.get_conservative_profile,
            'moderate': ConfigurationProfiles.get_moderate_profile,
            'aggressive': ConfigurationProfiles.get_aggressive_profile,
            'beginner': ConfigurationProfiles.get_beginner_profile
        }
        
        profile_func = profiles.get(profile_name.lower())
        return profile_func() if profile_func else None


# =============================================================================
# GLOBAL CONFIG MANAGER
# =============================================================================

# Global instance
_global_config_manager = None

def get_config_manager() -> ConfigManager:
    """Verkrijg global config manager instance"""
    global _global_config_manager
    if _global_config_manager is None:
        _global_config_manager = ConfigManager()
    return _global_config_manager


def load_config(config_file: str = None) -> BotConfig:
    """Convenience functie voor config laden"""
    return get_config_manager().load_config(config_file)


def save_config(config: BotConfig) -> bool:
    """Convenience functie voor config opslaan"""
    return get_config_manager().save_config(config)


def get_current_config() -> Optional[BotConfig]:
    """Verkrijg huidige configuratie"""
    return get_config_manager().get_current_config()


# =============================================================================
# TESTING FUNCTIONS
# =============================================================================

def test_config_manager():
    """Test configuration manager"""
    print("🧪 Testing Configuration Manager...")
    
    # Create test manager
    test_dir = "test_config"
    manager = ConfigManager(test_dir)
    
    # Test default config creation
    print("📋 Creating default configuration...")
    default_config = manager.create_default_config()
    print(f"✅ Default config: {default_config.trading_mode.value} mode")
    
    # Test config saving/loading
    print("💾 Testing save/load...")
    save_success = manager.save_config(default_config)
    print(f"✅ Save successful: {save_success}")
    
    loaded_config = manager.load_config()
    print(f"✅ Load successful: {loaded_config.trading_mode.value}")
    
    # Test config update
    print("🔄 Testing config update...")
    update_success = manager.update_config(investment_amount_sol=0.2)
    print(f"✅ Update successful: {update_success}")
    
    # Test profiles
    print("👤 Testing profiles...")
    conservative = ConfigurationProfiles.get_conservative_profile()
    print(f"✅ Conservative profile: {conservative.investment_amount_sol} SOL investment")
    
    aggressive = ConfigurationProfiles.get_aggressive_profile()
    print(f"✅ Aggressive profile: {aggressive.investment_amount_sol} SOL investment")
    
    # Test environment config
    print("🌍 Testing environment config...")
    os.environ['TRADING_MODE'] = 'paper_trading'
    os.environ['INVESTMENT_AMOUNT_SOL'] = '0.15'
    
    env_config = EnvironmentConfig.load_from_env()
    print(f"✅ Environment config loaded: {len(env_config)} settings")
    
    # Cleanup
    import shutil
    shutil.rmtree(test_dir, ignore_errors=True)
    
    print("🎯 Configuration manager testing completed!")


if __name__ == "__main__":
    # Import datetime for backup functionality
    from datetime import datetime
    
    test_config_manager()
    
    # Show available profiles
    print("\n📋 Available Configuration Profiles:")
    profiles = ConfigurationProfiles.list_profiles()
    for name, description in profiles.items():
        print(f"   {name}: {description}")
    
    # Create environment template
    print("\n🌍 Creating environment template...")
    EnvironmentConfig.create_env_template()
    
    print("\n✅ Configuration system ready!")