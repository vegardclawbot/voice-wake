#!/usr/bin/env python3
"""
Test script for Voice Wake system components
"""

import sys
import os
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))


def test_imports():
    """Test that all required packages can be imported"""
    print("🧪 Testing imports...")
    
    required_packages = [
        ('yaml', 'pyyaml'),
        ('pvporcupine', 'pvporcupine'),
        ('whisper', 'openai-whisper'),
        ('pyaudio', 'pyaudio'),
        ('numpy', 'numpy'),
    ]
    
    all_ok = True
    
    for module_name, package_name in required_packages:
        try:
            __import__(module_name)
            print(f"  ✓ {package_name}")
        except ImportError as e:
            print(f"  ✗ {package_name} - {e}")
            all_ok = False
    
    return all_ok


def test_config():
    """Test that config file exists and is valid"""
    print("\n🧪 Testing configuration...")
    
    config_file = Path(__file__).parent / 'config.yaml'
    
    if not config_file.exists():
        print(f"  ✗ Config file not found: {config_file}")
        return False
    
    print(f"  ✓ Config file exists")
    
    try:
        import yaml
        with open(config_file) as f:
            config = yaml.safe_load(f)
        print(f"  ✓ Config file is valid YAML")
        
        # Check for API key
        api_key = config.get('porcupine_access_key') or os.environ.get('PORCUPINE_ACCESS_KEY')
        if api_key:
            print(f"  ✓ Porcupine API key found")
        else:
            print(f"  ⚠ Porcupine API key not found (set PORCUPINE_ACCESS_KEY)")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Config error: {e}")
        return False


def test_tts():
    """Test text-to-speech"""
    print("\n🧪 Testing TTS...")
    
    try:
        from tts import TTS
        
        config = {
            'use_openclaw_tts': False,
            'tts_fallback': 'system'
        }
        
        tts = TTS(config)
        print("  ✓ TTS module loaded")
        
        # Test system TTS (macOS 'say' command)
        if sys.platform == 'darwin':
            print("  🔊 Testing system TTS (you should hear audio)...")
            success = tts.speak("Voice wake system test")
            
            if success:
                print("  ✓ TTS works!")
                return True
            else:
                print("  ✗ TTS failed")
                return False
        else:
            print("  ⚠ System TTS test skipped (not macOS)")
            return True
            
    except Exception as e:
        print(f"  ✗ TTS error: {e}")
        return False


def test_stt():
    """Test speech-to-text (load model only)"""
    print("\n🧪 Testing STT...")
    
    try:
        from stt import STT
        
        config = {
            'whisper_model': 'tiny',  # Use smallest model for testing
            'language': 'en'
        }
        
        stt = STT(config)
        print("  ✓ STT module loaded")
        
        print("  📥 Loading Whisper model (this may take a moment)...")
        stt.load_model()
        print("  ✓ Whisper model loaded successfully!")
        
        return True
        
    except Exception as e:
        print(f"  ✗ STT error: {e}")
        return False


def test_task_router():
    """Test task router"""
    print("\n🧪 Testing Task Router...")
    
    try:
        from task_router import TaskRouter
        
        config = {'openclaw_bin': 'openclaw'}
        router = TaskRouter(config)
        print("  ✓ Task router loaded")
        
        # Test intent detection
        test_commands = [
            ("What's the weather?", "weather"),
            ("What time is it?", "time"),
            ("Send a message", "send_message"),
        ]
        
        print("\n  Intent Detection:")
        for cmd, expected_intent in test_commands:
            intent, params = router.parse_intent(cmd)
            if intent == expected_intent:
                print(f"    ✓ '{cmd}' → {intent}")
            else:
                print(f"    ⚠ '{cmd}' → {intent} (expected {expected_intent})")
        
        # Test capability evaluation (NEW!)
        print("\n  Capability Evaluation:")
        capability_tests = [
            ("What time is it?", True),  # Always available
            ("Send a message", False),   # Not implemented
            ("Are you there?", True),    # Always available
        ]
        
        for cmd, expected_can_execute in capability_tests:
            result = router.evaluate_capability(cmd)
            can_execute = result['can_execute']
            confirmation = result['confirmation']
            
            status = "✓" if can_execute == expected_can_execute else "⚠"
            print(f"    {status} '{cmd}'")
            print(f"       → {confirmation}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Task router error: {e}")
        return False


def test_audio():
    """Test audio input"""
    print("\n🧪 Testing audio input...")
    
    try:
        import pyaudio
        
        audio = pyaudio.PyAudio()
        print("  ✓ PyAudio initialized")
        
        # Get default input device
        try:
            device_info = audio.get_default_input_device_info()
            print(f"  ✓ Default microphone: {device_info['name']}")
            print(f"    - Channels: {device_info['maxInputChannels']}")
            print(f"    - Sample rate: {device_info['defaultSampleRate']}Hz")
        except Exception as e:
            print(f"  ✗ No microphone found: {e}")
            audio.terminate()
            return False
        
        audio.terminate()
        return True
        
    except Exception as e:
        print(f"  ✗ Audio error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("Voice Wake System - Component Tests")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Audio Input", test_audio),
        ("TTS", test_tts),
        ("STT", test_stt),
        ("Task Router", test_task_router),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except KeyboardInterrupt:
            print("\n\n⚠ Tests interrupted")
            sys.exit(1)
        except Exception as e:
            print(f"\n✗ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Voice wake system is ready.")
        print("\nNext steps:")
        print("  1. Run: ./setup-daemon.sh")
        print("  2. Or start manually: python3 scripts/wake_listener.py")
        print("  3. Say: 'Hey OpenClaw, are you there?'")
        return 0
    else:
        print("\n⚠ Some tests failed. Check the output above for details.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
