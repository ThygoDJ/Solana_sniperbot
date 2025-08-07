# 🤖 Solana Meme Coin Sniping Bot

> **⚠️ WAARSCHUWING**: Dit project is uitsluitend voor **educatieve doeleinden**. Cryptocurrency trading is extreem risicovol en kan leiden tot significante verliezen. Gebruik altijd eerst Paper Trading mode en investeer nooit meer dan je kunt missen.

## 📋 Overzicht

Een geavanceerde Solana trading bot die nieuwe meme coins detecteert en automatisch beslissingen maakt over investeren. De bot gebruikt AI-gestuurde analyse, security checks en risicomanagement.

### ✨ Features

- 🎯 **Automatische Token Detectie** - Monitort Raydium, Pump.fun en andere platforms
- 🧠 **AI-Powered Beslissingen** - Machine learning voor investment keuzes
- 🛡️ **Security Checks** - Honeypot detectie en rugpull analyse
- 📊 **Paper Trading** - Veilig testen zonder echt geld
- ⚡ **Real-time Monitoring** - Live prijs tracking en position management
- 📈 **Risk Management** - Take profit en stop loss automatisering
- 🖥️ **Ubuntu Optimized** - Speciaal geconfigureerd voor Linux servers

## 🚀 Snelle Start (Ubuntu)

### 1. Systeem Vereisten

```bash
# Minimale vereisten
- Ubuntu 20.04+ (of andere Linux distro)
- Python 3.8+
- 4GB RAM (aanbevolen: 8GB+)
- 5GB vrije schijfruimte
- Stabiele internetverbinding
```

### 2. Automatische Installatie

```bash
# Download/clone het project
git clone <repository-url> solana-sniping-bot
cd solana-sniping-bot

# Maak installatie script uitvoerbaar en voer uit
chmod +x scripts/install.sh
./scripts/install.sh

# Of gebruik make (als beschikbaar)
make install
```

### 3. Configuratie

```bash
# Bewerk environment instellingen
nano .env

# Belangrijkste instellingen:
TRADING_MODE=paper          # Start ALTIJD met paper trading!
INVESTMENT_AMOUNT_SOL=0.1   # Bedrag per trade
TAKE_PROFIT_PERCENTAGE=50.0 # Winst percentage
STOP_LOSS_PERCENTAGE=-30.0  # Verlies limiet
```

### 4. Start de Bot

```bash
# Via script (aanbevolen)
./scripts/start.sh

# Of direct
python run.py

# Of via make
make start
```

## 📁 Project Structuur

```
solana-sniping-bot/
├── run.py                    # Hoofdentry point
├── README.md                 # Deze file
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── scripts/                 # Bash scripts
│   ├── install.sh          # Installatie
│   ├── start.sh            # Start bot
│   ├── stop.sh             # Stop bot
│   ├── backup.sh           # Backup data
│   └── update.sh           # Update bot
├── src/                     # Hoofdcode
│   ├── bot/                # Bot core
│   ├── trading/            # Trading engine
│   ├── monitoring/         # Token monitoring
│   ├── security/           # Security checks
│   ├── ai/                 # AI beslissingen
│   ├── blockchain/         # Solana integratie
│   ├── utils/              # Utilities
│   └── models/             # Data modellen
├── config/                  # Configuratie
├── data/                   # Runtime data
│   ├── logs/              # Log bestanden
│   ├── backups/           # Backups
│   ├── cache/             # Cache
│   └── exports/           # Exports
└── tests/                  # Unit tests
```

## ⚙️ Configuratie Opties

### Environment Variabelen (.env)

