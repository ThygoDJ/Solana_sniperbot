"""
Solana Sniping Bot - Main Bot Class
Geherstructureerde versie van de originele bot code
Voor educatieve doeleinden - Test altijd eerst!
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime
from typing import Optional, Dict, List

# Import models
from models.config import BotConfig, TradingMode
from models.token import TokenInfo
from models.position import Position

# Import components (deze moeten nog gemaakt worden)
try:
    from bot.config_menu import ConfigurationMenu
    from trading.engine import TradingEngine
    from monitoring.token_monitor import TokenMonitor
    from security.security_checker import SecurityChecker
    from ai.decision_maker import AIDecisionMaker
    from blockchain.solana_client import SolanaClient
    from utils.backup import (
        save_positions_to_csv,
        save_trade_history_to_csv,
        save_bot_state
    )
except ImportError as e:
    print(f"⚠️ Import warning: {e}")
    print("💡 Some modules are not yet implemented. This is normal for development.")


class SolanaSnipingBot:
    """
    Hoofdklasse die alle componenten samenvoegt
    
    Features:
    - Menu-gestuurde configuratie
    - Paper en live trading modes
    - Geïntegreerde security checks
    - AI-powered beslissingen
    - Real-time monitoring
    """
    
    def __init__(self):
        # Create directories first
        os.makedirs('data/cache', exist_ok=True)
        os.makedirs('data/logs', exist_ok=True)
        os.makedirs('data/exports', exist_ok=True)
        os.makedirs('data/backups', exist_ok=True)
        
        # Initialize config and clients
        self.config: Optional[BotConfig] = None
        self.solana_client: Optional[SolanaClient] = None
        self.trading_engine: Optional[TradingEngine] = None
        
        # Core components - initialize with try/except for missing modules
        try:
            self.token_monitor = TokenMonitor()
            self.security_checker = SecurityChecker()
            self.ai_decision_maker = AIDecisionMaker()
        except NameError:
            # Fallback for missing components
            self.token_monitor = None
            self.security_checker = None
            self.ai_decision_maker = None
            
        # State tracking
        self.processed_tokens = set()
        self.running = False
        self.start_time = None
        
        # Statistics
        self.tokens_scanned = 0
        self.tokens_analyzed = 0
        self.positions_opened = 0
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Load cached tokens
        self.load_scanned_tokens()

    def load_scanned_tokens(self):
        """Load previously scanned tokens from cache"""
        cache_file = "data/cache/scanned_tokens.json"
        try:
            if os.path.exists(cache_file):
                with open(cache_file, "r") as f:
                    tokens = json.load(f)
                    self.processed_tokens = set(tokens)
                    self.logger.info(f"✅ Loaded {len(tokens)} cached tokens")
            else:
                self.processed_tokens = set()
                self.logger.info("ℹ️ No cache found, starting fresh")
        except Exception as e:
            self.logger.error(f"Error loading cached tokens: {e}")
            self.processed_tokens = set()

    def save_scanned_tokens(self):
        """Save scanned tokens to cache"""
        cache_file = "data/cache/scanned_tokens.json"
        try:
            os.makedirs(os.path.dirname(cache_file), exist_ok=True)
            with open(cache_file, "w") as f:
                json.dump(list(self.processed_tokens), f, indent=2)
            self.logger.debug(f"💾 Saved {len(self.processed_tokens)} tokens to cache")
        except Exception as e:
            self.logger.error(f"Error saving cached tokens: {e}")

    async def start(self):
        """Start de bot met configuratie menu"""
        try:
            self.logger.info("🤖 Starting Solana Sniping Bot...")
            
            # Show configuration menu
            await self._show_startup_menu()
            
            # Get configuration
            try:
                config_menu = ConfigurationMenu()
                self.config = await config_menu.show_main_menu()
            except NameError:
                # Fallback configuration if ConfigurationMenu is not implemented
                self.logger.warning("ConfigurationMenu not implemented, using default config")
                self.config = BotConfig()  # Use default config
            
            # Initialize all components
            await self._initialize_components()
            
            # Show final confirmation
            if not await self._confirm_start():
                self.logger.info("Bot startup cancelled by user")
                return
                
            # Start main loop
            self.start_time = time.time()
            await self._run_main_loop()
            
        except KeyboardInterrupt:
            self.logger.info("Bot stopped by user (Ctrl+C)")
        except Exception as e:
            self.logger.error(f"Unexpected error during startup: {e}")
            raise
        finally:
            await self._cleanup()
    
    async def _show_startup_menu(self):
        """Toont startup informatie en waarschuwingen"""
        print("\n" + "="*60)
        print("🤖 SOLANA MEME COIN SNIPING BOT")
        print("="*60)
        print("📚 EDUCATIEVE DOELEINDEN - HOOG RISICO TRADING")
        print("")
        print("⚠️  BELANGRIJKE WAARSCHUWINGEN:")
        print("• Cryptocurrency trading is extreem risicovol")
        print("• Je kunt al je geld verliezen")
        print("• Start ALTIJD met Paper Trading mode")
        print("• Investeer nooit meer dan je kunt missen")
        print("• Dit is geen financieel advies")
        print("")
        print("✅ AANBEVOLEN EERSTE STAPPEN:")
        print("1. Kies Paper Trading mode")
        print("2. Gebruik kleine bedragen (0.01-0.1 SOL)")
        print("3. Test uitgebreid voordat je live gaat")
        print("4. Lees alle documentatie")
        print("")
        print("🚀 Laten we beginnen met de configuratie...")
        print("="*60)
        
        # Wait for user acknowledgment
        input("\n📝 Druk Enter om door te gaan naar configuratie...")
    
    async def _initialize_components(self):
        """Initialiseer alle bot componenten"""
        self.logger.info("🔧 Initializing bot components...")
        
        try:
            # Initialize Solana client if available
            if 'SolanaClient' in globals():
                self.solana_client = SolanaClient(
                    rpc_endpoint=self.config.rpc_endpoint,
                    private_key=self.config.wallet_private_key if self.config.trading_mode == TradingMode.LIVE_TRADING else None
                )
                await self.solana_client.initialize()
            else:
                self.logger.warning("SolanaClient not available, using mock client")
                self.solana_client = None
            
            # Initialize trading engine if available
            if 'TradingEngine' in globals():
                self.trading_engine = TradingEngine(
                    config=self.config,
                    solana_client=self.solana_client
                )
            else:
                self.logger.warning("TradingEngine not available, using mock engine")
                self.trading_engine = MockTradingEngine(self.config)
            
            # Initialize other components
            if self.token_monitor:
                await self.token_monitor.initialize(self.config)
            
            if self.security_checker:
                await self.security_checker.initialize()
            
            if self.ai_decision_maker:
                self.ai_decision_maker.configure(self.config)
            
            self.logger.info(f"✅ All components initialized in {self.config.trading_mode.value.upper()} mode")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise
    
    async def _confirm_start(self) -> bool:
        """Finale bevestiging voordat bot start"""
        print(f"\n🎯 FINALE CONFIGURATIE BEVESTIGING")
        print("="*50)
        print(f"Trading Mode: {self.config.trading_mode.value.upper()}")
        
        if self.config.trading_mode == TradingMode.PAPER_TRADING:
            print(f"💰 Paper Balance: {self.config.paper_trading_balance} SOL")
            print("✅ Geen echt geld risico")
        else:
            print("🚨 LIVE TRADING - ECHT GELD RISICO!")
            print(f"💰 Investment per token: {self.config.investment_amount_sol} SOL")
        
        print(f"📈 Take Profit: +{self.config.take_profit_percentage}%")
        print(f"📉 Stop Loss: {self.config.stop_loss_percentage}%")
        print(f"🎯 Max Positions: {self.config.max_concurrent_positions}")
        print(f"🛡️  Honeypot Threshold: {self.config.max_honeypot_score}%")
        print(f"🛡️  Rugpull Threshold: {self.config.max_rugpull_risk}%")
        
        if self.config.trading_mode == TradingMode.LIVE_TRADING:
            print(f"\n🚨 LIVE TRADING FINAL WARNING!")
            print("Dit gebruikt ECHT GELD en kan leiden tot GROTE VERLIEZEN!")
            confirmation = input("Type 'START LIVE TRADING' om te bevestigen: ").strip()
            return confirmation == "START LIVE TRADING"
        else:
            confirmation = input(f"\n✅ Start Paper Trading? (j/N): ").strip().lower()
            return confirmation in ['j', 'ja', 'y', 'yes']
    
    async def _run_main_loop(self):
        """Hoofdloop van de bot"""
        self.running = True
        self.logger.info("🚀 Bot started - monitoring for new tokens...")
        
        # Start background tasks
        tasks = [
            asyncio.create_task(self._position_monitor_loop()),
            asyncio.create_task(self._status_display_loop()),
            asyncio.create_task(self._token_scanning_loop()),
            asyncio.create_task(self._periodic_backup_loop()),
            asyncio.create_task(self._periodic_cache_save()),
        ]
        
        try:
            # Run main monitoring loop
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            self.logger.info("🛑 Received stop signal")
            self.running = False
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
            self.running = False
        finally:
            # Cancel all tasks
            for task in tasks:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            
            # Final save
            self.save_scanned_tokens()
    
    async def _periodic_cache_save(self):
        """Periodically save scanned tokens cache"""
        while self.running:
            try:
                self.save_scanned_tokens()
                await asyncio.sleep(300)  # every 5 minutes
            except Exception as e:
                self.logger.error(f"Error in periodic cache save: {e}")
                await asyncio.sleep(300)
    
    async def _token_scanning_loop(self):
        """Hoofdloop voor token scanning"""
        while self.running:
            try:
                if self.token_monitor:
                    # Scan for new tokens
                    new_tokens = await self.token_monitor.scan_for_new_tokens()
                    self.tokens_scanned += len(new_tokens)
                    
                    # Process each new token
                    for token in new_tokens:
                        if token.address not in self.processed_tokens:
                            await self._process_new_token(token)
                            self.processed_tokens.add(token.address)
                            self.tokens_analyzed += 1
                else:
                    # Mock scanning for testing
                    await asyncio.sleep(10)
                
                # Wait before next scan
                await asyncio.sleep(10)  # 10 second intervals
                
            except Exception as e:
                self.logger.error(f"Error in token scanning: {e}")
                await asyncio.sleep(30)  # Wait longer on error
    
    async def _process_new_token(self, token_info: TokenInfo):
        """Processeert een nieuwe token met alle checks"""
        self.logger.info(f"🔍 Processing: {token_info.symbol} ({token_info.address[:8]}...)")
        
        try:
            if not self.security_checker or not self.ai_decision_maker:
                self.logger.warning("Security checker or AI decision maker not available")
                return
                
            # Perform security analysis
            security_result = await self.security_checker.analyze_token(token_info)
            
            # Apply security filters
            if not self._passes_security_filters(security_result):
                self.logger.info(f"❌ {token_info.symbol} failed security checks")
                return
            
            # Get AI decision
            ai_decision = self.ai_decision_maker.should_invest(token_info, security_result)
            
            # Check AI confidence
            if ai_decision['confidence'] < self.config.min_ai_confidence:
                self.logger.info(f"❌ {token_info.symbol} - Low AI confidence ({ai_decision['confidence']:.2f})")
                return
            
            # Execute trade if AI approves
            if ai_decision['decision']:
                self.logger.info(f"✅ {token_info.symbol} approved for trading!")
                self.logger.info(f"   AI Confidence: {ai_decision['confidence']:.2f}")
                self.logger.info(f"   Reason: {ai_decision['reason']}")
                
                position = await self.trading_engine.execute_buy_order(token_info, ai_decision)
                
                if position:
                    self.positions_opened += 1
                    self.logger.info(f"🎯 Position opened: {token_info.symbol}")
                else:
                    self.logger.warning(f"⚠️ Failed to open position for {token_info.symbol}")
            else:
                self.logger.info(f"❌ {token_info.symbol} rejected: {ai_decision['reason']}")
            
        except Exception as e:
            self.logger.error(f"Error processing token {token_info.address}: {e}")
    
    def _passes_security_filters(self, security_result: Dict) -> bool:
        """Controleert of token alle security filters passeert"""
        
        # Honeypot check
        honeypot_score = security_result.get('honeypot_score', 100)
        if honeypot_score > self.config.max_honeypot_score:
            return False
        
        # Rugpull risk check
        rugpull_risk = security_result.get('rugpull_risk', {}).get('risk_score', 100)
        if rugpull_risk > self.config.max_rugpull_risk:
            return False
        
        return True
    
    async def _position_monitor_loop(self):
        """Background loop voor position monitoring"""
        while self.running:
            try:
                if self.trading_engine:
                    await self.trading_engine.monitor_positions()
                await asyncio.sleep(10)  # Check every 10 seconds
            except Exception as e:
                self.logger.error(f"Error in position monitoring: {e}")
                await asyncio.sleep(30)

    async def _periodic_backup_loop(self):
        """Slaat periodiek positions, trade history en state op"""
        while self.running:
            try:
                if self.trading_engine:
                    positions = self.trading_engine.get_open_positions()
                    trades = self.trading_engine.get_trade_history()
                    state = self.get_current_state_as_dict()

                    # Only save if backup functions are available
                    try:
                        save_positions_to_csv(positions)
                        save_trade_history_to_csv(trades)
                        save_bot_state(state)
                        self.logger.info("💾 Backup saved successfully")
                    except NameError:
                        self.logger.debug("Backup functions not available")

            except Exception as e:
                self.logger.error(f"❌ Backup Error: {e}")

            await asyncio.sleep(3600)  # every 60 minutes

    async def _status_display_loop(self):
        """Background loop voor status updates"""
        while self.running:
            try:
                await asyncio.sleep(60)  # Every minute
                await self._display_status()
            except Exception as e:
                self.logger.error(f"Error in status display: {e}")
                await asyncio.sleep(60)
    
    async def _display_status(self):
        """Toont huidige bot status"""
        if not self.running:
            return
            
        # Get portfolio summary
        portfolio = self.trading_engine.get_portfolio_summary() if self.trading_engine else self._get_mock_portfolio()
        
        # Calculate runtime
        runtime_seconds = time.time() - self.start_time if self.start_time else 0
        runtime_hours = runtime_seconds / 3600
        
        print(f"\n{'='*60}")
        print(f"🤖 BOT STATUS - {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*60}")
        print(f"⏱️  Runtime: {runtime_hours:.1f} hours")
        print(f"🔍 Tokens Scanned: {self.tokens_scanned}")
        print(f"🧪 Tokens Analyzed: {self.tokens_analyzed}")
        print(f"🎯 Positions Opened: {self.positions_opened}")
        print(f"")
        print(f"💼 PORTFOLIO:")
        print(f"Mode: {portfolio['mode']}")
        
        if portfolio['mode'] == 'Paper Trading':
            print(f"💰 Balance: {portfolio['balance_sol']:.4f} SOL")
            print(f"📊 Total P&L: {portfolio['total_pnl']:.4f} SOL")
            print(f"📈 Win Rate: {portfolio['win_rate']:.1f}%")
            print(f"🔢 Total Trades: {portfolio['total_trades']}")
        
        print(f"🎯 Active Positions: {portfolio['active_positions']}")
        
        # Show active positions
        if portfolio['active_positions'] > 0:
            print(f"\n📋 ACTIVE POSITIONS:")
            for pos in portfolio.get('positions', [])[:5]:  # Show max 5
                emoji = "📈" if pos.profit_percentage > 0 else "📉" if pos.profit_percentage < 0 else "➡️"
                print(f"   {emoji} {pos.token_symbol}: {pos.profit_percentage:+.1f}%")
        
        print(f"{'='*60}\n")
    
    def _get_mock_portfolio(self):
        """Mock portfolio for testing when trading engine is not available"""
        return {
            'mode': 'Paper Trading (Mock)',
            'balance_sol': 10.0,
            'total_pnl': 0.0,
            'win_rate': 0.0,
            'total_trades': 0,
            'active_positions': 0,
            'positions': []
        }
    
    async def _cleanup(self):
        """Cleanup resources bij shutdown"""
        self.logger.info("🧹 Cleaning up resources...")
        
        try:
            # Stop all components
            if self.token_monitor:
                await self.token_monitor.cleanup()
            
            if self.security_checker:
                await self.security_checker.cleanup()
            
            if self.solana_client:
                await self.solana_client.cleanup()
            
            # Save final state
            self.save_scanned_tokens()
            await self._save_session_stats()
            
            self.logger.info("✅ Cleanup completed successfully")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    async def _save_session_stats(self):
        """Bewaar sessie statistieken"""
        try:
            runtime = time.time() - self.start_time if self.start_time else 0
            
            stats = {
                'session_start': self.start_time,
                'session_end': time.time(),
                'runtime_seconds': runtime,
                'tokens_scanned': self.tokens_scanned,
                'tokens_analyzed': self.tokens_analyzed,
                'positions_opened': self.positions_opened,
                'trading_mode': self.config.trading_mode.value if self.config else 'unknown'
            }
            
            # Log final statistics
            self.logger.info("📊 SESSION STATISTICS:")
            self.logger.info(f"Runtime: {runtime/3600:.1f} hours")
            self.logger.info(f"Tokens scanned: {self.tokens_scanned}")
            self.logger.info(f"Tokens analyzed: {self.tokens_analyzed}")
            self.logger.info(f"Positions opened: {self.positions_opened}")
            
            # Save to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            stats_file = f"data/exports/session_stats_{timestamp}.json"
            
            with open(stats_file, 'w') as f:
                json.dump(stats, f, indent=2)
            
            self.logger.info(f"📁 Session stats saved to: {stats_file}")
            
        except Exception as e:
            self.logger.error(f"Error saving session stats: {e}")
    
    def get_status(self) -> Dict:
        """Returns current bot status"""
        return {
            'running': self.running,
            'start_time': self.start_time,
            'runtime_seconds': time.time() - self.start_time if self.start_time else 0,
            'tokens_scanned': self.tokens_scanned,
            'tokens_analyzed': self.tokens_analyzed,
            'positions_opened': self.positions_opened,
            'trading_mode': self.config.trading_mode.value if self.config else None,
            'portfolio': self.trading_engine.get_portfolio_summary() if self.trading_engine else self._get_mock_portfolio()
        }
    
    def get_current_state_as_dict(self) -> Dict:
        """Returns current state as dictionary for backup"""
        return {
            'timestamp': time.time(),
            'tokens_scanned': self.tokens_scanned,
            'tokens_analyzed': self.tokens_analyzed,
            'positions_opened': self.positions_opened,
            'processed_tokens_count': len(self.processed_tokens),
            'config': {
                'trading_mode': self.config.trading_mode.value if self.config else None,
                'investment_amount_sol': self.config.investment_amount_sol if self.config else None,
                'max_concurrent_positions': self.config.max_concurrent_positions if self.config else None,
            }
        }


# Mock Trading Engine for testing when the real one is not available
class MockTradingEngine:
    """Mock trading engine for development/testing"""
    
    def __init__(self, config):
        self.config = config
        self.positions = []
        
    async def execute_buy_order(self, token_info, ai_decision):
        """Mock buy order execution"""
        print(f"🧪 Mock: Would buy {token_info.symbol}")
        return True
        
    async def monitor_positions(self):
        """Mock position monitoring"""
        pass
        
    def get_open_positions(self):
        """Mock open positions"""
        return []
        
    def get_trade_history(self):
        """Mock trade history"""
        return []
        
    def get_portfolio_summary(self):
        """Mock portfolio summary"""
        return {
            'mode': 'Paper Trading (Mock)',
            'balance_sol': 10.0,
            'total_pnl': 0.0,
            'win_rate': 0.0,
            'total_trades': 0,
            'active_positions': 0,
            'positions': []
        }