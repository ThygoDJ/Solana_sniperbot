"""
Solana Client - Interacts with Solana blockchain
Handles swaps, price fetching, and wallet operations
"""

import asyncio
import aiohttp
import json
import logging
import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import asdict

# Solana imports
try:
    from solana.rpc.async_api import AsyncClient
    from solana.rpc.commitment import Commitment
    from solana.keypair import Keypair
    from solana.publickey import PublicKey
    from solana.transaction import Transaction
    from solana.system_program import transfer, TransferParams
    import base58
    SOLANA_AVAILABLE = True
except ImportError:
    SOLANA_AVAILABLE = False
    AsyncClient = None
    Keypair = None
    PublicKey = None


class SolanaClient:
    """
    Solana blockchain client voor trading operaties
    
    Features:
    - Wallet management
    - Token swaps via Jupiter/Raydium
    - Price fetching
    - Balance checking
    - Transaction monitoring
    """
    
    def __init__(self, rpc_endpoint: str, private_key: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        self.rpc_endpoint = rpc_endpoint
        self.private_key = private_key
        
        # Solana client
        self.client: Optional[AsyncClient] = None
        self.keypair: Optional[Keypair] = None
        self.wallet_address: Optional[str] = None
        
        # HTTP session for API calls
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Jupiter API for swaps
        self.jupiter_api = "https://quote-api.jup.ag/v6"
        
        # Price cache
        self.price_cache = {}
        self.cache_expiry = 30  # 30 seconds
        
        # Transaction tracking
        self.pending_transactions = {}
        
        # SOL mint address
        self.SOL_MINT = "So11111111111111111111111111111111111111112"
        
    async def initialize(self):
        """Initialiseer Solana client"""
        if not SOLANA_AVAILABLE:
            self.logger.warning("⚠️ Solana libraries not available - using mock client")
            return
        
        try:
            # Initialize HTTP session
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(timeout=timeout)
            
            # Initialize Solana RPC client
            self.client = AsyncClient(self.rpc_endpoint, commitment=Commitment("confirmed"))
            
            # Initialize keypair if private key provided
            if self.private_key:
                try:
                    # Try to decode private key
                    private_key_bytes = base58.b58decode(self.private_key)
                    self.keypair = Keypair.from_secret_key(private_key_bytes)
                    self.wallet_address = str(self.keypair.public_key)
                    
                    self.logger.info(f"✅ Wallet initialized: {self.wallet_address[:8]}...{self.wallet_address[-8:]}")
                    
                    # Check wallet balance
                    balance = await self.get_sol_balance()
                    self.logger.info(f"💰 Wallet balance: {balance:.4f} SOL")
                    
                except Exception as e:
                    self.logger.error(f"Failed to initialize wallet: {e}")
                    self.keypair = None
                    self.wallet_address = None
            
            # Test connection
            health = await self.client.get_health()
            if health:
                self.logger.info("✅ Solana RPC connection established")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Solana client: {e}")
            # Continue without client for paper trading
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            if self.client:
                await self.client.close()
            if self.session:
                await self.session.close()
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    async def get_sol_balance(self) -> float:
        """Verkrijg SOL balance van wallet"""
        if not self.client or not self.keypair:
            return 0.0
        
        try:
            response = await self.client.get_balance(self.keypair.public_key)
            balance_lamports = response['result']['value']
            balance_sol = balance_lamports / 1_000_000_000  # Convert lamports to SOL
            return balance_sol
            
        except Exception as e:
            self.logger.error(f"Error fetching SOL balance: {e}")
            return 0.0
    
    async def get_token_balance(self, token_mint: str) -> float:
        """Verkrijg token balance van wallet"""
        if not self.client or not self.keypair:
            return 0.0
        
        try:
            # Get token accounts for this mint
            token_accounts = await self.client.get_token_accounts_by_owner(
                self.keypair.public_key,
                {"mint": PublicKey(token_mint)}
            )
            
            if not token_accounts['result']['value']:
                return 0.0
            
            # Get balance from first account
            account_info = token_accounts['result']['value'][0]
            account_pubkey = account_info['pubkey']
            
            balance_response = await self.client.get_token_account_balance(PublicKey(account_pubkey))
            balance_info = balance_response['result']['value']
            
            # Convert to human readable amount
            amount = float(balance_info['amount'])
            decimals = balance_info['decimals']
            balance = amount / (10 ** decimals)
            
            return balance
            
        except Exception as e:
            self.logger.debug(f"Error fetching token balance for {token_mint}: {e}")
            return 0.0
    
    async def get_token_price(self, token_mint: str) -> Optional[float]:
        """Verkrijg huidige token prijs in SOL"""
        # Check cache first
        cache_key = f"{token_mint}_{int(time.time() // self.cache_expiry)}"
        if cache_key in self.price_cache:
            return self.price_cache[cache_key]
        
        try:
            # Use Jupiter price API
            if self.session:
                url = f"{self.jupiter_api}/price"
                params = {
                    'ids': token_mint,
                    'vsToken': self.SOL_MINT
                }
                
                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        price_data = data.get('data', {}).get(token_mint)
                        
                        if price_data:
                            price = float(price_data.get('price', 0))
                            self.price_cache[cache_key] = price
                            return price
            
            # Fallback: estimate from recent trades (would need DEX integration)
            return await self._estimate_price_from_pool(token_mint)
            
        except Exception as e:
            self.logger.debug(f"Error fetching price for {token_mint}: {e}")
            return None
    
    async def _estimate_price_from_pool(self, token_mint: str) -> Optional[float]:
        """Estimate price from liquidity pool data"""
        # This would require integration with Raydium/Orca APIs
        # For now, return a mock price for testing
        return 0.000001  # 1 token = 0.000001 SOL
    
    async def swap_sol_to_token(self, token_mint: str, sol_amount: float, slippage: float = 5.0) -> Optional[Dict]:
        """Swap SOL naar token"""
        if not self.client or not self.keypair:
            self.logger.error("❌ No wallet available for swapping")
            return None
        
        try:
            self.logger.info(f"🔄 Swapping {sol_amount} SOL → {token_mint[:8]}...")
            
            # Get quote from Jupiter
            quote = await self._get_jupiter_quote(
                input_mint=self.SOL_MINT,
                output_mint=token_mint,
                amount=int(sol_amount * 1_000_000_000),  # Convert to lamports
                slippage=slippage
            )
            
            if not quote:
                self.logger.error("❌ Failed to get swap quote")
                return None
            
            # Execute swap
            swap_result = await self._execute_jupiter_swap(quote)
            
            if swap_result and swap_result.get('success'):
                self.logger.info(f"✅ Swap successful: {swap_result.get('signature', 'N/A')[:8]}...")
                
                return {
                    'success': True,
                    'signature': swap_result.get('signature'),
                    'input_amount': sol_amount,
                    'output_amount': quote.get('outAmount', 0),
                    'price': float(quote.get('outAmount', 0)) / (sol_amount * 1_000_000_000),
                    'slippage_used': slippage,
                }
            else:
                self.logger.error("❌ Swap execution failed")
                return None
                
        except Exception as e:
            self.logger.error(f"Error in SOL to token swap: {e}")
            return None
    
    async def swap_token_to_sol(self, token_mint: str, slippage: float = 5.0) -> Optional[Dict]:
        """Swap alle tokens naar SOL"""
        if not self.client or not self.keypair:
            self.logger.error("❌ No wallet available for swapping")
            return None
        
        try:
            # Get token balance
            token_balance = await self.get_token_balance(token_mint)
            if token_balance <= 0:
                self.logger.warning(f"⚠️ No tokens to sell for {token_mint}")
                return None
            
            self.logger.info(f"🔄 Swapping {token_balance} tokens → SOL...")
            
            # Get token info for amount calculation
            token_info = await self._get_token_info(token_mint)
            decimals = token_info.get('decimals', 9) if token_info else 9
            amount_raw = int(token_balance * (10 ** decimals))
            
            # Get quote from Jupiter
            quote = await self._get_jupiter_quote(
                input_mint=token_mint,
                output_mint=self.SOL_MINT,
                amount=amount_raw,
                slippage=slippage
            )
            
            if not quote:
                self.logger.error("❌ Failed to get sell quote")
                return None
            
            # Execute swap
            swap_result = await self._execute_jupiter_swap(quote)
            
            if swap_result and swap_result.get('success'):
                sol_received = float(quote.get('outAmount', 0)) / 1_000_000_000
                
                self.logger.info(f"✅ Sell successful: {sol_received:.4f} SOL received")
                
                return {
                    'success': True,
                    'signature': swap_result.get('signature'),
                    'input_amount': token_balance,
                    'sol_received': sol_received,
                    'price': sol_received / token_balance if token_balance > 0 else 0,
                    'slippage_used': slippage,
                }
            else:
                self.logger.error("❌ Sell execution failed")
                return None
                
        except Exception as e:
            self.logger.error(f"Error in token to SOL swap: {e}")
            return None
    
    async def _get_jupiter_quote(self, input_mint: str, output_mint: str, amount: int, slippage: float) -> Optional[Dict]:
        """Verkrijg Jupiter swap quote"""
        try:
            if not self.session:
                return None
            
            url = f"{self.jupiter_api}/quote"
            params = {
                'inputMint': input_mint,
                'outputMint': output_mint,
                'amount': str(amount),
                'slippageBps': int(slippage * 100),  # Convert to basis points
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    quote = await response.json()
                    return quote
                else:
                    self.logger.warning(f"Jupiter quote failed: {response.status}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Error getting Jupiter quote: {e}")
            return None
    
    async def _execute_jupiter_swap(self, quote: Dict) -> Optional[Dict]:
        """Execute Jupiter swap transaction"""
        try:
            if not self.session or not self.keypair:
                return None
            
            # Get swap transaction from Jupiter
            url = f"{self.jupiter_api}/swap"
            payload = {
                'quoteResponse': quote,
                'userPublicKey': str(self.keypair.public_key),
                'wrapAndUnwrapSol': True,
            }
            
            async with self.session.post(url, json=payload) as response:
                if response.status != 200:
                    self.logger.error(f"Jupiter swap transaction failed: {response.status}")
                    return None
                
                swap_data = await response.json()
                swap_transaction = swap_data.get('swapTransaction')
                
                if not swap_transaction:
                    self.logger.error("No swap transaction received")
                    return None
            
            # Decode and sign transaction
            transaction_bytes = base58.b58decode(swap_transaction)
            transaction = Transaction.deserialize(transaction_bytes)
            
            # Sign transaction
            transaction.sign(self.keypair)
            
            # Send transaction
            result = await self.client.send_transaction(transaction)
            signature = result['result']
            
            # Wait for confirmation
            await self._wait_for_confirmation(signature)
            
            return {
                'success': True,
                'signature': signature,
            }
            
        except Exception as e:
            self.logger.error(f"Error executing Jupiter swap: {e}")
            return None
    
    async def _wait_for_confirmation(self, signature: str, timeout: int = 30):
        """Wacht op transaction confirmatie"""
        try:
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                status = await self.client.get_signature_status(signature)
                
                if status and status['result'] and status['result']['value']:
                    confirmation_status = status['result']['value']['confirmationStatus']
                    if confirmation_status in ['confirmed', 'finalized']:
                        self.logger.debug(f"✅ Transaction confirmed: {signature[:8]}...")
                        return True
                
                await asyncio.sleep(2)
            
            self.logger.warning(f"⏰ Transaction confirmation timeout: {signature[:8]}...")
            return False
            
        except Exception as e:
            self.logger.error(f"Error waiting for confirmation: {e}")
            return False
    
    async def _get_token_info(self, token_mint: str) -> Optional[Dict]:
        """Verkrijg token informatie van Solana"""
        try:
            if not self.client:
                return None
            
            account_info = await self.client.get_account_info(PublicKey(token_mint))
            
            if# Leeg voorbeeldbestand