```bash
# Trading Instellingen
TRADING_MODE=paper                    # paper | live
INVESTMENT_AMOUNT_SOL=0.1            # SOL per trade
SLIPPAGE_TOLERANCE=5.0               # Slippage %
TAKE_PROFIT_PERCENTAGE=50.0          # Take profit %
STOP_LOSS_PERCENTAGE=-30.0           # Stop loss %
MAX_CONCURRENT_POSITIONS=5           # Max posities

# Blockchain
SOLANA_RPC_ENDPOINT=https://api.mainnet-beta.solana.com
SOLANA_PRIVATE_KEY=                  # Voor live trading

# Security Thresholds
MAX_HONEYPOT_SCORE=20.0             # Max honeypot risico
MAX_RUGPULL_RISK=60.0               # Max rugpull risico
MIN_AI_CONFIDENCE=0.7               # Min AI vertrouwen

# Paper Trading
PAPER_TRADING_BALANCE=10.0          # Virtueel startkapitaal

# Logging
LOG_LEVEL=INFO                      # DEBUG | INFO | WARNING | ERROR
LOG_FILE=data/logs/bot.log
```

### Interactief Menu

De bot start met een gebruiksvriendelijk menu waar je alle instellingen kunt configureren:

```
🔧 CONFIGURATIE MENU
==================================================
1. Trading Mode (Paper/Live)
2. Investment Amount per Token  
3. Slippage Tolerance
4. Take Profit Percentage
5. Stop Loss Percentage
6. Max Concurrent Positions
7. Security Settings
8. Wallet Settings
9. Start Bot
0. Exit
```

## 🛡️ Security & Risico Management

### Ingebouwde Security Features

- **Honeypot Detectie** - Controleert of tokens verkoopbaar zijn
- **Rugpull Analyse** - Analyseert liquidity locks en holder distributie
- **Contract Verification** - Verifieert smart contract status
- **AI Risk Scoring** - Machine learning risico assessment

### Risk Management

- **Position Sizing** - Vaste bedragen per trade
- **Stop Loss** - Automatische verlies limieten
- **Take Profit** - Automatische winst realisatie
- **Max Positions** - Limiteert aantal actieve trades
- **Paper Trading** - Test strategie zonder risico

## 📊 Monitoring & Logging

### Log Bestanden

```bash
# Hoofdlog
tail -f data/logs/bot.log

# Trading activiteit
tail -f data/logs/trading.log

# Security events  
tail -f data/logs/security.log

# Live output
tail -f data/logs/bot_output.log
```

### Real-time Status

De bot toont periodiek status updates:

```
🤖 BOT STATUS - 14:30:15
==================================================
Mode: Paper Trading
💰 Balance: 9.8500 SOL
📊 Total P&L: -0.1500 SOL
📈 Win Rate: 60.0%
🔢 Total Trades: 15
🎯 Active Positions: 3
💵 Total Invested: 0.3000 SOL

📋 ACTIVE POSITIONS:
   📈 BONK: +25.3%
   📉 PEPE: -12.1%
   📈 DOGE: +8.7%
```

## 🔧 Management Scripts

### Bot Beheer

```bash
# Start bot
./scripts/start.sh

# Stop bot (graceful)
./scripts/stop.sh

# Herstart bot
./scripts/stop.sh && ./scripts/start.sh
```

### Data Beheer

```bash
# Maak backup
./scripts/backup.sh

# Update bot en dependencies
./scripts/update.sh

# Logs opschonen
rm data/logs/*.log
```

### Systeem Onderhoud

```bash
# Controleer bot status
ps aux | grep python | grep run.py

# Controleer resources
htop
df -h
free -h

# Controleer logs voor errors
grep -i error data/logs/bot.log
```

## 🧪 Testing

### Paper Trading (AANBEVOLEN)

```bash
# Zet in .env:
TRADING_MODE=paper
PAPER_TRADING_BALANCE=10.0

# Start bot - geen echt geld risico!
./scripts/start.sh
```

### Unit Tests

```bash
# Voer tests uit
source venv/bin/activate
python -m pytest tests/ -v

# Met coverage
python -m pytest tests/ --cov=src/ --cov-report=html
```

## 🚨 Veiligheidsrichtlijnen

### KRITIEKE VEILIGHEIDSREGELS

1. **Start ALTIJD met Paper Trading** - Test eerst uitgebreid
2. **Gebruik aparte wallet** - Nooit je hoofdwallet gebruiken
3. **Kleine bedragen** - Begin met minimale investeringen
4. **Backup private keys** - Bewaar veilig en offline
5. **Monitor actief** - Houd de bot in de gaten
6. **Update regelmatig** - Installeer security updates

