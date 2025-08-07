#!/bin/bash

# Solana Sniping Bot - Startup Script
# Safe startup with comprehensive checks
# ⚠️ Educational purposes only!

set -e  # Exit on error

# Color codes and emojis
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

# Emojis (with fallbacks)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    ROBOT="🤖"
    CHECK="✅"
    WARNING="⚠️"
    ERROR="❌"
    ROCKET="🚀"
    GEAR="⚙️"
    SHIELD="🛡️"
    MONEY="💰"
    CLOCK="⏰"
    FIRE="🔥"
else
    ROBOT="[BOT]"
    CHECK="[OK]"
    WARNING="[WARN]"
    ERROR="[ERR]"
    ROCKET="[START]"
    GEAR="[SETUP]"
    SHIELD="[SEC]"
    MONEY="[MONEY]"
    CLOCK="[TIME]"
    FIRE="[HOT]"
fi

# Helper functions
print_header() {
    echo -e "${PURPLE}"
    echo "=================================================================="
    echo "  $ROBOT SOLANA MEME COIN SNIPING BOT - STARTUP $ROBOT"
    echo "=================================================================="
    echo -e "${NC}"
}

print_step() {
    echo -e "${BLUE}$GEAR $1${NC}"
}

print_success() {
    echo -e "${GREEN}$CHECK $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}$WARNING $1${NC}"
}

print_error() {
    echo -e "${RED}$ERROR $1${NC}"
}

print_info() {
    echo -e "${CYAN}ℹ️  $1${NC}"
}

# Check if bot is already running
check_running() {
    print_step "Checking if bot is already running"
    
    pids=$(ps aux | grep "python.*run.py" | grep -v grep | awk '{print $2}' || true)
    
    if [ ! -z "$pids" ]; then
        print_warning "Bot is already running with PID(s): $pids"
        echo ""
        read -p "Do you want to stop the existing instance and start fresh? (y/N): " -n 1 -r
        echo ""
        
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_step "Stopping existing bot instance(s)"
            for pid in $pids; do
                echo "Stopping process $pid..."
                kill -TERM $pid 2>/dev/null || true
                sleep 2
                
                # Force kill if still running
                if kill -0 $pid 2>/dev/null; then
                    echo "Force killing process $pid..."
                    kill -KILL $pid 2>/dev/null || true
                fi
            done
            print_success "Existing instances stopped"
        else
            print_info "Keeping existing instance running"
            exit 0
        fi
    else
        print_success "No existing bot instances found"
    fi
    echo ""
}

# Pre-flight checks
pre_flight_checks() {
    print_step "Performing pre-flight checks"
    
    # Check if we're in the right directory
    if [ ! -f "run.py" ]; then
        print_error "run.py not found. Make sure you're in the bot directory."
        exit 1
    fi
    print_success "Bot directory confirmed"
    
    # Check virtual environment
    if [ ! -d "venv" ]; then
        print_error "Virtual environment not found. Run install.sh first."
        exit 1
    fi
    print_success "Virtual environment found"
    
    # Check configuration
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. Creating default configuration."
        
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_success "Created .env from template"
        else
            print_error "No .env.example found. Cannot create configuration."
            exit 1
        fi
    fi
    print_success "Configuration file found"
    
    # Check required directories
    for dir in "data/logs" "data/cache" "data/exports" "data/backups"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            print_success "Created directory: $dir"
        fi
    done
    
    echo ""
}

# Load and validate configuration
load_config() {
    print_step "Loading and validating configuration"
    
    # Source .env file
    if [ -f ".env" ]; then
        source .env
        print_success "Configuration loaded from .env"
    else
        print_error "Configuration file .env not found"
        exit 1
    fi
    
    # Validate critical settings
    if [ -z "$TRADING_MODE" ]; then
        print_error "TRADING_MODE not set in configuration"
        exit 1
    fi
    
    # Validate trading mode
    if [[ "$TRADING_MODE" != "paper" && "$TRADING_MODE" != "live" ]]; then
        print_error "Invalid TRADING_MODE: $TRADING_MODE (must be 'paper' or 'live')"
        exit 1
    fi
    
    print_success "Trading mode: $TRADING_MODE"
    
    # Check paper trading settings
    if [ "$TRADING_MODE" = "paper" ]; then
        if [ -z "$PAPER_TRADING_BALANCE" ]; then
            print_warning "PAPER_TRADING_BALANCE not set, using default: 10.0"
            export PAPER_TRADING_BALANCE=10.0
        fi
        print_success "Paper trading balance: $PAPER_TRADING_BALANCE SOL"
    fi
    
    # Check live trading settings
    if [ "$TRADING_MODE" = "live" ]; then
        print_warning "LIVE TRADING MODE DETECTED!"
        
        if [ -z "$SOLANA_PRIVATE_KEY" ]; then
            print_error "SOLANA_PRIVATE_KEY required for live trading"
            exit 1
        fi
        
        if [ -z "$INVESTMENT_AMOUNT_SOL" ]; then
            print_error "INVESTMENT_AMOUNT_SOL required for live trading"
            exit 1
        fi
        
        print_warning "This will use REAL MONEY!"
        print_warning "Investment amount: $INVESTMENT_AMOUNT_SOL SOL per trade"
    fi
    
    echo ""
}

