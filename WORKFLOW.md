# Voice Wake Workflow Documentation

## Overview

The Voice Wake system uses a **two-stage response workflow** that confirms capability before attempting execution. This provides better user experience by setting clear expectations and preventing confusion.

## Workflow Stages

### Stage 1: Listen & Understand
1. **Wake word detection** - Porcupine detects "Hey OpenClaw"
2. **Audio recording** - Captures user command until silence
3. **Speech-to-text** - Whisper transcribes audio to text
4. **Intent parsing** - Identifies the type of command

### Stage 2: Evaluate & Confirm
5. **Capability evaluation** - Checks if the task can be executed
6. **Confirmation response** - Speaks confirmation or rejection

### Stage 3: Execute & Report (if possible)
7. **Task execution** - Runs the command via OpenClaw
8. **Result response** - Speaks the outcome

## Flow Diagram

```
┌────────────────────────────────────────────────────────────┐
│  User: "Hey OpenClaw, [command]"                          │
└────────────────────────────────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────┐
        │  1. Wake Word Detection          │
        │     Porcupine listens            │
        └──────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────┐
        │  2. Audio Recording              │
        │     Until silence detected       │
        └──────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────┐
        │  3. Speech-to-Text               │
        │     Whisper transcription        │
        └──────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────┐
        │  4. Intent Parsing               │
        │     Pattern matching             │
        └──────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────┐
        │  5. Capability Evaluation        │
        │     Can we do this?              │
        └──────────────────────────────────┘
                           ↓
                   ┌───────┴───────┐
                   │               │
            YES    │               │    NO
                   ↓               ↓
    ┌──────────────────┐   ┌──────────────────┐
    │ "I can do that"  │   │ "I cannot do     │
    │                  │   │  that because..."│
    └──────────────────┘   └──────────────────┘
              ↓                      ↓
    ┌──────────────────┐         [STOP]
    │  6. Execute Task │
    │     OpenClaw CLI │
    └──────────────────┘
              ↓
    ┌──────────────────┐
    │  7. Report Result│
    │     TTS response │
    └──────────────────┘
              ↓
    ┌──────────────────┐
    │  Return to       │
    │  listening       │
    └──────────────────┘
```

## Examples

### Example 1: Successful Execution

**Command:** "Hey OpenClaw, what's the weather?"

1. Wake word detected ✓
2. Audio recorded: "what's the weather?"
3. Transcribed: "what's the weather?"
4. Intent: `weather`
5. Evaluation: Weather service available → `can_execute=True`
6. **Response 1:** "I can do that."
7. Execute: Query weather service
8. **Response 2:** "It's 15 degrees and cloudy in Oslo."
9. Return to listening

**User experience:**
- Immediate confirmation: "I can do that"
- Then result: "It's 15 degrees..."
- Total time: ~3 seconds

---

### Example 2: Feature Not Available

**Command:** "Hey OpenClaw, send a message to John"

1. Wake word detected ✓
2. Audio recorded: "send a message to John"
3. Transcribed: "send a message to John"
4. Intent: `send_message`
5. Evaluation: Messaging not implemented → `can_execute=False`
6. **Response:** "I cannot do that because messaging is not yet implemented."
7. ~~Execute~~ (skipped)
8. ~~Result~~ (skipped)
9. Return to listening

**User experience:**
- Clear explanation: Why it can't be done
- No wasted time attempting impossible task
- Total time: ~1 second

---

### Example 3: Conditional Availability

**Command:** "Hey OpenClaw, take a photo"

#### Scenario A: Camera available
1. Wake word detected ✓
2. Audio recorded: "take a photo"
3. Transcribed: "take a photo"
4. Intent: `take_photo`
5. Evaluation: Camera check → `can_execute=True`
6. **Response 1:** "I can do that."
7. Execute: Capture photo
8. **Response 2:** "Photo taken successfully!"

#### Scenario B: Camera not available
1. Wake word detected ✓
2. Audio recorded: "take a photo"
3. Transcribed: "take a photo"
4. Intent: `take_photo`
5. Evaluation: Camera check → `can_execute=False`
6. **Response:** "I cannot do that because I don't have access to a camera right now."
7. ~~Execute~~ (skipped)

---

## Capability Checks

### Always Available
These intents are always executable:
- `status` - System status check
- `help` - Help information
- `time` - Current time/date
- `question` - General questions (routes to AI)
- `general` - Catch-all for unknown commands

