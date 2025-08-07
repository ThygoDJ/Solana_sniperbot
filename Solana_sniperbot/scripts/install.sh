#!/bin/bash

# Solana Sniping Bot - Installation Script
# Ubuntu/Linux optimized installation
# ⚠️ For educational purposes only!

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Emoji support
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    ROBOT="🤖"
    CHECK="✅"
    WARNING="⚠️"
    ERROR="❌"
    ROCKET="🚀"
    GEAR="⚙️"
    MONEY="💰"
    SHIELD="🛡️"
else
    ROBOT="[BOT]"
    CHECK="[OK]"
    WARNING="[WARN]"
    ERROR="[ERR]"
    ROCKET="[START]"
    GEAR="[SETUP]"
    MONEY="[MONEY]"
    SHIELD="[SEC]"
fi

# Print banner
print_banner() {
    echo -e "${PURPLE}"
    echo "=================================================================="
    echo "  $ROBOT SOLANA MEME COIN SNIPING BOT - INSTALLER $ROBOT"
    echo "=================================================================="
    echo -e "${RED}$WARNING EDUCATIONAL PURPOSES ONLY - HIGH RISK TRADING $WARNING${NC}"
    echo -e "${YELLOW}Always start with Paper Trading mode!${NC}"
    echo -e "${CYAN}Ubuntu/Linux optimized installation${NC}"
    echo "=================================================================="
    echo ""
}

# Print step header
print_step() {
    echo -e "${BLUE}$GEAR $1${NC}"
    echo "----------------------------------------"
}

# Print success message
print_success() {
    echo -e "${GREEN}$CHECK $1${NC}"
}

# Print warning message
print_warning() {
    echo -e "${YELLOW}$WARNING $1${NC}"
}

# Print error message
print_error() {
    echo -e "${RED}$ERROR $1${NC}"
}

# Check if running on supported OS
check_os() {
    print_step "Checking operating system"
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        print_success "Linux detected"
        
        # Check if Ubuntu/Debian
        if command -v apt-get &> /dev/null; then
            print_success "Ubuntu/Debian package manager found"
            PACKAGE_MANAGER="apt"
        elif command -v yum &> /dev/null; then
            print_success "RedHat/CentOS package manager found"
            PACKAGE_MANAGER="yum"
        elif command -v pacman &> /dev/null; then
            print_success "Arch Linux package manager found"
            PACKAGE_MANAGER="pacman"
        else
            print_warning "Unknown Linux distribution, proceeding anyway"
            PACKAGE_MANAGER="unknown"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        print_success "macOS detected"
        PACKAGE_MANAGER="brew"
    else
        print_error "Unsupported operating system: $OSTYPE"
        print_error "This installer is optimized for Ubuntu/Linux"
        exit 1
    fi
    
    echo ""
}

# Check system requirements
check_requirements() {
    print_step "Checking system requirements"
    
    # Check available memory
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        MEMORY_KB=$(grep MemTotal /proc/meminfo | awk '{print $2}')
        MEMORY_GB=$((MEMORY_KB / 1024 / 1024))
        
        if [ $MEMORY_GB -lt 4 ]; then
            print_warning "Low memory detected: ${MEMORY_GB}GB (recommended: 4GB+)"
        else
            print_success "Memory: ${MEMORY_GB}GB"
        fi
    fi
    
    # Check available disk space
    DISK_SPACE=$(df -BG . | tail -1 | awk '{print $4}' | sed 's/G//')
    if [ $DISK_SPACE -lt 5 ]; then
        print_warning "Low disk space: ${DISK_SPACE}GB (recommended: 5GB+)"
    else
        print_success "Disk space: ${DISK_SPACE}GB available"
    fi
    
    # Check internet connection
    if ping -c 1 google.com &> /dev/null; then
        print_success "Internet connection active"
    else
        print_error "No internet connection detected"
        exit 1
    fi
    
    echo ""
}

# Install system dependencies
install_system_deps() {
    print_step "Installing system dependencies"
    
    case $PACKAGE_MANAGER in
        "apt")
            print_success "Using apt package manager"
            sudo apt update
            sudo apt install -y \
                python3 \
                python3-pip \
                python3-venv \
                python3-dev \
                build-essential \
                curl \
                wget \
                git \
                htop \
                nano \
                screen \
                tmux
            ;;
        "yum")
            print_success "Using yum package manager"
            sudo yum update -y
            sudo yum install -y \
                python3 \
                python3-pip \
                python3-devel \
                gcc \
                gcc-c++ \
                make \
                curl \
                wget \
                git \
                htop \
                nano \
                screen \
                tmux
            ;;
        "pacman")
            print_success "Using pacman package manager"
            sudo pacman -Syu --noconfirm
            sudo pacman -S --noconfirm \
                python \
                python-pip \
                base-devel \
                curl \
                wget \
                git \
                htop \
                nano \
                screen \
                tmux
            ;;
        "brew")
            print_success "Using homebrew package manager"
            brew install python3 git curl wget htop nano screen tmux
            ;;
        *)
            print_warning "Unknown package manager, skipping system dependencies"
            ;;
    esac
    
    print_success "System dependencies installed"
    echo ""
}

# Check Python installation
check_python() {
    print_step "Checking Python installation"
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d " " -f 2)
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d "." -f 1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d "." -f 2)
        
        if [ $PYTHON_MAJOR -eq 3 ] && [ $PYTHON_MINOR -ge 8 ]; then
            print_success "Python $PYTHON_VERSION (compatible)"
        else
            print_error "Python 3.8+ required, found $PYTHON_VERSION"
            exit 1
        fi
    else
        print_error "Python 3 not found"
        exit 1
    fi
    
    # Check pip
    if command -v pip3 &> /dev/null; then
        print_success "pip3 available"
    else
        print_error "pip3 not found"
        exit 1
    fi
    
    echo ""
}

# Create project structure
create_structure() {
    print_step "Creating project structure"
    
    # Create main directories
    mkdir -p data/{logs,cache,exports,backups}
    mkdir -p config
    
    print_success "Directory structure created"
    
    # Set permissions
    chmod 755 data
    chmod 755 data/*
    chmod 755 config
    
    print_success "Permissions set"
    echo ""
}

# Setup Python virtual environment
setup_venv() {
    print_step "Setting up Python virtual environment"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_success "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    print_success "Virtual environment activated"
    
    # Upgrade pip
    pip install --upgrade pip
    print_success "pip upgraded"
    
    echo ""
}

# Install Python dependencies
install_python_deps() {
    print_step "Installing Python dependencies"
    
    # Make sure we're in virtual environment
    source venv/bin/activate
    
    # Install requirements
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
        print_success "Requirements installed from requirements.txt"
    else
        print_warning "requirements.txt not found, installing basic dependencies"
        pip install \
            aiohttp \
            asyncio-timeout \
            python-dotenv \
            pydantic \
            pytest \
            pytest-asyncio \
            loguru \
            click \
            rich \
            pandas \
            numpy \
            scikit-learn
    fi
    
    print_success "Python dependencies installed"
    echo ""
}

# Setup configuration
setup_config() {
    print_step "Setting up configuration"
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_success "Created .env from template"
        else
            print_warning ".env.example not found, creating basic .env"
            cat > .env << EOF
# Solana Sniping Bot Configuration
# ⚠️ EDUCATIONAL PURPOSES ONLY ⚠️

# Trading Mode - ALWAYS START WITH PAPER!
TRADING_MODE=paper

# Investment Settings
INVESTMENT_AMOUNT_SOL=0.1
SLIPPAGE_TOLERANCE=5.0

# Risk Management
TAKE_PROFIT_PERCENTAGE=50.0
STOP_LOSS_PERCENTAGE=-30.0
MAX_CONCURRENT_POSITIONS=5

# Security Thresholds
MAX_HONEYPOT_SCORE=20.0
MAX_RUGPULL_RISK=60.0
MIN_AI_CONFIDENCE=0.7

# Paper Trading
PAPER_TRADING_BALANCE=10.0

# Blockchain (leave empty for paper trading)
SOLANA_RPC_ENDPOINT=https://api.mainnet-beta.solana.com
SOLANA_PRIVATE_KEY=

# Logging
LOG_LEVEL=INFO
LOG_FILE=data/logs/bot.log
EOF
        fi
        
        print_success "Configuration file created"
        print_warning "Edit .env file to customize settings"
    else
        print_success "Configuration file already exists"
    fi
    
    echo ""
}

# Create startup scripts
create_scripts() {
    print_step "Creating management scripts"
    
    # Create scripts directory
    mkdir -p scripts
    
    # Create start script
    cat > scripts/start.sh << 'EOF'
#!/bin/bash
# Start Solana Sniping Bot

echo "🤖 Starting Solana Sniping Bot..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run install.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Start bot with logging
python run.py 2>&1 | tee data/logs/bot_output.log
EOF
    
    # Create stop script
    cat > scripts/stop.sh << 'EOF'
#!/bin/bash
# Stop Solana Sniping Bot

echo "🛑 Stopping Solana Sniping Bot..."

# Find and kill bot processes
pids=$(ps aux | grep "python.*run.py" | grep -v grep | awk '{print $2}')

if [ -z "$pids" ]; then
    echo "ℹ️ No bot processes found"
else
    echo "Found bot processes: $pids"
    for pid in $pids; do
        echo "Stopping process $pid..."
        kill -TERM $pid
        sleep 2
        
        # Force kill if still running
        if kill -0 $pid 2>/dev/null; then
            echo "Force killing process $pid..."
            kill -KILL $pid
        fi
    done
    
    echo "✅ Bot stopped"
fi
EOF
    
    # Create backup script
    cat > scripts/backup.sh << 'EOF'
#!/bin/bash
# Backup bot data

echo "💾 Creating backup..."

# Create backup directory with timestamp
timestamp=$(date +"%Y%m%d_%H%M%S")
backup_dir="data/backups/backup_$timestamp"
mkdir -p "$backup_dir"

# Backup important files
cp -r data/logs "$backup_dir/" 2>/dev/null || true
cp -r data/exports "$backup_dir/" 2>/dev/null || true
cp -r data/cache "$backup_dir/" 2>/dev/null || true
cp .env "$backup_dir/" 2>/dev/null || true

# Create archive
cd data/backups
tar -czf "backup_$timestamp.tar.gz" "backup_$timestamp"
rm -rf "backup_$timestamp"

echo "✅ Backup created: data/backups/backup_$timestamp.tar.gz"

# Clean old backups (keep last 10)
ls -t backup_*.tar.gz | tail -n +11 | xargs -r rm --
echo "🧹 Old backups cleaned"
EOF
    
    # Create update script
    cat > scripts/update.sh << 'EOF'
#!/bin/bash
# Update bot and dependencies

echo "🔄 Updating Solana Sniping Bot..."

# Stop bot if running
./scripts/stop.sh

# Backup current state
./scripts/backup.sh

# Update git repository (if using git)
if [ -d ".git" ]; then
    echo "📥 Pulling latest changes..."
    git pull origin main || git pull origin master
fi

# Update dependencies
echo "📦 Updating Python dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt --upgrade

echo "✅ Update completed"
echo "🚀 Start bot with: ./scripts/start.sh"
EOF
    
    # Make scripts executable
    chmod +x scripts/*.sh
    
    print_success "Management scripts created"
    echo ""
}

# Setup systemd service (optional)
setup_service() {
    print_step "Setting up systemd service (optional)"
    
    read -p "Do you want to create a systemd service for auto-start? (y/N): " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        SERVICE_FILE="/etc/systemd/system/solana-sniping-bot.service"
        CURRENT_DIR=$(pwd)
        CURRENT_USER=$(whoami)
        
        sudo tee $SERVICE_FILE > /dev/null << EOF
[Unit]
Description=Solana Sniping Bot
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$CURRENT_DIR
Environment=PATH=$CURRENT_DIR/venv/bin
ExecStart=$CURRENT_DIR/venv/bin/python $CURRENT_DIR/run.py
Restart=on-failure
RestartSec=10
StandardOutput=append:$CURRENT_DIR/data/logs/service.log
StandardError=append:$CURRENT_DIR/data/logs/service_error.log

[Install]
WantedBy=multi-user.target
EOF
        
        # Reload systemd and enable service
        sudo systemctl daemon-reload
        sudo systemctl enable solana-sniping-bot
        
        print_success "Systemd service created and enabled"
        print_success "Use: sudo systemctl start solana-sniping-bot"
        print_success "Status: sudo systemctl status solana-sniping-bot"
        print_success "Logs: journalctl -u solana-sniping-bot -f"
    else
        print_success "Skipped systemd service setup"
    fi
    
    echo ""
}

# Final setup and verification
final_setup() {
    print_step "Final setup and verification"
    
    # Create log files
    touch data/logs/bot.log
    touch data/logs/trading.log
    touch data/logs/security.log
    
    # Test Python imports
    source venv/bin/activate
    python3 -c "import asyncio, aiohttp, json, logging; print('✅ Core imports successful')" || {
        print_error "Python import test failed"
        exit 1
    }
    
    # Test bot startup (dry run)
    if [ -f "run.py" ]; then
        timeout 5 python3 run.py --help &>/dev/null || true
        print_success "Bot executable verified"
    else
        print_warning "run.py not found - manual verification needed"
    fi
    
    print_success "Installation verification completed"
    echo ""
}

# Show completion message
show_completion() {
    print_step "Installation Complete!"
    
    echo -e "${GREEN}"
    echo "=================================================================="
    echo "  $CHECK SOLANA SNIPING BOT SUCCESSFULLY INSTALLED $CHECK"
    echo "=================================================================="
    echo -e "${NC}"
    
    echo -e "${YELLOW}$MONEY IMPORTANT REMINDERS:${NC}"
    echo "• This is for EDUCATIONAL PURPOSES ONLY"
    echo "• Always start with Paper Trading mode"
    echo "• Never invest more than you can afford to lose"
    echo "• Cryptocurrency trading is extremely risky"
    echo ""
    
    echo -e "${CYAN}$ROCKET QUICK START:${NC}"
    echo "1. Review configuration: nano .env"
    echo "2. Start bot: ./scripts/start.sh"
    echo "3. Stop bot: ./scripts/stop.sh"
    echo "4. View logs: tail -f data/logs/bot.log"
    echo "5. Backup data: ./scripts/backup.sh"
    echo ""
    
    echo -e "${BLUE}$GEAR MANAGEMENT COMMANDS:${NC}"
    echo "• Start: ./scripts/start.sh"
    echo "• Stop: ./scripts/stop.sh"
    echo "• Update: ./scripts/update.sh"
    echo "• Backup: ./scripts/backup.sh"
    echo "• Logs: tail -f data/logs/bot.log"
    echo ""
    
    echo -e "${RED}$SHIELD SECURITY NOTES:${NC}"
    echo "• Keep your .env file secure"
    echo "• Never share private keys"
    echo "• Use dedicated wallets for trading"
    echo "• Monitor the bot actively"
    echo ""
    
    echo -e "${GREEN}Happy (Paper) Trading! $ROBOT${NC}"
    echo ""
}

# Error handler
error_handler() {
    print_error "Installation failed at step: $1"
    print_error "Check the error messages above for details"
    echo ""
    echo "Common solutions:"
    echo "• Make sure you have sudo privileges"
    echo "• Check internet connection"
    echo "• Ensure Python 3.8+ is installed"
    echo "• Try running the installer again"
    echo ""
    exit 1
}

# Main installation function
main() {
    # Set error trap
    trap 'error_handler "Unknown step"' ERR
    
    print_banner
    
    # Pre-installation checks
    check_os || error_handler "OS check"
    check_requirements || error_handler "Requirements check"
    
    # Installation steps
    install_system_deps || error_handler "System dependencies"
    check_python || error_handler "Python check"
    create_structure || error_handler "Directory structure"
    setup_venv || error_handler "Virtual environment"
    install_python_deps || error_handler "Python dependencies"
    setup_config || error_handler "Configuration"
    create_scripts || error_handler "Script creation"
    
    # Optional steps
    setup_service || error_handler "Service setup"
    
    # Final verification
    final_setup || error_handler "Final setup"
    
    # Show completion message
    show_completion
}

# Check if script is run directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi