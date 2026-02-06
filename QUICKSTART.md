# 🚀 Quick Start Guide

Get the Voice Wake system up and running in 5 minutes!

## Prerequisites

- macOS (required for launchd and 'say' command)
- Python 3.8 or higher
- Microphone access
- Internet connection (for initial setup)

## Step 1: Get Porcupine API Key

1. Go to https://console.picovoice.ai/
2. Sign up for a free account (no credit card required)
3. Copy your API access key
4. Save it for the next step

## Step 2: Run Setup

```bash
cd /Users/utlan1101/.openclaw/workspace/skills/voice-wake
./setup-daemon.sh
```

The setup script will:
- Create a virtual environment
- Install all dependencies
- Ask for your Porcupine API key
- Set up auto-start on login
- Start the service

Follow the prompts and provide your API key when asked.

## Step 3: Grant Microphone Permission

When prompted, grant microphone access:
- System Settings → Privacy & Security → Microphone
- Enable for Terminal (or your terminal app)

## Step 4: Test It!

Say: **"Hey OpenClaw, are you there?"**

You should hear: "Voice wake system is active and listening!"

## Troubleshooting Setup

### Setup failed with "command not found: python3"
Install Python 3:
```bash
brew install python3
```

### "Microphone access denied"
Grant permissions manually:
1. Open System Settings
2. Go to Privacy & Security → Microphone
3. Enable for Terminal or your terminal app
4. Restart the service: `launchctl restart com.openclaw.voice-wake`

### No response to wake word
1. Check the service is running:
   ```bash
   launchctl list | grep voice-wake
   ```
2. Check logs:
   ```bash
   tail -f /Users/utlan1101/.openclaw/workspace/skills/voice-wake/voice-wake-stdout.log
   ```
3. Try increasing sensitivity in `config.yaml` (0.5 → 0.7)

### "pvporcupine" or other package errors
Reinstall dependencies:
```bash
cd /Users/utlan1101/.openclaw/workspace/skills/voice-wake
source venv/bin/activate
pip install --force-reinstall -r requirements.txt
```

## Next Steps

### Customize Configuration

Edit `config.yaml` to:
- Change wake word sensitivity
- Switch language (Norwegian ↔ English)
- Adjust audio settings
- Change Whisper model size

### Test Voice Commands

Try these commands after "Hey OpenClaw":
- "What's the weather?"
- "What time is it?"
- "Take a photo"
- "Search for Python tutorials"
- "Are you there?"

### View Logs

All voice interactions are logged:
```bash
tail -f /Users/utlan1101/.openclaw/workspace/voice-interactions.log
```

### Manual Control

```bash
# Stop service
launchctl stop com.openclaw.voice-wake

# Start service
launchctl start com.openclaw.voice-wake

# Run manually (for testing)
python3 scripts/wake_listener.py
```

## Advanced Usage

### Custom Wake Word

1. Go to https://console.picovoice.ai/
2. Create a custom wake word (e.g., "Hey Assistant")
3. Download the `.ppn` file
4. Update `config.yaml`:
   ```yaml
   wake_word: "/path/to/your-custom-word.ppn"
   ```
5. Restart service

### Different Language

For English instead of Norwegian, edit `config.yaml`:
```yaml
language: "en"
```

### Faster/Better Transcription

Change Whisper model in `config.yaml`:
```yaml
# Faster (less accurate):
whisper_model: "tiny"

# Better (slower):
whisper_model: "medium"
```

## Getting Help

- Check README.md for detailed documentation
- Review logs for error messages
- Run tests: `python3 test.py`
- Check SKILL.md for architecture details

## Uninstall

```bash
./uninstall.sh
```

## 🎉 Success!

You now have a working voice interaction system for OpenClaw!

Say "Hey OpenClaw" anytime to activate it. The system runs in the background, uses minimal resources, and starts automatically when you log in.

**Happy voice commanding! 🎤**
