# Changelog

All notable changes to the Voice Wake system will be documented in this file.

## [1.0.0] - 2026-02-06

### Added
- Initial release of Voice Wake system
- Wake word detection using Porcupine
- Speech-to-text using OpenAI Whisper
- **Two-stage response workflow**: Confirms capability before executing
- Task routing with intent parsing
- Capability evaluation for each command type
- Text-to-speech with OpenClaw TTS integration
- Background daemon service with auto-start
- macOS launchd integration
- Configuration via YAML file
- Comprehensive logging
- Test suite for components
- Setup and uninstall scripts
- Support for Norwegian and English
- Low resource usage (<2% CPU idle)
- Offline operation capability

### Workflow Improvement
- **Confirm-before-execute pattern**: System now responds with "I can do that" or "I cannot do that because..." BEFORE attempting execution
- Prevents confusion and sets clear expectations
- Provides immediate feedback on capability

### Features
- **Wake Word Detection**: "Hey OpenClaw" or custom wake words
- **Voice Commands**: Natural language processing
- **Task Execution**: Direct OpenClaw integration
- **Voice Responses**: Natural TTS feedback
- **Auto-start**: Run on login
- **Logging**: All interactions logged locally

### Supported Commands
- Questions (weather, time, general queries)
- Search requests
- Status checks
- Camera operations (if available)
- System queries

### Technical Details
- Porcupine 3.0.2 for wake word
- Whisper base model (configurable)
- PyAudio for audio capture
- WebRTC VAD for silence detection
- Lazy model loading for fast startup
- Graceful error handling
- Signal handling (SIGINT, SIGTERM)

### Known Limitations
- macOS only (for launchd and 'say' command)
- Requires microphone permissions
- Porcupine API key needed (free tier available)
- Message sending not yet implemented
- No contextual follow-ups yet

### Future Improvements
- [ ] Cross-platform support (Linux, Windows)
- [ ] Contextual conversations
- [ ] Custom voice profiles
- [ ] Advanced noise cancellation
- [ ] Web dashboard
- [ ] Confirmation for sensitive commands
- [ ] Multi-wake word support
- [ ] Voice activity detection improvements
