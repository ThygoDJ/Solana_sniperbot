"""
Ultra-Fast Token Monitor - Scant voor BRAND NEW tokens op Solana
Optimized for detecting tokens binnen de eerste 4 seconden
"""

import asyncio
import aiohttp
import json
import logging
import time
import websockets
from datetime import datetime, timedelta
from typing import List, Dict, Set, Optional
from dataclasses import asdict
import os

from ..models.token import TokenInfo
from ..models.config import BotConfig
from ..utils.constants import (
    RAYDIUM_API,
    PUMPFUN_API,
    TOKEN_SCAN_INTERVAL,
    DEFAULT_RPC
)


class UltraFastTokenMonitor:
    """
    ULTRA-SNELLE token monitor voor eerste-seconde detectie
    
    Features:
    - WebSocket streams voor real-time data
    - Multi-threaded scanning
    - Priority queue voor newest tokens
    - Sub-second detection capabilities
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.session: Optional[aiohttp.ClientSession] = None
        self.config: Optional[BotConfig] = None
        
        # Ultra-fast tracking
        self.seen_tokens: Set[str] = set()
        self.priority_tokens: List[TokenInfo] = []  # Tokens found in first 10 seconds
        self.last_scan_time = {}
        
        # Performance tracking
        self.scan_stats = {
            'total_scans': 0,
            'ultra_fast_detections': 0,  # < 4 seconds
            'fast_detections': 0,        # < 10 seconds
            'regular_detections': 0,     # > 10 seconds
            'api_errors': 0,
            'last_successful_scan': None,
            'fastest_detection_time': float('inf'),
        }
        
        # Aggressive rate limiting for maximum speed
        self.rate_limits = {
            'raydium': {'last_call': 0, 'min_interval': 1},    # Every 1 second
            'pumpfun': {'last_call': 0, 'min_interval': 0.5},  # Every 0.5 seconds
            'jupiter': {'last_call': 0, 'min_interval': 2},    # Every 2 seconds
            'solscan': {'last_call': 0, 'min_interval': 1},    # Every 1 second
        }
        
        # WebSocket connections for real-time data
        self.websockets = {}
        self.websocket_tasks = []
        
    async def initialize(self, config: BotConfig):
        """Initialiseer ultra-fast token monitor"""
        self.config = config
        
        # Create aggressive HTTP session
        timeout = aiohttp.ClientTimeout(total=5, connect=2)  # Very fast timeouts
        connector = aiohttp.TCPConnector(
            limit=200,           # High connection limit
            limit_per_host=50,   # Many connections per host
            keepalive_timeout=30,
            enable_cleanup_closed=True
        )
        
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers={
                'User-Agent': 'UltraFastSniper/1.0',
                'Accept': 'application/json',
                'Connection': 'keep-alive',
            }
        )
        
        # Start real-time WebSocket connections
        await self._initialize_websockets()
        
        self.logger.info("🚀 UltraFastTokenMonitor initialized - ULTRA-FAST MODE ENABLED")
        
    async def _initialize_websockets(self):
        """Initialize WebSocket connections voor real-time data"""
        try:
            # Raydium WebSocket voor nieuwe pools
            # Note: Deze URLs zijn voorbeelden - je moet de echte WebSocket endpoints vinden
            websocket_urls = {
                'raydium_new_pools': 'wss://api.raydium.io/v2/ws/pools',
                'pumpfun_new_tokens': 'wss://frontend-api.pump.fun/ws',
                'solana_program_logs': f'wss://api.mainnet-beta.solana.com/',
            }
            
            # Start WebSocket tasks
            for name, url in websocket_urls.items():
                task = asyncio.create_task(self._websocket_listener(name, url))
                self.websocket_tasks.append(task)
                
        except Exception as e:
            self.logger.warning(f"WebSocket initialization failed: {e} - Falling back to polling")
    
    async def _websocket_listener(self, name: str, url: str):
        """Listen voor real-time updates via WebSocket"""
        while True:
            try:
                async with websockets.connect(url) as websocket:
                    self.logger.info(f"🔗 Connected to {name} WebSocket")
                    
                    async for message in websocket:
                        try:
                            data = json.loads(message)
                            await self._process_websocket_data(name, data)
                        except json.JSONDecodeError:
                            continue
                            
            except Exception as e:
                self.logger.warning(f"WebSocket {name} error: {e} - Reconnecting in 5s")
                await asyncio.sleep(5)
    
    async def _process_websocket_data(self, source: str, data: Dict):
        """Process real-time data from WebSocket"""
        try:
            if source == 'raydium_new_pools' and 'pool' in data:
                token_info = self._parse_raydium_pool_realtime(data['pool'])
                if token_info:
                    await self._handle_ultra_fast_detection(token_info, source)
                    
            elif source == 'pumpfun_new_tokens' and 'token' in data:
                token_info = self._parse_pumpfun_token_realtime(data['token'])
                if token_info:
                    await self._handle_ultra_fast_detection(token_info, source)
                    
        except Exception as e:
            self.logger.debug(f"Error processing WebSocket data from {source}: {e}")
    
    async def _handle_ultra_fast_detection(self, token_info: TokenInfo, source: str):
        """Handle ultra-fast token detection"""
        detection_time = time.time() - token_info.created_at
        
        if token_info.address not in self.seen_tokens:
            self.seen_tokens.add(token_info.address)
            
            # Categorize detection speed
            if detection_time <= 4:
                self.scan_stats['ultra_fast_detections'] += 1
                self.priority_tokens.insert(0, token_info)  # Highest priority
                self.logger.info(f"⚡ ULTRA-FAST DETECTION: {token_info.symbol} in {detection_time:.2f}s via {source}")
            elif detection_time <= 10:
                self.scan_stats['fast_detections'] += 1
                self.priority_tokens.append(token_info)
                self.logger.info(f"🚀 FAST DETECTION: {token_info.symbol} in {detection_time:.2f}s via {source}")
            else:
                self.scan_stats['regular_detections'] += 1
                
            # Update fastest detection time
            if detection_time < self.scan_stats['fastest_detection_time']:
                self.scan_stats['fastest_detection_time'] = detection_time
    
    async def scan_for_new_tokens(self) -> List[TokenInfo]:
        """ULTRA-AGGRESSIVE scanning voor nieuwe tokens"""
        new_tokens = []
        
        try:
            self.scan_stats['total_scans'] += 1
            
            # Priority: Return ultra-fast detected tokens first
            if self.priority_tokens:
                priority_batch = self.priority_tokens[:3]  # Max 3 at a time
                self.priority