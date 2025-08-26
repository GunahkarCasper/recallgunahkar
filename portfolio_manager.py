import os
import json
import time
import math
import logging
import schedule
from typing import Dict, List, Optional, Tuple
from decimal import Decimal, ROUND_DOWN
import requests
import openai
from dotenv import load_dotenv

from recall_client import RecallClient

# Load environment variables
load_dotenv()

class PortfolioManager:
    """Recall Network Portfolio Manager with AI-powered trading"""
    
    def __init__(self):
        # Configuration
        from env_config import RECALL_API_KEY, RECALL_API_URL, OPENAI_API_KEY
        self.api_key = RECALL_API_KEY
        self.api_url = RECALL_API_URL
        self.openai_key = OPENAI_API_KEY
        
        # Trading parameters
        self.drift_threshold = float(os.getenv("DRIFT_THRESHOLD", "0.02"))
        self.max_trade_size = float(os.getenv("MAX_TRADE_SIZE", "1000"))
        self.min_trade_size = float(os.getenv("MIN_TRADE_SIZE", "10"))
        
        # Initialize clients
        self.recall_client = RecallClient(self.api_key, self.api_url)
        
        if self.openai_key:
            openai.api_key = self.openai_key
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Load target allocations
        self.target_allocations = self.load_target_allocations()
        
        # CoinGecko token IDs for price fetching
        self.COINGECKO_IDS = {
            "USDC": "usd-coin",
            "WETH": "weth",
            "WBTC": "wrapped-bitcoin",
            "SOL": "solana",
        }
    
    def load_target_allocations(self) -> Dict[str, float]:
        """Load target portfolio allocations from config file"""
        try:
            with open("portfolio_config.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning("portfolio_config.json not found, using default allocations")
            return {
                "USDC": 0.25,
                "WETH": 0.4,
                "WBTC": 0.2,
                "SOL": 0.15
            }
    
    def fetch_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Fetch current token prices from CoinGecko"""
        try:
            ids = ",".join(self.COINGECKO_IDS[sym] for sym in symbols)
            response = requests.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": ids, "vs_currencies": "usd"},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            prices = {}
            for sym in symbols:
                if sym in self.COINGECKO_IDS:
                    cg_id = self.COINGECKO_IDS[sym]
                    if cg_id in data and "usd" in data[cg_id]:
                        prices[sym] = data[cg_id]["usd"]
                    else:
                        self.logger.warning(f"Price not found for {sym}")
                        prices[sym] = 0.0
                else:
                    self.logger.warning(f"No CoinGecko ID for {sym}")
                    prices[sym] = 0.0
            
            return prices
            
        except Exception as e:
            self.logger.error(f"Failed to fetch prices: {e}")
            return {sym: 0.0 for sym in symbols}
    
    def get_current_holdings(self) -> Dict[str, float]:
        """Get current portfolio holdings from Recall API"""
        try:
            portfolio = self.recall_client.get_portfolio()
            
            if not portfolio.get("success"):
                self.logger.error(f"Failed to get portfolio: {portfolio}")
                return {}
            
            holdings = {}
            for balance in portfolio.get("balances", []):
                symbol = balance.get("symbol", "")
                amount = float(balance.get("amount", 0))
                if symbol and amount > 0:
                    holdings[symbol] = amount
            
            return holdings
            
        except Exception as e:
            self.logger.error(f"Failed to get holdings: {e}")
            return {}
    
    def calculate_portfolio_value(self, holdings: Dict[str, float], prices: Dict[str, float]) -> float:
        """Calculate total portfolio value in USD"""
        total_value = 0.0
        for symbol, amount in holdings.items():
            if symbol in prices and prices[symbol] > 0:
                total_value += amount * prices[symbol]
        return total_value
    
    def calculate_current_allocations(self, holdings: Dict[str, float], prices: Dict[str, float]) -> Dict[str, float]:
        """Calculate current portfolio allocations"""
        total_value = self.calculate_portfolio_value(holdings, prices)
        if total_value == 0:
            return {}
        
        allocations = {}
        for symbol, amount in holdings.items():
            if symbol in prices and prices[symbol] > 0:
                value = amount * prices[symbol]
                allocations[symbol] = value / total_value
        
        return allocations
    
    def compute_rebalancing_orders(self, target_allocations: Dict[str, float], 
                                 current_holdings: Dict[str, float], 
                                 prices: Dict[str, float]) -> List[Dict]:
        """Compute rebalancing orders needed"""
        total_value = self.calculate_portfolio_value(current_holdings, prices)
        if total_value == 0:
            self.logger.warning("No portfolio value found")
            return []
        
        orders = []
        
        for symbol, target_weight in target_allocations.items():
            current_amount = current_holdings.get(symbol, 0)
            current_value = current_amount * prices.get(symbol, 0)
            target_value = total_value * target_weight
            
            current_weight = current_value / total_value if total_value > 0 else 0
            drift = abs(current_weight - target_weight)
            
            if drift >= self.drift_threshold:
                # Calculate trade amount
                if current_weight > target_weight:
                    # Need to sell
                    excess_value = current_value - target_value
                    trade_amount = excess_value / prices.get(symbol, 1)
                    if trade_amount >= self.min_trade_size:
                        orders.append({
                            "symbol": symbol,
                            "side": "sell",
                            "amount": trade_amount,
                            "reason": f"Rebalancing: {symbol} overweight by {drift:.2%}"
                        })
                else:
                    # Need to buy
                    deficit_value = target_value - current_value
                    trade_amount = deficit_value / prices.get(symbol, 1)
                    if trade_amount >= self.min_trade_size:
                        orders.append({
                            "symbol": symbol,
                            "side": "buy",
                            "amount": trade_amount,
                            "reason": f"Rebalancing: {symbol} underweight by {drift:.2%}"
                        })
        
        # Execute sells first to have USDC for buys
        sells = [order for order in orders if order["side"] == "sell"]
        buys = [order for order in orders if order["side"] == "buy"]
        
        return sells + buys
    
    def execute_trade(self, order: Dict) -> bool:
        """Execute a single trade order"""
        try:
            symbol = order["symbol"]
            side = order["side"]
            amount = order["amount"]
            reason = order["reason"]
            
            if symbol not in self.recall_client.TOKEN_MAP:
                self.logger.error(f"Unknown token symbol: {symbol}")
                return False
            
            token_address = self.recall_client.TOKEN_MAP[symbol]
            usdc_address = self.recall_client.TOKEN_MAP["USDC"]
            
            if side == "sell":
                from_token = token_address
                to_token = usdc_address
            else:  # buy
                from_token = usdc_address
                to_token = token_address
            
            # Convert amount to base units
            decimals = self.recall_client.DECIMALS[symbol]
            amount_str = self.recall_client.to_base_units(amount, decimals)
            
            # Execute trade
            result = self.recall_client.execute_trade(
                from_token=from_token,
                to_token=to_token,
                amount=amount_str,
                reason=reason
            )
            
            if result.get("success"):
                self.logger.info(f"Trade executed: {side} {amount} {symbol}")
                return True
            else:
                self.logger.error(f"Trade failed: {result}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error executing trade: {e}")
            return False
    
    def ai_adjust_targets(self, current_targets: Dict[str, float]) -> Dict[str, float]:
        """Use AI to adjust target allocations based on market conditions"""
        if not self.openai_key:
            return current_targets
        
        try:
            # Get current market data
            prices = self.fetch_prices(list(current_targets.keys()))
            
            # Create prompt for AI
            prompt = f"""
            Current target allocation (weights sum to 1):
            {json.dumps(current_targets, indent=2)}
            
            Current market prices (USD):
            {json.dumps(prices, indent=2)}
            
            Based on current crypto market conditions, propose new target weights as JSON.
            Consider:
            1. Market volatility and trends
            2. Risk management
            3. Diversification
            4. Current price levels
            
            Return only valid JSON with the same symbols and weights that sum to 1.0.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Parse AI response
            try:
                # Remove markdown formatting if present
                if ai_response.startswith("```json"):
                    ai_response = ai_response[7:]
                if ai_response.endswith("```"):
                    ai_response = ai_response[:-3]
                
                new_targets = json.loads(ai_response.strip())
                
                # Validate weights sum to 1
                total_weight = sum(new_targets.values())
                if abs(total_weight - 1.0) < 0.01:
                    self.logger.info("AI adjusted targets successfully")
                    return new_targets
                else:
                    self.logger.warning(f"AI weights don't sum to 1: {total_weight}")
                    return current_targets
                    
            except json.JSONDecodeError:
                self.logger.warning("AI response was not valid JSON")
                return current_targets
                
        except Exception as e:
            self.logger.error(f"AI adjustment failed: {e}")
            return current_targets
    
    def rebalance_portfolio(self) -> bool:
        """Main rebalancing function"""
        try:
            self.logger.info("Starting portfolio rebalancing...")
            
            # Get current holdings and prices
            holdings = self.get_current_holdings()
            if not holdings:
                self.logger.warning("No holdings found")
                return False
            
            prices = self.fetch_prices(list(holdings.keys()))
            if not any(prices.values()):
                self.logger.error("Failed to fetch prices")
                return False
            
            # Calculate current allocations
            current_allocations = self.calculate_current_allocations(holdings, prices)
            total_value = self.calculate_portfolio_value(holdings, prices)
            
            self.logger.info(f"Portfolio value: ${total_value:,.2f}")
            self.logger.info(f"Current allocations: {current_allocations}")
            
            # Optionally adjust targets with AI
            adjusted_targets = self.ai_adjust_targets(self.target_allocations)
            if adjusted_targets != self.target_allocations:
                self.logger.info(f"AI adjusted targets: {adjusted_targets}")
                self.target_allocations = adjusted_targets
            
            # Compute rebalancing orders
            orders = self.compute_rebalancing_orders(
                self.target_allocations, holdings, prices
            )
            
            if not orders:
                self.logger.info("Portfolio already balanced within threshold")
                return True
            
            self.logger.info(f"Executing {len(orders)} rebalancing orders...")
            
            # Execute trades
            successful_trades = 0
            for order in orders:
                if self.execute_trade(order):
                    successful_trades += 1
                    time.sleep(1)  # Rate limiting
            
            self.logger.info(f"Rebalancing complete: {successful_trades}/{len(orders)} trades successful")
            return successful_trades > 0
            
        except Exception as e:
            self.logger.error(f"Rebalancing failed: {e}")
            return False
    
    def run_scheduled_rebalancing(self):
        """Run rebalancing on schedule"""
        rebalance_time = os.getenv("REBALANCE_TIME", "09:00")
        schedule.every().day.at(rebalance_time).do(self.rebalance_portfolio)
        
        self.logger.info(f"Scheduled rebalancing at {rebalance_time} daily")
        
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def get_portfolio_status(self) -> Dict:
        """Get current portfolio status for monitoring"""
        try:
            holdings = self.get_current_holdings()
            prices = self.fetch_prices(list(holdings.keys()))
            current_allocations = self.calculate_current_allocations(holdings, prices)
            total_value = self.calculate_portfolio_value(holdings, prices)
            
            return {
                "total_value": total_value,
                "holdings": holdings,
                "prices": prices,
                "current_allocations": current_allocations,
                "target_allocations": self.target_allocations,
                "timestamp": time.time()
            }
        except Exception as e:
            self.logger.error(f"Failed to get portfolio status: {e}")
            return {}

if __name__ == "__main__":
    manager = PortfolioManager()
    
    # Test connection
    if manager.recall_client.health_check():
        print("✅ Connected to Recall API")
        
        # Run initial rebalancing
        manager.rebalance_portfolio()
        
        # Start scheduled rebalancing
        # manager.run_scheduled_rebalancing()
    else:
        print("❌ Failed to connect to Recall API")
        print("Please check your API key and network connection")