### Conditionally Available
These intents check availability before execution:
- `weather` - Checks if weather service is configured
- `take_photo` - Checks if camera is accessible
- `search` - Checks if search is available
- `open_url` - Checks if browser control is available

### Not Yet Implemented
These intents are explicitly unavailable:
- `send_message` - Messaging not implemented
- `call` - Calling not implemented
- `record_video` - Video recording not implemented
- `play_media` - Media playback not implemented
- `control_device` - Device control not implemented
- `set_reminder` - Reminders not implemented

## Implementation Details

### task_router.py

**New method:** `evaluate_capability(text: str) -> Dict`

Returns:
```python
{
    'can_execute': bool,        # Can this task be executed?
    'confirmation': str,         # Message to speak
    'intent': str,              # Detected intent type
    'params': dict              # Parsed parameters
}
```

**Capability check methods:**
- `_check_weather_available()` → Checks weather CLI
- `_check_camera_available()` → Checks camera CLI
- `_check_messaging_available()` → Returns False (not implemented)
- `_check_search_available()` → Returns True
- ... and more

### wake_listener.py

**Updated method:** `_process_command(audio_data, sample_rate)`

Flow:
1. Transcribe audio
2. Call `router.evaluate_capability(text)`
3. Speak confirmation message
4. If `can_execute`:
   - Call `router.route_task(text)`
   - Speak result message
5. Else:
   - Already explained why not possible
   - Skip execution

## Benefits

### User Experience
- **Clear expectations** - Users know immediately if something is possible
- **No confusion** - Explicit explanations for unavailable features
- **Faster feedback** - Confirmation comes before slow operations
- **Better trust** - Honest about capabilities

### Development
- **Easier debugging** - Capability checks are separated from execution
- **Extensible** - Easy to add new capability checks
- **Testable** - Can test capability evaluation independently
- **Maintainable** - Clear separation of concerns

### Resource Efficiency
- **No wasted execution** - Don't attempt impossible tasks
- **Faster rejection** - Capability checks are quick
- **Better logging** - Know why tasks failed before attempting

## Configuration

No configuration needed for the two-stage workflow. It's always enabled.

However, you can customize the confirmation messages by editing the capability check methods in `task_router.py`.

## Future Enhancements

### Possible Improvements
- **Contextual confirmations** - "I can send a message. Who should I send it to?"
- **Alternative suggestions** - "I cannot play music, but I can search for it online"
- **Confidence levels** - "I can try that, but I'm not sure if it will work"
- **Capability learning** - Remember what worked in the past
- **User preferences** - Skip confirmations for trusted commands

### Advanced Features
- **Multi-step commands** - "To do that, I need to... Should I proceed?"
- **Permission requests** - "This requires microphone access. Allow?"
- **Cost estimation** - "This will take about 30 seconds. Continue?"
- **Dependency checking** - "This needs X, which isn't available"

## Testing

### Test Capability Evaluation

```python
from scripts.task_router import TaskRouter

config = {'openclaw_bin': 'openclaw'}
router = TaskRouter(config)

# Test various commands
commands = [
    "what's the weather?",
    "send a message",
    "take a photo",
]

for cmd in commands:
    result = router.evaluate_capability(cmd)
    print(f"Command: {cmd}")
    print(f"Can execute: {result['can_execute']}")
    print(f"Confirmation: {result['confirmation']}")
    print()
```

### Manual Testing

```bash
# Start the system
python3 scripts/wake_listener.py

# Test commands:
# - "Hey OpenClaw, what's the weather?"     → Should confirm then execute
# - "Hey OpenClaw, send a message"          → Should reject with reason
# - "Hey OpenClaw, what time is it?"        → Should confirm then execute
# - "Hey OpenClaw, turn on the lights"      → Should reject with reason
```

## Troubleshooting

### Confirmation spoken but nothing happens
- Check logs: Was execution skipped?
- Verify the command was understood correctly
- Check if capability evaluation returned `can_execute=False`

### No confirmation spoken
- Check TTS is working: `python3 scripts/tts.py "test"`
- Verify audio output device
- Check logs for TTS errors

### Wrong capability evaluation
- Command might be parsed to wrong intent
- Add more specific patterns in `intent_patterns`
- Adjust capability check logic in relevant method

## Summary

The two-stage workflow is a key feature that makes the Voice Wake system user-friendly and predictable. By confirming capability before execution, we:

✅ Set clear expectations  
✅ Provide honest feedback  
✅ Prevent wasted operations  
✅ Build user trust  
✅ Enable better debugging  

This pattern should be maintained and extended as new features are added to the system.
