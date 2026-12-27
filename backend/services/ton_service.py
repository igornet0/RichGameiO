"""
TON Blockchain Service for RichGameiO
Handles TON Connect integration and blockchain operations
"""
import asyncio
import json
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import logging

from pytoniq_core import Address, Cell, begin_cell
from pytonconnect import TonConnect
import aiohttp

logger = logging.getLogger(__name__)

class TONService:
    """Service for TON blockchain operations"""
    
    def __init__(self, network: str = "testnet"):
        self.network = network
        self.ton_connect = None
        self.wallet_connections: Dict[int, Dict[str, Any]] = {}
        
    async def initialize(self):
        """Initialize TON Connect"""
        try:
            # Initialize TON Connect
            self.ton_connect = TonConnect(
                manifest_url="http://localhost:8000/api/wallet/manifest"
            )
            logger.info("TON Service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize TON Service: {e}")
            raise
    
    async def get_supported_wallets(self) -> List[Dict[str, Any]]:
        """Get list of supported TON wallets"""
        try:
            wallets = [
                {
                    "name": "Tonkeeper",
                    "image": "https://tonkeeper.com/assets/tonconnect-icon.png",
                    "about_url": "https://tonkeeper.com",
                    "universal_url": "https://app.tonkeeper.com/ton-connect",
                    "bridge": [{"type": "sse", "url": "https://bridge.tonapi.io/bridge"}],
                    "platforms": ["chrome", "android", "ios"]
                },
                {
                    "name": "TON Wallet",
                    "image": "https://wallet.ton.org/assets/ui/qr-logo.png",
                    "about_url": "https://wallet.ton.org",
                    "universal_url": "https://wallet.ton.org/ton-connect",
                    "bridge": [{"type": "sse", "url": "https://bridge.tonapi.io/bridge"}],
                    "platforms": ["chrome", "android", "ios"]
                },
                {
                    "name": "OpenMask",
                    "image": "https://raw.githubusercontent.com/OpenProduct/openmask-extension/main/public/openmask-logo-288.png",
                    "about_url": "https://www.openmask.app/",
                    "bridge": [{"type": "js", "key": "openmask"}],
                    "platforms": ["chrome"]
                },
                {
                    "name": "MyTonWallet",
                    "image": "https://static.mytonwallet.io/icon-256.png",
                    "about_url": "https://mytonwallet.io",
                    "universal_url": "https://connect.mytonwallet.org",
                    "bridge": [{"type": "sse", "url": "https://bridge.mytonwallet.org/bridge"}],
                    "platforms": ["chrome", "windows", "macos", "linux"]
                }
            ]
            return wallets
        except Exception as e:
            logger.error(f"Error getting supported wallets: {e}")
            return []
    
    async def connect_wallet(self, user_id: int, wallet_address: str) -> Dict[str, Any]:
        """Connect user wallet"""
        try:
            # Validate TON address
            if not self.is_valid_ton_address(wallet_address):
                raise ValueError("Invalid TON address format")
            
            # Store wallet connection
            self.wallet_connections[user_id] = {
                "address": wallet_address,
                "connected_at": datetime.utcnow(),
                "is_connected": True,
                "network": self.network
            }
            
            # Get wallet balance
            balance = await self.get_wallet_balance(wallet_address)
            
            return {
                "success": True,
                "wallet_address": wallet_address,
                "balance": balance,
                "network": self.network,
                "connected_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error connecting wallet for user {user_id}: {e}")
            raise
    
    async def disconnect_wallet(self, user_id: int) -> bool:
        """Disconnect user wallet"""
        try:
            if user_id in self.wallet_connections:
                del self.wallet_connections[user_id]
                logger.info(f"Wallet disconnected for user {user_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error disconnecting wallet for user {user_id}: {e}")
            return False
    
    async def get_wallet_balance(self, wallet_address: str) -> Dict[str, Any]:
        """Get wallet balance from TON blockchain"""
        try:
            # For testnet/development, return mock data
            if self.network == "testnet":
                return {
                    "ton": "1.5",
                    "jettons": {},
                    "nft_count": 0,
                    "last_updated": datetime.utcnow().isoformat()
                }
            
            # For mainnet, use actual API
            async with aiohttp.ClientSession() as session:
                url = f"https://tonapi.io/v2/accounts/{wallet_address}"
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "ton": str(data.get("balance", 0) / 1e9),  # Convert from nanotons
                            "jettons": data.get("jettons", {}),
                            "nft_count": len(data.get("nft", [])),
                            "last_updated": datetime.utcnow().isoformat()
                        }
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"Error getting wallet balance: {e}")
            return {
                "ton": "0",
                "jettons": {},
                "nft_count": 0,
                "last_updated": datetime.utcnow().isoformat(),
                "error": str(e)
            }
    
    async def send_transaction(self, user_id: int, to_address: str, amount: float, memo: Optional[str] = None) -> Dict[str, Any]:
        """Send TON transaction"""
        try:
            if user_id not in self.wallet_connections:
                raise Exception("Wallet not connected")
            
            wallet_info = self.wallet_connections[user_id]
            from_address = wallet_info["address"]
            
            # Validate addresses
            if not self.is_valid_ton_address(from_address) or not self.is_valid_ton_address(to_address):
                raise ValueError("Invalid TON address")
            
            # For development/testnet, return mock transaction
            if self.network == "testnet":
                transaction_hash = f"mock_tx_{datetime.utcnow().timestamp()}"
                return {
                    "success": True,
                    "transaction_hash": transaction_hash,
                    "from": from_address,
                    "to": to_address,
                    "amount": amount,
                    "memo": memo,
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "pending"
                }
            
            # For mainnet, implement actual transaction logic
            # This would require proper transaction signing and broadcasting
            raise NotImplementedError("Mainnet transactions not implemented yet")
            
        except Exception as e:
            logger.error(f"Error sending transaction: {e}")
            raise
    
    async def get_transaction_history(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get user's transaction history"""
        try:
            if user_id not in self.wallet_connections:
                return []
            
            wallet_address = self.wallet_connections[user_id]["address"]
            
            # For development, return mock data
            if self.network == "testnet":
                mock_transactions = [
                    {
                        "hash": f"mock_tx_1_{user_id}",
                        "type": "receive",
                        "amount": "0.5",
                        "from": "EQD...",
                        "to": wallet_address,
                        "timestamp": datetime.utcnow().isoformat(),
                        "status": "confirmed",
                        "memo": "Test transaction"
                    },
                    {
                        "hash": f"mock_tx_2_{user_id}",
                        "type": "send", 
                        "amount": "0.1",
                        "from": wallet_address,
                        "to": "EQA...",
                        "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                        "status": "confirmed",
                        "memo": "Game purchase"
                    }
                ]
                return mock_transactions[:limit]
            
            # For mainnet, use actual API
            async with aiohttp.ClientSession() as session:
                url = f"https://tonapi.io/v2/accounts/{wallet_address}/transactions?limit={limit}"
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        transactions = []
                        
                        for tx in data.get("transactions", []):
                            transactions.append({
                                "hash": tx.get("hash"),
                                "type": "receive" if tx.get("in_msg") else "send",
                                "amount": str(tx.get("total_fees", 0) / 1e9),
                                "timestamp": datetime.fromtimestamp(tx.get("utime", 0)).isoformat(),
                                "status": "confirmed",
                                "memo": tx.get("in_msg", {}).get("message", "")
                            })
                        
                        return transactions
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"Error getting transaction history: {e}")
            return []
    
    def is_valid_ton_address(self, address: str) -> bool:
        """Validate TON address format"""
        try:
            # Basic validation for TON address format
            if not address or len(address) < 48:
                return False
            
            # Check if it's a valid base64url format (simplified)
            if not address.startswith(('EQ', 'UQ', '0:')):
                return False
                
            # For more thorough validation, you could use pytoniq_core
            # Address.from_str(address)
            return True
            
        except Exception:
            return False
    
    def get_wallet_connection_status(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get wallet connection status for user"""
        return self.wallet_connections.get(user_id)
    
    def get_connected_users_count(self) -> int:
        """Get number of users with connected wallets"""
        return len(self.wallet_connections)
    
    async def create_payment_link(self, amount: float, memo: str, recipient: Optional[str] = None) -> str:
        """Create TON payment link"""
        try:
            base_url = "ton://transfer"
            params = {
                "amount": int(amount * 1e9),  # Convert to nanotons
                "text": memo
            }
            
            if recipient:
                params["to"] = recipient
            
            # Build URL
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            payment_url = f"{base_url}?{query_string}"
            
            return payment_url
            
        except Exception as e:
            logger.error(f"Error creating payment link: {e}")
            raise
    
    async def get_manifest(self) -> Dict[str, Any]:
        """Get TON Connect manifest"""
        return {
            "url": "https://richgameio.com",
            "name": "RichGameiO",
            "iconUrl": "https://richgameio.com/icon-192.png",
            "termsOfUseUrl": "https://richgameio.com/terms",
            "privacyPolicyUrl": "https://richgameio.com/privacy"
        }

# Global TON service instance
ton_service = TONService()

