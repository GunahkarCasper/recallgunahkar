# Recall Trading Agent 🤖

AI-powered portfolio management and trading agent for the Recall Network competition.

## 🚀 Features

- **AI-Powered Trading**: OpenAI integration for intelligent trading decisions
- **Portfolio Rebalancing**: Automatic portfolio rebalancing with configurable thresholds
- **Web Dashboard**: Real-time portfolio monitoring and manual trading interface
- **Competition Integration**: Full Recall Network competition support
- **Multi-Chain Support**: Ethereum and Solana token trading
- **Real-time Monitoring**: Live portfolio status and trade history

## 📊 Dashboard Features

- **Portfolio Overview**: Real-time holdings, values, and allocations
- **Interactive Charts**: Doughnut charts showing portfolio distribution
- **Manual Trading**: Execute buy/sell orders for supported tokens
- **Competition Status**: View rankings and participant information
- **Trade History**: Track all executed trades with success/failure status
- **Auto-refresh**: Dashboard updates every 30 seconds

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- Recall Network API key
- OpenAI API key (optional, for AI features)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/GunahkarCasper/recallgunahkar.git
   cd recallgunahkar
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   # Copy example config files
   cp env_config.example.py env_config.py
   cp portfolio_config.example.json portfolio_config.json
   
   # Edit env_config.py with your API keys
   nano env_config.py
   ```

4. **Configure portfolio allocations**
   ```bash
   # Edit portfolio_config.json with your target allocations
   nano portfolio_config.json
   ```

## ⚙️ Configuration

### Environment Variables (env_config.py)

```python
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
```

### Portfolio Configuration (portfolio_config.json)

```json
{
  "USDC": 0.25,
  "WETH": 0.4,
  "WBTC": 0.2,
  "SOL": 0.15
}
```

## 🚀 Usage

### Start Web Dashboard

```bash
python web_interface.py
```

Dashboard will be available at: http://localhost:5000

### Run Trading Agent

```bash
python run_agent.py
```

### Manual Portfolio Rebalancing

```bash
python portfolio_manager.py
```

## 📁 Project Structure

```
recallgunahkar/
├── web_interface.py          # Flask web dashboard
├── portfolio_manager.py      # Main portfolio management logic
├── recall_client.py          # Recall Network API client
├── run_agent.py             # Agent runner script
├── env_config.py            # Environment configuration (create from example)
├── portfolio_config.json    # Portfolio allocations (create from example)
├── requirements.txt         # Python dependencies
├── templates/
│   └── index.html          # Dashboard HTML template
└── README.md               # This file
```

## 🔧 API Endpoints

### Web Dashboard API

- `GET /` - Main dashboard page
- `GET /api/status` - Portfolio status
- `POST /api/rebalance` - Trigger manual rebalancing
- `POST /api/trade` - Execute manual trade
- `GET /api/competition/status` - Competition status
- `GET /api/competition/leaderboard` - Leaderboard
- `GET /api/trades` - Trade history
- `GET /api/health` - Health check

### Manual Trade Format

```json
{
  "symbol": "WETH",
  "side": "buy",
  "amount": 100.0,
  "reason": "Manual trade"
}
```

## 🎯 Supported Tokens

- **USDC** - USD Coin
- **WETH** - Wrapped Ethereum
- **WBTC** - Wrapped Bitcoin
- **SOL** - Solana
- **USDbC** - Recall Network USD Base Coin

## 🔒 Security

- API keys are stored in `env_config.py` (not committed to git)
- Sensitive files are excluded via `.gitignore`
- All API communications use HTTPS
- Rate limiting implemented for API calls

## 🤖 AI Features

The agent uses OpenAI's GPT models for:
- Market sentiment analysis
- Dynamic target allocation adjustment
- Trade timing optimization
- Risk assessment

## 📈 Performance Monitoring

- Real-time portfolio value tracking
- Trade success rate monitoring
- Competition ranking updates
- Performance analytics

## 🐛 Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Check your Recall API key in `env_config.py`
   - Verify network connectivity
   - Ensure API endpoint is correct

2. **Portfolio Not Loading**
   - Verify portfolio configuration
   - Check API permissions
   - Review error logs

3. **Trades Not Executing**
   - Check minimum trade size settings
   - Verify sufficient balance
   - Review trade parameters

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

---

**Made with ❤️ for the Recall Network Competition**
