import json
from models.config import BotConfig, TradingMode

class ConfigurationMenu:
    """CLI-menu voor het instellen van de botconfiguratie."""

    async def show_main_menu(self) -> BotConfig:
        print("\n🛠️  CONFIGURATIE MENU")
        print("=" * 50)

        mode_input = input("Kies trading mode (paper/live) [paper]: ").strip().lower()
        trading_mode = TradingMode.LIVE_TRADING if mode_input == "live" else TradingMode.PAPER_TRADING

        if trading_mode == TradingMode.PAPER_TRADING:
            paper_balance = float(input("Paper balance (SOL) [10.0]: ") or "10.0")
            wallet_key = ""
        else:
            wallet_key = input("Voer je private key in: ").strip()
            paper_balance = 0.0

        investment = float(input("Investment per token (SOL) [0.1]: ") or "0.1")
        take_profit = float(input("Take profit (%) [30]: ") or "30")
        stop_loss = float(input("Stop loss (%) [15]: ") or "15")
        max_positions = int(input("Max gelijktijdige posities [3]: ") or "3")
        honeypot_threshold = float(input("Max honeypot score (%) [40]: ") or "40")
        rugpull_threshold = float(input("Max rugpull risico (%) [50]: ") or "50")
        min_ai_confidence = float(input("Minimale AI confidence (0.0-1.0) [0.7]: ") or "0.7")
        rpc_endpoint = input("Solana RPC endpoint [https://api.mainnet-beta.solana.com]: ") or "https://api.mainnet-beta.solana.com"

        config = BotConfig(
            trading_mode=trading_mode,
            wallet_private_key=wallet_key,
            paper_trading_balance=paper_balance,
            investment_amount_sol=investment,
            take_profit_percentage=take_profit,
            stop_loss_percentage=stop_loss,
            max_concurrent_positions=max_positions,
            max_honeypot_score=honeypot_threshold,
            max_rugpull_risk=rugpull_threshold,
            min_ai_confidence=min_ai_confidence,
            rpc_endpoint=rpc_endpoint,
        )

        # Sla ook direct config op als JSON (optioneel)
        with open("config/settings.json", "w") as f:
            json.dump(config.model_dump(), f, indent=2)

        return config
# Leeg voorbeeldbestand
