#!/bin/bash
# Setup script for Voice Wake daemon auto-start (macOS launchd)

set -e

SKILL_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PLIST_NAME="com.openclaw.voice-wake"
PLIST_PATH="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

echo "🎤 OpenClaw Voice Wake System - Setup"
echo "======================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 not found. Please install Python 3.8+."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if virtual environment should be used
VENV_DIR="${SKILL_DIR}/venv"

if [ ! -d "$VENV_DIR" ]; then
    echo ""
    read -p "Create a virtual environment? (recommended) [Y/n]: " create_venv
    create_venv=${create_venv:-Y}
    
    if [[ "$create_venv" =~ ^[Yy] ]]; then
        echo "Creating virtual environment..."
        python3 -m venv "$VENV_DIR"
        echo "✓ Virtual environment created"
    fi
fi

# Activate venv if it exists
if [ -d "$VENV_DIR" ]; then
    source "${VENV_DIR}/bin/activate"
    PYTHON_BIN="${VENV_DIR}/bin/python3"
    echo "✓ Using virtual environment"
else
    PYTHON_BIN=$(which python3)
    echo "⚠ Using system Python"
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
"$PYTHON_BIN" -m pip install --upgrade pip > /dev/null
"$PYTHON_BIN" -m pip install -r "${SKILL_DIR}/requirements.txt"
echo "✓ Dependencies installed"

# Check for Porcupine API key
echo ""
if [ -z "$PORCUPINE_ACCESS_KEY" ]; then
    echo "⚠ PORCUPINE_ACCESS_KEY not set!"
    echo ""
    echo "To use wake word detection, you need a Porcupine API key:"
    echo "1. Go to https://console.picovoice.ai/"
    echo "2. Sign up for a free account"
    echo "3. Copy your API key"
    echo ""
    read -p "Enter your Porcupine API key (or press Enter to skip): " api_key
    
    if [ -n "$api_key" ]; then
        # Add to shell profile
        SHELL_PROFILE="$HOME/.zshrc"
        if [ ! -f "$SHELL_PROFILE" ]; then
            SHELL_PROFILE="$HOME/.bash_profile"
        fi
        
        echo "" >> "$SHELL_PROFILE"
        echo "# OpenClaw Voice Wake - Porcupine API Key" >> "$SHELL_PROFILE"
        echo "export PORCUPINE_ACCESS_KEY=\"$api_key\"" >> "$SHELL_PROFILE"
        
        export PORCUPINE_ACCESS_KEY="$api_key"
        
        echo "✓ API key saved to $SHELL_PROFILE"
    else
        echo "⚠ Skipping API key setup. You'll need to set PORCUPINE_ACCESS_KEY later."
    fi
else
    echo "✓ Porcupine API key found"
fi

# Test microphone access
echo ""
echo "Testing microphone access..."
"$PYTHON_BIN" -c "import pyaudio; p = pyaudio.PyAudio(); p.terminate()" 2>/dev/null && \
    echo "✓ Microphone access OK" || \
    echo "⚠ Warning: Microphone access may be denied. Check System Settings → Privacy → Microphone"

# Setup auto-start with launchd
echo ""
read -p "Setup auto-start on login? [Y/n]: " setup_autostart
setup_autostart=${setup_autostart:-Y}

if [[ "$setup_autostart" =~ ^[Yy] ]]; then
    echo "Creating launchd plist..."
    
    mkdir -p "$HOME/Library/LaunchAgents"
    
    cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${PLIST_NAME}</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON_BIN}</string>
        <string>${SKILL_DIR}/scripts/wake_listener.py</string>
    </array>
    
    <key>EnvironmentVariables</key>
    <dict>
        <key>PORCUPINE_ACCESS_KEY</key>
        <string>${PORCUPINE_ACCESS_KEY}</string>
    </dict>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>${SKILL_DIR}/voice-wake-stdout.log</string>
    
    <key>StandardErrorPath</key>
    <string>${SKILL_DIR}/voice-wake-stderr.log</string>
    
    <key>WorkingDirectory</key>
    <string>${SKILL_DIR}</string>
</dict>
</plist>
EOF
    
    echo "✓ Plist created: $PLIST_PATH"
    
    # Load the service
    launchctl unload "$PLIST_PATH" 2>/dev/null || true
    launchctl load "$PLIST_PATH"
    
    echo "✓ Service loaded and started"
fi

# Summary
echo ""
echo "======================================"
echo "✅ Setup complete!"
echo ""
echo "Commands:"
echo "  Start:   launchctl start ${PLIST_NAME}"
echo "  Stop:    launchctl stop ${PLIST_NAME}"
echo "  Status:  launchctl list | grep voice-wake"
echo "  Logs:    tail -f ${SKILL_DIR}/voice-wake-*.log"
echo ""
echo "Manual run:"
echo "  ${PYTHON_BIN} ${SKILL_DIR}/scripts/wake_listener.py"
echo ""
echo "Say 'Hey OpenClaw' to activate! 🎤"
