#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════╗"
echo "║   Agent Team Chat - Easy Installation Script          ║"
echo "║   MCP Server Setup & Configuration                    ║"
echo "╚════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Function to print status messages
print_status() {
    echo -e "${BLUE}[*]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Check Python version
print_status "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 11 ]); then
    print_error "Python 3.11 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

print_success "Python $PYTHON_VERSION detected"

# Check if we need to clone the repo
if [ ! -f "$SCRIPT_DIR/pyproject.toml" ]; then
    print_error "This script must be run from the agent-team-chat-enhanced directory"
    exit 1
fi

# Create virtual environment
print_status "Setting up virtual environment..."
if [ -d "$SCRIPT_DIR/venv" ]; then
    print_warning "Virtual environment already exists. Skipping creation."
else
    python3 -m venv "$SCRIPT_DIR/venv"
    print_success "Virtual environment created"
fi

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
print_success "Pip upgraded"

# Install the package
print_status "Installing agent-team-chat package and dependencies..."
pip install -e "$SCRIPT_DIR" > /dev/null 2>&1
print_success "Package installed successfully"

# Create data directory
print_status "Creating data directories..."
mkdir -p "$SCRIPT_DIR/data"
mkdir -p "$SCRIPT_DIR/images"
print_success "Data directories created"

# Get absolute paths
DB_PATH="$SCRIPT_DIR/data/data.db"
IMAGE_DIR="$SCRIPT_DIR/images"
VENV_PYTHON="$SCRIPT_DIR/venv/bin/python"

# Ask user where to install MCP server
echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}Where would you like to add the MCP server?${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
echo ""
echo "1) Claude Desktop (macOS)"
echo "2) Claude Desktop (Windows)"
echo "3) Claude Desktop (Linux)"
echo "4) VS Code / Cline"
echo "5) Custom location (you provide the path)"
echo "6) Skip MCP configuration (manual setup)"
echo ""
read -p "Enter your choice (1-6): " choice

configure_mcp() {
    local config_file=$1
    local config_dir=$(dirname "$config_file")

    # Create config directory if it doesn't exist
    mkdir -p "$config_dir"

    # Check if config file exists
    if [ -f "$config_file" ]; then
        print_status "Found existing configuration at $config_file"

        # Check if agent-team-chat is already configured
        if grep -q '"agent-team-chat"' "$config_file" 2>/dev/null; then
            print_warning "Agent Team Chat is already configured in this file."
            read -p "Do you want to update it? (y/n): " update_choice
            if [ "$update_choice" != "y" ] && [ "$update_choice" != "Y" ]; then
                print_status "Skipping configuration update."
                return
            fi
        fi

        # Backup existing config
        cp "$config_file" "$config_file.backup"
        print_success "Backed up existing config to $config_file.backup"
    fi

    # Create or update configuration
    print_status "Configuring MCP server..."

    # Create the configuration JSON
    cat > "$config_file" << EOF
{
  "mcpServers": {
    "agent-team-chat": {
      "command": "$VENV_PYTHON",
      "args": ["-m", "agent_team_chat.server"],
      "env": {
        "ATC_DB_PATH": "$DB_PATH",
        "ATC_IMAGE_DIR": "$IMAGE_DIR",
        "ATC_RATE_LIMIT_CAPACITY": "10",
        "ATC_RATE_LIMIT_INTERVAL": "60"
      }
    }
  }
}
EOF

    print_success "MCP server configured at $config_file"
}

case $choice in
    1)
        CONFIG_FILE="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
        configure_mcp "$CONFIG_FILE"
        ;;
    2)
        CONFIG_FILE="$APPDATA/Claude/claude_desktop_config.json"
        configure_mcp "$CONFIG_FILE"
        ;;
    3)
        CONFIG_FILE="$HOME/.config/Claude/claude_desktop_config.json"
        configure_mcp "$CONFIG_FILE"
        ;;
    4)
        print_status "For VS Code / Cline, add this to your MCP settings:"
        echo ""
        echo -e "${YELLOW}{"
        echo "  \"agent-team-chat\": {"
        echo "    \"command\": \"$VENV_PYTHON\","
        echo "    \"args\": [\"-m\", \"agent_team_chat.server\"],"
        echo "    \"env\": {"
        echo "      \"ATC_DB_PATH\": \"$DB_PATH\","
        echo "      \"ATC_IMAGE_DIR\": \"$IMAGE_DIR\""
        echo "    }"
        echo "  }"
        echo -e "}${NC}"
        echo ""
        ;;
    5)
        read -p "Enter the full path to your MCP config file: " CUSTOM_PATH
        configure_mcp "$CUSTOM_PATH"
        ;;
    6)
        print_status "Skipping MCP configuration."
        echo ""
        echo "To configure manually later, add this to your MCP config:"
        echo ""
        echo -e "${YELLOW}{"
        echo "  \"mcpServers\": {"
        echo "    \"agent-team-chat\": {"
        echo "      \"command\": \"$VENV_PYTHON\","
        echo "      \"args\": [\"-m\", \"agent_team_chat.server\"],"
        echo "      \"env\": {"
        echo "        \"ATC_DB_PATH\": \"$DB_PATH\","
        echo "        \"ATC_IMAGE_DIR\": \"$IMAGE_DIR\""
        echo "      }"
        echo "    }"
        echo "  }"
        echo -e "}${NC}"
        ;;
    *)
        print_error "Invalid choice"
        exit 1
        ;;
esac

# Create quick start scripts
print_status "Creating quick start scripts..."

# Create start_web.sh
cat > "$SCRIPT_DIR/start_web.sh" << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/venv/bin/activate"
cd "$SCRIPT_DIR"
python start_ui.py
EOF

chmod +x "$SCRIPT_DIR/start_web.sh"

# Create start_mcp.sh
cat > "$SCRIPT_DIR/start_mcp.sh" << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/venv/bin/activate"
export ATC_DB_PATH="$SCRIPT_DIR/data/data.db"
export ATC_IMAGE_DIR="$SCRIPT_DIR/images"
python -m agent_team_chat.server
EOF

chmod +x "$SCRIPT_DIR/start_mcp.sh"

print_success "Quick start scripts created"

# Installation complete
echo ""
echo -e "${GREEN}"
echo "╔════════════════════════════════════════════════════════╗"
echo "║         Installation Complete! 🎉                     ║"
echo "╚════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""
echo -e "${BLUE}Quick Start:${NC}"
echo ""
echo -e "  ${GREEN}1. Start Web UI:${NC}"
echo -e "     ${YELLOW}$SCRIPT_DIR/start_web.sh${NC}"
echo -e "     or: ${YELLOW}cd $SCRIPT_DIR && source venv/bin/activate && python start_ui.py${NC}"
echo ""
echo -e "  ${GREEN}2. Test MCP Server:${NC}"
echo -e "     ${YELLOW}$SCRIPT_DIR/start_mcp.sh${NC}"
echo ""
echo -e "  ${GREEN}3. Restart your MCP client${NC} (Claude Desktop, VS Code, etc.)"
echo ""
echo -e "${BLUE}Paths:${NC}"
echo -e "  Database: ${YELLOW}$DB_PATH${NC}"
echo -e "  Images:   ${YELLOW}$IMAGE_DIR${NC}"
echo -e "  Venv:     ${YELLOW}$SCRIPT_DIR/venv${NC}"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo -e "  README:   ${YELLOW}$SCRIPT_DIR/README.md${NC}"
echo -e "  Tools:    ${YELLOW}$SCRIPT_DIR/MCP_TOOLS_REFERENCE.md${NC}"
echo -e "  UI Guide: ${YELLOW}$SCRIPT_DIR/UI_QUICK_REFERENCE.md${NC}"
echo ""
print_success "Ready to use Agent Team Chat!"
echo ""