# Safety warnings
show_safety_warnings() {
    if [ "$TRADING_MODE" = "live" ]; then
        echo -e "${RED}"
        echo "=================================================================="
        echo "  $FIRE LIVE TRADING MODE - CRITICAL WARNING $FIRE"
        echo "=================================================================="
        echo -e "${NC}"
        echo -e "${RED}$WARNING This bot will trade with REAL MONEY!${NC}"
        echo -e "${RED}$WARNING You can lose ALL your invested funds!${NC}"
        echo -e "${RED}$WARNING Cryptocurrency trading is extremely risky!${NC}"
        echo ""
        echo -e "${YELLOW}Live Trading Settings:${NC}"
        echo "• Investment per trade: $INVESTMENT_AMOUNT_SOL SOL"
        echo "• Take profit: ${TAKE_PROFIT_PERCENTAGE:-50}%"
        echo "• Stop loss: ${STOP_LOSS_PERCENTAGE:--30}%"
        echo "• Max positions: ${MAX_CONCURRENT_POSITIONS:-5}"
        echo ""
        echo -e "${RED}$MONEY FINANCIAL RISK WARNINGS:${NC}"
        echo "• Only use funds you can afford to lose completely"
        echo "• Meme coins are extremely volatile and risky"
        echo "• Most meme coins lose value quickly"
        echo "• Bot decisions may be wrong"
        echo "• Market conditions can change rapidly"
        echo ""
        
        read -p "Do you understand the risks and want to proceed with LIVE TRADING? (type 'I UNDERSTAND THE RISKS'): " -r
        echo ""
        
        if [ "$REPLY" != "I UNDERSTAND THE RISKS" ]; then
            print_info "Live trading cancelled. Consider using paper trading mode first."
            exit 0
        fi
        
        print_warning "Live trading confirmed. Proceeding with REAL MONEY mode."
        echo ""
    else
        echo -e "${GREEN}"
        echo "=================================================================="
        echo "  $SHIELD PAPER TRADING MODE - SAFE SIMULATION $SHIELD"
        echo "=================================================================="
        echo -e "${NC}"
        echo -e "${GREEN}$CHECK No real money at risk - perfect for learning!${NC}"
        echo ""
        echo -e "${CYAN}Paper Trading Settings:${NC}"
        echo "• Starting balance: $PAPER_TRADING_BALANCE SOL (virtual)"
        echo "• Investment per trade: ${INVESTMENT_AMOUNT_SOL:-0.1} SOL (simulated)"
        echo "• Take profit: ${TAKE_PROFIT_PERCENTAGE:-50}%"
        echo "• Stop loss: ${STOP_LOSS_PERCENTAGE:--30}%"
        echo "• Max positions: ${MAX_CONCURRENT_POSITIONS:-5}"
        echo ""
        echo -e "${GREEN}$CHECK All trades are simulated - no real money used${NC}"
        echo -e "${GREEN}$CHECK Perfect for testing strategies and learning${NC}"
        echo -e "${GREEN}$CHECK You can experiment safely${NC}"
        echo ""
    fi
}

# System resource check
check_resources() {
    print_step "Checking system resources"
    
    # Check available memory
    if command -v free &> /dev/null; then
        AVAILABLE_MEM=$(free -m | awk 'NR==2{printf "%.1f", $7/1024}')
        print_success "Available memory: ${AVAILABLE_MEM}GB"
        
        if (( $(echo "$AVAILABLE_MEM < 1.0" | bc -l) )); then
            print_warning "Low available memory. Bot may run slowly."
        fi
    fi
    
    # Check disk space
    AVAILABLE_DISK=$(df -BG . | tail -1 | awk '{print $4}' | sed 's/G//')
    print_success "Available disk space: ${AVAILABLE_DISK}GB"
    
    if [ $AVAILABLE_DISK -lt 1 ]; then
        print_warning "Low disk space. Consider cleaning logs."
    fi
    
    # Check CPU load
    if command -v uptime &> /dev/null; then
        LOAD_AVG=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
        print_success "System load: $LOAD_AVG"
    fi
    
    echo ""
}

