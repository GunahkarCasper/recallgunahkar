# Example environment configuration
# Copy this file to env_config.py and fill in your actual API keys

# Recall Network API Configuration
RECALL_API_KEY = "your_recall_api_key_here"
RECALL_API_URL = "https://api.recall.network"

# OpenAI API Configuration (for AI-powered trading)
OPENAI_API_KEY = "your_openai_api_key_here"

# Trading Parameters
DRIFT_THRESHOLD = 0.02  # 2% drift threshold for rebalancing
MAX_TRADE_SIZE = 1000   # Maximum trade size in USD
MIN_TRADE_SIZE = 10     # Minimum trade size in USD
REBALANCE_TIME = "09:00"  # Daily rebalancing time