### Live Trading Voorbereiding

```bash
# 1. Test uitgebreid in paper mode (minimaal 1 week)
# 2. Maak aparte Solana wallet voor trading
# 3. Verstuur kleine test bedrag (0.1-1 SOL)
# 4. Zet private key in environment variable (NOOIT in code!)
export SOLANA_PRIVATE_KEY="your-private-key-here"

# 5. Start met minimale bedragen
INVESTMENT_AMOUNT_SOL=0.01
```

## 📈 Strategieën & Tips

### Beginners Strategie

```bash
# Conservatieve instellingen
INVESTMENT_AMOUNT_SOL=0.05
TAKE_PROFIT_PERCENTAGE=20.0
STOP_LOSS_PERCENTAGE=-15.0
MAX_CONCURRENT_POSITIONS=3
MAX_HONEYPOT_SCORE=10.0
MAX_RUGPULL_RISK=40.0
```

### Ervaren Traders

```bash
# Agressievere instellingen
INVESTMENT_AMOUNT_SOL=0.2
TAKE_PROFIT_PERCENTAGE=100.0
STOP_LOSS_PERCENTAGE=-50.0
MAX_CONCURRENT_POSITIONS=10
MAX_HONEYPOT_SCORE=30.0
MAX_RUGPULL_RISK=70.0
```

## 🔧 Troubleshooting

### Veelvoorkomende Problemen

**Bot start niet:**
```bash
# Check Python environment
source venv/bin/activate
python --version

# Check dependencies
pip install -r requirements.txt

# Check logs
cat data/logs/bot.log
```

**Connection errors:**
```bash
# Check internet verbinding
ping google.com

# Check RPC endpoint
curl -X POST https://api.mainnet-beta.solana.com \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"getHealth"}'
```

**High memory usage:**
```bash
# Monitor resources
htop
free -h

# Restart bot
./scripts/stop.sh && ./scripts/start.sh
```

### Log Analyse

```bash
# Error messages
grep -i "error\|exception\|failed" data/logs/bot.log

# Trading activiteit
grep -i "buy\|sell\|position" data/logs/trading.log

# Performance metrics
grep -i "profit\|loss\|win rate" data/logs/bot.log
```

## 📚 Verdere Documentatie

### Geavanceerde Configuratie

Voor gedetailleerde configuratie opties, zie:
- `docs/configuration.md` - Volledige configuratie gids
- `docs/trading_guide.md` - Trading strategieën
- `docs/security.md` - Security best practices
- `docs/api_reference.md` - API documentatie

### Community & Support

- **GitHub Issues** - Voor bugs en feature requests
- **Discord/Telegram** - Community discussies (indien beschikbaar)
- **Documentation** - Uitgebreide guides in `docs/` directory

## 🤝 Contributing

Bijdragen zijn welkom! Zie `CONTRIBUTING.md` voor richtlijnen.

### Development Setup

```bash
# Clone repository
git clone <repo-url>
cd solana-sniping-bot

# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run tests
make test
```

## ⚖️ Disclaimer

**BELANGRIJKE JURIDISCHE DISCLAIMER:**

- Dit project is uitsluitend voor educatieve doeleinen
- Cryptocurrency trading is extreem risicovol
- De ontwikkelaars zijn niet verantwoordelijk voor verliezen
- Controleer lokale wetgeving voordat je cryptocurrency traded
- Gebruik op eigen risico
- Geen garantie voor winst of functionaliteit

## 📄 Licentie

MIT License - Zie `LICENSE` bestand voor details.

## 🙏 Acknowledgments

- Solana Foundation voor de blockchain infrastructure
- Python community voor excellent libraries
- Open source contributors

---

**🚀 Ready to start? Remember: Education first, profits second!**

```bash
# Quick start commands:
./scripts/install.sh
./scripts/start.sh
```

**Happy (Paper) Trading! 📊🤖**