# Network connectivity check
check_network() {
    print_step "Checking network connectivity"
    
    # Check internet connection
    if ping -c 1 google.com &> /dev/null; then
        print_success "Internet connection active"
    else
        print_error "No internet connection. Bot requires internet access."
        exit 1
    fi
    
    # Check Solana RPC endpoint
    if [ ! -z "$SOLANA_RPC_ENDPOINT" ]; then
        if curl -s "$SOLANA_RPC_ENDPOINT" &> /dev/null; then
            print_success "Solana RPC endpoint reachable"
        else
            print_warning "Solana RPC endpoint may be unreachable"
        fi
    fi
    
    echo ""
}

# Activate virtual environment and check dependencies
setup_environment() {
    print_step "Setting up Python environment"
    
    # Activate virtual environment
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        print_success "Virtual environment activated"
    else
        print_error "Virtual environment activation script not found"
        exit 1
    fi
    
    # Check Python version
    PYTHON_VERSION=$(python --version 2>&1 | cut -d " " -f 2)
    print_success "Python version: $PYTHON_VERSION"
    
    # Quick dependency check
    python -c "import asyncio, aiohttp, json, logging" 2>/dev/null && {
        print_success "Core dependencies available"
    } || {
        print_error "Missing core dependencies. Run: pip install -r requirements.txt"
        exit 1
    }
    
    echo ""
}

# Create startup session info
create_session_info() {
    print_step "Creating session information"
    
    SESSION_ID="session_$(date +%Y%m%d_%H%M%S)"
    SESSION_FILE="data/logs/session_$SESSION_ID.log"
    
    # Create session log
    cat > "$SESSION_FILE" << EOF
Solana Sniping Bot Session Started
==================================
Session ID: $SESSION_ID
Start Time: $(date)
Trading Mode: $TRADING_MODE
User: $(whoami)
Host: $(hostname)
Directory: $(pwd)
Python: $(python --version)
Configuration: .env

Session Log: $SESSION_FILE
Main Log: data/logs/bot.log
Trading Log: data/logs/trading.log
Security Log: data/logs/security.log

⚠️ Remember: This is for educational purposes only!
EOF
    
    print_success "Session info created: $SESSION_FILE"
    
    # Export session info for the bot
    export BOT_SESSION_ID="$SESSION_ID"
    export BOT_SESSION_FILE="$SESSION_FILE"
    
    echo ""
}

# Final countdown and launch
launch_bot() {
    print_step "Launching bot in 5 seconds"
    
    echo -e "${YELLOW}Starting countdown...${NC}"
    for i in {5..1}; do
        echo -e "${YELLOW}$CLOCK Starting in $i seconds... (Ctrl+C to cancel)${NC}"
        sleep 1
    done
    
    echo ""
    echo -e "${GREEN}"
    echo "=================================================================="
    echo "  $ROCKET LAUNCHING SOLANA SNIPING BOT $ROCKET"
    echo "=================================================================="
    echo -e "${NC}"
    echo -e "${GREEN}$CHECK All systems ready${NC}"
    echo -e "${GREEN}$CHECK Configuration validated${NC}"
    echo -e "${GREEN}$CHECK Environment prepared${NC}"
    echo ""
    
    if [ "$TRADING_MODE" = "paper" ]; then
        echo -e "${CYAN}$SHIELD Paper Trading Mode - Safe simulation${NC}"
    else
        echo -e "${RED}$FIRE Live Trading Mode - REAL MONEY AT RISK${NC}"
    fi
    
    echo ""
    echo -e "${BLUE}$GEAR Control Commands:${NC}"
    echo "• Stop bot: Ctrl+C (graceful shutdown)"
    echo "• Force stop: ./scripts/stop.sh"
    echo "• View logs: tail -f data/logs/bot.log"
    echo "• Monitor: watch 'tail -10 data/logs/bot.log'"
    echo ""
    
    # Launch the bot with proper error handling
    echo -e "${PURPLE}$ROBOT Bot starting...${NC}"
    echo "=================================================================="
    
    # Run bot with output logging
    if [ "$1" = "--background" ] || [ "$1" = "-b" ]; then
        # Background mode
        nohup python run.py > data/logs/bot_output.log 2>&1 &
        BOT_PID=$!
        echo "$BOT_PID" > data/bot.pid
        print_success "Bot started in background mode (PID: $BOT_PID)"
        print_info "Monitor with: tail -f data/logs/bot_output.log"
        print_info "Stop with: ./scripts/stop.sh"
    else
        # Foreground mode with live output
        python run.py 2>&1 | tee data/logs/bot_output.log
    fi
}

