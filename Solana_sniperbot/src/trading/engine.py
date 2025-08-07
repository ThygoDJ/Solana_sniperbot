"""
Ultra-Fast Trading Engine - Optimized for lightning-speed execution
Targets sub-5-second decision-to-execution pipeline
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import asdict
from enum import Enum

from ..models.config import BotConfig, TradingMode
from ..models.token import TokenInfo
from ..models.position import Position, PositionStatus
from ..monitoring.token_monitor import UltraFastTokenMonitor
from ..security.security_checker import UltraFastSecurityChecker
from ..ai.decision_maker import AIDecisionMaker
from ..blockchain.solana_client import SolanaClient
from ..blockchain.transaction_builder import TransactionBuilder
from ..utils.logger import get_logger


class ExecutionPriority(Enum):
    """Execution priority levels"""
    ULTRA_HIGH = "ultra_high"  # ≤4 second detections
    HIGH = "high"              # ≤10 second detections
    MEDIUM = "medium"          # ≤60 second detections
    LOW = "low"                # >60 second detections


class UltraFastTradingEngine:
    """
    Ultra-snelle trading engine voor immediate execution
    
    Features:
    - Sub-5-second decision pipeline
    - Priority-based execution queue
    - Parallel processing
    - Fail-fast safety mechanisms
    """
    
    def __init__(self, config: BotConfig):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Core components
        self.solana_client: Optional[SolanaClient] = None
        self.token_monitor: Optional[UltraFastTokenMonitor] = None
        self.security_checker: Optional[UltraFastSecurityChecker] = None
        self.ai_decision_maker: Optional[AIDecisionMaker] = None
        self.transaction_builder: Optional[TransactionBuilder] = None
        
        # Trading state
        self.is_running = False
        self.active_positions: Dict[str, Position] = {}
        self.pending_orders: Dict[str, Dict] = {}
        self.processed_tokens: set = set()
        
        # Execution queues (priority-based)
        self.execution_queues = {
            ExecutionPriority.ULTRA_HIGH: asyncio.Queue(maxsize=10),
            ExecutionPriority.HIGH: asyncio.Queue(maxsize=20),
            ExecutionPriority.MEDIUM: asyncio.Queue(maxsize=30),
            ExecutionPriority.LOW: asyncio.Queue(maxsize=50),
        }
        
        # Performance tracking
        self.performance_stats = {
            'total_tokens_analyzed': 0,
            'ultra_fast_processed': 0,    # ≤4 seconds detection-to-decision
            'fast_processed': 0,          # ≤10 seconds
            'decisions_made': 0,
            'trades_executed': 0,
            'successful_trades': 0,
            'failed_trades': 0,
            'avg_processing_time': 0.0,
            'fastest_processing_time': float('inf'),
            'total_profit_loss': 0.0,
        }
        
        # Risk management
        self.risk_limits = {
            'max_concurrent_positions': config.max_concurrent_positions,
            'max_position_size_sol': config.max_position_size_sol,
            'max_daily_trades': 100,  # Safety limit
            'max_losses_per_hour': 5,  # Stop after 5 losses in 1 hour
            'emergency_stop_loss_pct': -50.0,  # Emergency stop at -50%
        }
        
        # Rate limiting for ultra-fast execution
        self.execution_semaphore = asyncio.Semaphore(5)  # Max 5 concurrent executions
        self.last_trade_times = {}
        
    async def initialize(self):
        """Initialize alle engine components"""
        try:
            self.logger.info("🚀 Initializing UltraFastTradingEngine...")
            
            # Initialize core components
            self.solana_client = SolanaClient(self.config.rpc_endpoint)
            await self.solana_client.initialize()
            
            self.security_checker = UltraFastSecurityChecker(self.solana_client)
            await self.security_checker.initialize(self.config)
            
            self.token_monitor = UltraFastTokenMonitor()
            await self.token_monitor.initialize(self.config)
            
            self.ai_decision_maker = AIDecisionMaker()
            self.ai_decision_maker.configure(self.config)
            
            self.transaction_builder = TransactionBuilder(self.solana_client)
            await self.transaction_builder.initialize(self.config)
            
            self.logger.info("✅ UltraFastTradingEngine initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize trading engine: {e}")
            raise
    
    async def start_trading(self):
        """Start het ultra-fast trading process"""
        try:
            if self.is_running:
                self.logger.warning("Trading engine is already running")
                return
            
            self.is_running = True
            self.logger.info("🔥 ULTRA-FAST TRADING ENGINE STARTED 🔥")
            
            # Start core tasks
            tasks = [
                asyncio.create_task(self._token_discovery_loop()),
                asyncio.create_task(self._ultra_high_priority_executor()),
                asyncio.create_task(self._high_priority_executor()),
                asyncio.create_task(self._medium_priority_executor()),
                asyncio.create_task(self._low_priority_executor()),
                asyncio.create_task(self._position_monitoring_loop()),
                asyncio.create_task(self._performance_reporting_loop()),
            ]
            
            # Wait for any task to complete (shouldn't happen unless error)
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            
            # Cancel remaining tasks
            for task in pending:
                task.cancel()
            
            # Check for errors
            for task in done:
                try:
                    await task
                except Exception as e:
                    self.logger.error(f"Trading task failed: {e}")
                    
        except Exception as e:
            self.logger.error(f"Trading engine error: {e}")
        finally:
            self.is_running = False
            self.logger.info("🛑 Trading engine stopped")
    
    async def stop_trading(self):
        """Stop trading engine gracefully"""
        self.logger.info("⏹️ Stopping ultra-fast trading engine...")
        self.is_running = False
        
        # Close all positions if configured
        if self.config.close_positions_on_stop:
            await self._close_all_positions()
        
        # Cleanup components
        await self._cleanup_components()
        
    async def _token_discovery_loop(self):
        """Main token discovery loop - ultra-fast scanning"""
        self.logger.info("🔍 Token discovery loop started")
        
        scan_interval = 0.5  # Scan every 500ms for ultra-fast detection
        
        while self.is_running:
            try:
                loop_start = time.time()
                
                # Get new tokens from ultra-fast monitor
                new_tokens = await self.token_monitor.scan_for_new_tokens()
                
                if new_tokens:
                    self.logger.info(f"🎯 Discovered {len(new_tokens)} new tokens")
                    
                    # Process each token with priority-based queuing
                    for token_info in new_tokens:
                        if token_info.address not in self.processed_tokens:
                            self.processed_tokens.add(token_info.address)
                            await self._queue_token_for_analysis(token_info)
                
                # Dynamic scan interval based on discoveries
                if new_tokens:
                    scan_interval = max(0.2, scan_interval * 0.8)  # Speed up when finding tokens
                else:
                    scan_interval = min(2.0, scan_interval * 1.1)   # Slow down when quiet
                
                # Maintain target loop time
                loop_time = time.time() - loop_start
                sleep_time = max(0.1, scan_interval - loop_time)
                await asyncio.sleep(sleep_time)
                
            except Exception as e:
                self.logger.error(f"Token discovery loop error: {e}")
                await asyncio.sleep(1)  # Brief