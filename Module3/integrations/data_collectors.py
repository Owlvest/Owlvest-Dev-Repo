"""
Data Collectors for Community Platforms
========================================
API integrations for Zealy, Discord, and Telegram
"""

import os
import asyncio
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import requests


@dataclass
class ZealyUser:
    """User data from Zealy/Crew3"""
    user_id: str
    name: str
    xp: int
    level: int
    quests_completed: int
    referrals: int
    rank: int
    joined_at: Optional[datetime] = None


@dataclass 
class DiscordUser:
    """User data from Discord"""
    user_id: str
    username: str
    messages_count: int
    reactions_given: int
    reactions_received: int
    voice_minutes: int
    invites_count: int
    active_days: int
    roles: List[str]
    joined_at: Optional[datetime] = None


@dataclass
class TelegramUser:
    """User data from Telegram"""
    user_id: str
    username: str
    messages_count: int
    replies_count: int
    active_days: int


class ZealyCollector:
    """
    Collect data from Zealy/Crew3 API
    
    Docs: https://docs.zealy.io/api
    """
    
    def __init__(self, api_key: str, community_id: str):
        """
        Initialize Zealy collector
        
        Args:
            api_key: Zealy API key
            community_id: Your community/subdomain ID
        """
        self.api_key = api_key
        self.community_id = community_id
        self.base_url = "https://api.zealy.io/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def get_leaderboard(self, limit: int = 100) -> List[ZealyUser]:
        """
        Fetch community leaderboard
        
        Args:
            limit: Max users to fetch
            
        Returns:
            List of ZealyUser objects
        """
        try:
            url = f"{self.base_url}/communities/{self.community_id}/leaderboard"
            params = {"limit": limit}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            users = []
            
            for rank, item in enumerate(data.get('leaderboard', []), 1):
                users.append(ZealyUser(
                    user_id=item.get('userId', ''),
                    name=item.get('name', 'Unknown'),
                    xp=item.get('xp', 0),
                    level=item.get('level', 1),
                    quests_completed=item.get('questsCompleted', 0),
                    referrals=item.get('referrals', 0),
                    rank=rank
                ))
            
            return users
            
        except Exception as e:
            print(f"Error fetching Zealy leaderboard: {e}")
            return []
    
    def get_user_details(self, user_id: str) -> Optional[ZealyUser]:
        """Get detailed info for a specific user"""
        try:
            url = f"{self.base_url}/communities/{self.community_id}/users/{user_id}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            
            return ZealyUser(
                user_id=data.get('id', user_id),
                name=data.get('name', 'Unknown'),
                xp=data.get('xp', 0),
                level=data.get('level', 1),
                quests_completed=data.get('questsCompleted', 0),
                referrals=data.get('referrals', 0),
                rank=data.get('rank', 0),
                joined_at=datetime.fromisoformat(data['joinedAt']) if data.get('joinedAt') else None
            )
            
        except Exception as e:
            print(f"Error fetching Zealy user {user_id}: {e}")
            return None


class DiscordCollector:
    """
    Collect data from Discord via Bot API
    
    Note: Requires a Discord bot with proper permissions
    This is a simplified version - real implementation needs discord.py
    """
    
    def __init__(self, bot_token: str):
        """
        Initialize Discord collector
        
        Args:
            bot_token: Discord bot token
        """
        self.bot_token = bot_token
        self.base_url = "https://discord.com/api/v10"
        self.headers = {
            "Authorization": f"Bot {bot_token}",
            "Content-Type": "application/json"
        }
    
    def get_guild_members(self, guild_id: str, limit: int = 1000) -> List[Dict]:
        """Fetch guild members"""
        try:
            url = f"{self.base_url}/guilds/{guild_id}/members"
            params = {"limit": min(limit, 1000)}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching Discord members: {e}")
            return []
    
    def get_user_messages_count(self, guild_id: str, user_id: str, 
                                  days: int = 30) -> int:
        """
        Get message count for a user
        
        Note: Discord API doesn't directly support this.
        Real implementation requires:
        1. Bot listening to messages and storing in DB
        2. Or using Discord's search (rate-limited)
        """
        # Placeholder - needs bot database integration
        return 0
    
    def get_user_stats(self, guild_id: str, user_id: str) -> Optional[DiscordUser]:
        """
        Get comprehensive user stats
        
        Requires: Bot tracking activity in a database
        """
        # Placeholder - requires bot infrastructure
        return None


class TelegramCollector:
    """
    Collect data from Telegram via Bot API
    
    Note: Requires a Telegram bot added to the group as admin
    """
    
    def __init__(self, bot_token: str):
        """
        Initialize Telegram collector
        
        Args:
            bot_token: Telegram bot token from @BotFather
        """
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def get_chat_info(self, chat_id: str) -> Optional[Dict]:
        """Get chat/group information"""
        try:
            url = f"{self.base_url}/getChat"
            params = {"chat_id": chat_id}
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('ok'):
                return data['result']
            return None
            
        except Exception as e:
            print(f"Error fetching Telegram chat: {e}")
            return None
    
    def get_chat_member(self, chat_id: str, user_id: str) -> Optional[Dict]:
        """Get info about a chat member"""
        try:
            url = f"{self.base_url}/getChatMember"
            params = {"chat_id": chat_id, "user_id": user_id}
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('ok'):
                return data['result']
            return None
            
        except Exception as e:
            print(f"Error fetching Telegram user: {e}")
            return None
    
    def get_chat_member_count(self, chat_id: str) -> int:
        """Get total member count of a chat"""
        try:
            url = f"{self.base_url}/getChatMemberCount"
            params = {"chat_id": chat_id}
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('ok'):
                return data['result']
            return 0
            
        except Exception as e:
            print(f"Error fetching member count: {e}")
            return 0


class OnChainCollector:
    """
    Collect on-chain data for wallet analysis
    
    Uses public blockchain APIs
    """
    
    def __init__(self, token_contract: str, chain: str = "bsc"):
        """
        Initialize on-chain collector
        
        Args:
            token_contract: Token contract address
            chain: Blockchain (bsc, eth, polygon, etc.)
        """
        self.token_contract = token_contract
        self.chain = chain
        
        # API endpoints by chain
        self.api_urls = {
            "bsc": "https://api.bscscan.com/api",
            "eth": "https://api.etherscan.io/api",
            "polygon": "https://api.polygonscan.com/api"
        }
        self.api_key = os.getenv(f"{chain.upper()}_API_KEY", "")
    
    def get_token_balance(self, wallet_address: str) -> float:
        """Get token balance for a wallet"""
        try:
            url = self.api_urls.get(self.chain)
            if not url:
                return 0.0
            
            params = {
                "module": "account",
                "action": "tokenbalance",
                "contractaddress": self.token_contract,
                "address": wallet_address,
                "tag": "latest",
                "apikey": self.api_key
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('status') == '1':
                # Assuming 18 decimals
                balance = int(data['result']) / (10 ** 18)
                return balance
            return 0.0
            
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return 0.0
    
    def get_transaction_count(self, wallet_address: str) -> int:
        """Get transaction count for a wallet"""
        try:
            url = self.api_urls.get(self.chain)
            if not url:
                return 0
            
            params = {
                "module": "account",
                "action": "txlist",
                "address": wallet_address,
                "startblock": 0,
                "endblock": 99999999,
                "sort": "desc",
                "apikey": self.api_key
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('status') == '1':
                return len(data.get('result', []))
            return 0
            
        except Exception as e:
            print(f"Error fetching transactions: {e}")
            return 0


# Demo / Testing
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🦉 DATA COLLECTORS - TEST")
    print("="*50)
    
    # Test Zealy (with placeholder)
    print("\n📊 Zealy Collector:")
    print("  Status: Ready (requires API key)")
    print("  Methods: get_leaderboard(), get_user_details()")
    
    # Test Discord
    print("\n💬 Discord Collector:")
    print("  Status: Ready (requires bot token)")
    print("  Methods: get_guild_members(), get_user_stats()")
    
    # Test Telegram
    print("\n📱 Telegram Collector:")
    print("  Status: Ready (requires bot token)")
    print("  Methods: get_chat_info(), get_chat_member()")
    
    # Test On-chain
    print("\n⛓️ On-Chain Collector:")
    print("  Status: Ready (requires API key)")
    print("  Methods: get_token_balance(), get_transaction_count()")
    
    print("\n" + "="*50)
    print("Note: Configure API keys in environment variables")
    print("="*50)