# Cleanup function
cleanup() {
    echo ""
    print_step "Bot shutdown initiated"
    
    # Remove PID file if it exists
    if [ -f "data/bot.pid" ]; then
        rm data/bot.pid
        print_success "PID file removed"
    fi
    
    # Log shutdown
    if [ ! -z "$SESSION_FILE" ] && [ -f "$SESSION_FILE" ]; then
        echo "" >> "$SESSION_FILE"
        echo "Session ended: $(date)" >> "$SESSION_FILE"
        echo "Shutdown reason: User interrupt" >> "$SESSION_FILE"
    fi
    
    print_success "Bot shutdown completed"
    echo ""
    echo -e "${GREEN}Thank you for using Solana Sniping Bot!${NC}"
    echo -e "${YELLOW}Remember: This is for educational purposes only${NC}"
    echo ""
}

# Error handler
error_handler() {
    print_error "Bot startup failed: $1"
    
    # Log error if session file exists
    if [ ! -z "$SESSION_FILE" ] && [ -f "$SESSION_FILE" ]; then
        echo "" >> "$SESSION_FILE"
        echo "Session failed: $(date)" >> "$SESSION_FILE"
        echo "Error: $1" >> "$SESSION_FILE"
    fi
    
    echo ""
    echo "Troubleshooting steps:"
    echo "1. Check the logs: tail -20 data/logs/bot.log"
    echo "2. Verify configuration: cat .env"
    echo "3. Test dependencies: pip install -r requirements.txt"
    echo "4. Check Python environment: python --version"
    echo "5. Restart from clean state: ./scripts/stop.sh && ./scripts/start.sh"
    echo ""
    exit 1
}

# Help function
show_help() {
    echo "Solana Sniping Bot Startup Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help        Show this help message"
    echo "  -b, --background  Start bot in background mode"
    echo "  -c, --check       Run pre-flight checks only"
    echo "  -v, --verbose     Enable verbose output"
    echo "  --no-warnings     Skip safety warnings"
    echo ""
    echo "Examples:"
    echo "  $0                # Start bot in foreground mode"
    echo "  $0 --background   # Start bot in background mode"
    echo "  $0 --check        # Run checks without starting"
    echo ""
    echo "Control:"
    echo "  Ctrl+C           # Stop bot (graceful)"
    echo "  ./scripts/stop.sh # Force stop bot"
    echo ""
}

# Main function
main() {
    # Set up signal handlers
    trap cleanup SIGINT SIGTERM
    trap 'error_handler "Unexpected error"' ERR
    
    # Parse command line arguments
    BACKGROUND_MODE=false
    CHECK_ONLY=false
    VERBOSE=false
    SKIP_WARNINGS=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -b|--background)
                BACKGROUND_MODE=true
                shift
                ;;
            -c|--check)
                CHECK_ONLY=true
                shift
                ;;
            -v|--verbose)
                VERBOSE=true
                set -x  # Enable debug mode
                shift
                ;;
            --no-warnings)
                SKIP_WARNINGS=true
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Show header
    print_header
    
    # Run startup sequence
    check_running
    pre_flight_checks
    load_config
    
    if [ "$SKIP_WARNINGS" = false ]; then
        show_safety_warnings
    fi
    
    check_resources
    check_network
    setup_environment
    create_session_info
    
    # If check only mode, exit here
    if [ "$CHECK_ONLY" = true ]; then
        print_success "All pre-flight checks passed!"
        echo ""
        echo -e "${GREEN}Ready to start bot with: $0${NC}"
        exit 0
    fi
    
    # Show final status
    echo -e "${GREEN}$CHECK All startup checks completed successfully${NC}"
    echo ""
    
    # Launch bot
    if [ "$BACKGROUND_MODE" = true ]; then
        launch_bot --background
    else
        launch_bot
    fi
}

# Script execution check
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi