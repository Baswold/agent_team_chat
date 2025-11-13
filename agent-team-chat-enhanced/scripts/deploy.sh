#!/bin/bash
# Deployment script for Agent Team Chat

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

echo_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

echo_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo_error "Please do not run as root. This script will use sudo when needed."
    exit 1
fi

# Variables
APP_USER="atc"
APP_DIR="/opt/agent-team-chat"
REPO_URL="https://github.com/your-username/agent-team-chat-enhanced.git"
BRANCH="main"

# Parse arguments
SKIP_DEPS=false
SKIP_BACKUP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-deps)
            SKIP_DEPS=true
            shift
            ;;
        --skip-backup)
            SKIP_BACKUP=false
            shift
            ;;
        *)
            echo_error "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo_info "Starting Agent Team Chat deployment..."

# Install system dependencies
if [ "$SKIP_DEPS" = false ]; then
    echo_info "Installing system dependencies..."
    sudo apt-get update
    sudo apt-get install -y python3.11 python3.11-venv python3-pip sqlite3 nginx git
fi

# Create application user if it doesn't exist
if ! id "$APP_USER" &>/dev/null; then
    echo_info "Creating application user: $APP_USER"
    sudo useradd -r -s /bin/bash -d "$APP_DIR" "$APP_USER"
fi

# Create application directory
if [ ! -d "$APP_DIR" ]; then
    echo_info "Creating application directory: $APP_DIR"
    sudo mkdir -p "$APP_DIR"
    sudo chown "$APP_USER:$APP_USER" "$APP_DIR"
fi

# Backup existing installation
if [ "$SKIP_BACKUP" = false ] && [ -d "$APP_DIR/agent-team-chat-enhanced" ]; then
    echo_info "Backing up existing installation..."
    BACKUP_DIR="$APP_DIR/backup-$(date +%Y%m%d-%H%M%S)"
    sudo -u "$APP_USER" cp -r "$APP_DIR/agent-team-chat-enhanced" "$BACKUP_DIR"
    echo_info "Backup created at: $BACKUP_DIR"
fi

# Clone or update repository
if [ ! -d "$APP_DIR/agent-team-chat-enhanced" ]; then
    echo_info "Cloning repository..."
    sudo -u "$APP_USER" git clone "$REPO_URL" "$APP_DIR/agent-team-chat-enhanced"
    cd "$APP_DIR/agent-team-chat-enhanced"
    sudo -u "$APP_USER" git checkout "$BRANCH"
else
    echo_info "Updating repository..."
    cd "$APP_DIR/agent-team-chat-enhanced"
    sudo -u "$APP_USER" git fetch origin
    sudo -u "$APP_USER" git checkout "$BRANCH"
    sudo -u "$APP_USER" git pull origin "$BRANCH"
fi

# Create virtual environment
if [ ! -d "$APP_DIR/agent-team-chat-enhanced/venv" ]; then
    echo_info "Creating virtual environment..."
    sudo -u "$APP_USER" python3.11 -m venv "$APP_DIR/agent-team-chat-enhanced/venv"
fi

# Install Python dependencies
echo_info "Installing Python dependencies..."
sudo -u "$APP_USER" "$APP_DIR/agent-team-chat-enhanced/venv/bin/pip" install --upgrade pip
sudo -u "$APP_USER" "$APP_DIR/agent-team-chat-enhanced/venv/bin/pip" install -e "$APP_DIR/agent-team-chat-enhanced"
sudo -u "$APP_USER" "$APP_DIR/agent-team-chat-enhanced/venv/bin/pip" install -r "$APP_DIR/agent-team-chat-enhanced/requirements.txt"

# Create .env if it doesn't exist
if [ ! -f "$APP_DIR/agent-team-chat-enhanced/.env" ]; then
    echo_info "Creating .env file..."
    sudo -u "$APP_USER" cp "$APP_DIR/agent-team-chat-enhanced/.env.example" "$APP_DIR/agent-team-chat-enhanced/.env"

    # Generate secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sudo -u "$APP_USER" sed -i "s/change-me-to-a-random-secret-key/$SECRET_KEY/" "$APP_DIR/agent-team-chat-enhanced/.env"

    echo_warn "Please review and update $APP_DIR/agent-team-chat-enhanced/.env"
fi

# Create data directories
echo_info "Creating data directories..."
sudo -u "$APP_USER" mkdir -p "$APP_DIR/data" "$APP_DIR/images" "$APP_DIR/backups"

# Set permissions
echo_info "Setting permissions..."
sudo chown -R "$APP_USER:$APP_USER" "$APP_DIR"
sudo chmod 600 "$APP_DIR/agent-team-chat-enhanced/.env"

# Install systemd service
echo_info "Installing systemd service..."
sudo cp "$APP_DIR/agent-team-chat-enhanced/scripts/agent-team-chat.service" /etc/systemd/system/
sudo systemctl daemon-reload

# Enable and start service
echo_info "Enabling and starting service..."
sudo systemctl enable agent-team-chat
sudo systemctl restart agent-team-chat

# Wait for service to start
sleep 3

# Check service status
if sudo systemctl is-active --quiet agent-team-chat; then
    echo_info "Service is running"
else
    echo_error "Service failed to start. Check logs with: sudo journalctl -u agent-team-chat -n 50"
    exit 1
fi

# Test health endpoint
echo_info "Testing health endpoint..."
if curl -f http://localhost:5001/api/health > /dev/null 2>&1; then
    echo_info "Health check passed"
else
    echo_warn "Health check failed. Service may still be starting up."
fi

# Configure nginx (optional)
if command -v nginx &> /dev/null; then
    if [ ! -f "/etc/nginx/sites-available/agent-team-chat" ]; then
        echo_info "Nginx is installed. To configure reverse proxy:"
        echo_info "  sudo cp $APP_DIR/agent-team-chat-enhanced/nginx/nginx.conf /etc/nginx/sites-available/agent-team-chat"
        echo_info "  sudo ln -s /etc/nginx/sites-available/agent-team-chat /etc/nginx/sites-enabled/"
        echo_info "  sudo nginx -t && sudo systemctl reload nginx"
    fi
fi

# Setup backup cron job
if ! sudo crontab -u "$APP_USER" -l 2>/dev/null | grep -q "backup.sh"; then
    echo_info "Setting up backup cron job..."
    (sudo crontab -u "$APP_USER" -l 2>/dev/null; echo "0 2 * * * $APP_DIR/agent-team-chat-enhanced/scripts/backup.sh") | sudo crontab -u "$APP_USER" -
fi

echo_info ""
echo_info "========================================="
echo_info "Deployment completed successfully!"
echo_info "========================================="
echo_info ""
echo_info "Service status: sudo systemctl status agent-team-chat"
echo_info "Logs: sudo journalctl -u agent-team-chat -f"
echo_info "Configuration: $APP_DIR/agent-team-chat-enhanced/.env"
echo_info "Access: http://localhost:5001"
echo_info ""
echo_info "Next steps:"
echo_info "1. Review and update .env configuration"
echo_info "2. Configure nginx reverse proxy (if desired)"
echo_info "3. Set up SSL certificates"
echo_info "4. Configure firewall rules"
echo_info ""
