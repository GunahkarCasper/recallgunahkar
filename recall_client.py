import os
import requests
import json
import time
from typing import Dict, List, Optional, Any
from decimal import Decimal, ROUND_DOWN
import logging

class RecallClient:
    """Recall Network Trading API Client"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        # Use config if no parameters provided
        if api_key is None or base_url is None:
            from env_config import RECALL_API_KEY, RECALL_API_URL
            self.api_key = api_key or RECALL_API_KEY
            self.base_url = base_url or RECALL_API_URL
        else:
            self.api_key = api_key
            self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        
        # Token mappings
        self.TOKEN_MAP = {
            "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # Ethereum USDC
            "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # Wrapped ETH
            "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",  # Wrapped BTC
            "SOL": "So11111111111111111111111111111111111111112",   # Solana SOL
        }
        
        self.DECIMALS = {
            "USDC": 6,
            "WETH": 18,
            "WBTC": 8,
            "SOL": 9,
        }
        
        self.logger = logging.getLogger(__name__)
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make HTTP request to Recall API"""
        url = f"{self.base_url}/api{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            raise
    
    def get_agent_profile(self) -> Dict:
        """Get authenticated agent profile"""
        return self._make_request("GET", "/agent/profile")
    
    def get_portfolio(self) -> Dict:
        """Get agent portfolio balances"""
        return self._make_request("GET", "/agent/balances")
    
    def get_trade_history(self) -> Dict:
        """Get agent trade history"""
        return self._make_request("GET", "/agent/trades")
    
    def get_token_price(self, token_address: str, chain: str = "evm", specific_chain: str = "eth") -> Dict:
        """Get current token price"""
        params = {
            "token": token_address,
            "chain": chain,
            "specificChain": specific_chain
        }
        url = f"{self.base_url}/api/price"
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def get_trade_quote(self, from_token: str, to_token: str, amount: str, 
                       from_chain: str = "evm", to_chain: str = "evm",
                       from_specific_chain: str = "eth", to_specific_chain: str = "eth") -> Dict:
        """Get trade quote"""
        params = {
            "fromToken": from_token,
            "toToken": to_token,
            "amount": amount,
            "fromChain": from_chain,
            "toChain": to_chain,
            "fromSpecificChain": from_specific_chain,
            "toSpecificChain": to_specific_chain
        }
        url = f"{self.base_url}/api/trade/quote"
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def execute_trade(self, from_token: str, to_token: str, amount: str, 
                     reason: str = "Portfolio rebalancing",
                     slippage_tolerance: str = "0.5",
                     from_chain: str = "evm", to_chain: str = "evm",
                     from_specific_chain: str = "eth", to_specific_chain: str = "eth") -> Dict:
        """Execute a trade"""
        trade_data = {
            "fromToken": from_token,
            "toToken": to_token,
            "amount": amount,
            "reason": reason,
            "slippageTolerance": slippage_tolerance,
            "fromChain": from_chain,
            "toChain": to_chain,
            "fromSpecificChain": from_specific_chain,
            "toSpecificChain": to_specific_chain
        }
        
        return self._make_request("POST", "/trade/execute", trade_data)
    
    def get_competition_status(self) -> Dict:
        """Get current competition status"""
        return self._make_request("GET", "/competitions/status")
    
    def get_leaderboard(self, competition_id: Optional[str] = None) -> Dict:
        """Get competition leaderboard"""
        params = {}
        if competition_id:
            params["competitionId"] = competition_id
        
        url = f"{self.base_url}/api/competitions/leaderboard"
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def get_competition_rules(self) -> Dict:
        """Get competition rules"""
        return self._make_request("GET", "/competitions/rules")
    
    def to_base_units(self, amount_float: float, decimals: int) -> str:
        """Convert human units to integer string that Recall expects"""
        scaled = Decimal(str(amount_float)) * (10 ** decimals)
        return str(int(scaled.quantize(Decimal("1"), rounding=ROUND_DOWN)))
    
    def health_check(self) -> bool:
        """Check if API is accessible"""
        try:
            self.get_agent_profile()
            return True
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
