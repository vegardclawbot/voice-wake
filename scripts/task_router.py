#!/usr/bin/env python3
"""
Task Router for Voice Wake system
Parses voice commands and routes them to appropriate OpenClaw functionality
"""

import subprocess
import json
import logging
import re
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class TaskRouter:
    def __init__(self, config):
        self.config = config
        self.openclaw_bin = config.get('openclaw_bin', 'openclaw')
        
        # Simple intent patterns (can be expanded with NLU later)
        self.intent_patterns = [
            # Information requests
            (r'\b(what|how|when|where|who|why)\b', 'question'),
            (r'\b(weather|temperature|forecast)\b', 'weather'),
            (r'\b(time|date|day)\b', 'time'),
            
            # Communication
            (r'\b(send|message|email|text)\b', 'send_message'),
            (r'\b(call|phone|dial)\b', 'call'),
            
            # Media & Camera
            (r'\b(take|capture|snap)\b.*(photo|picture|image)\b', 'take_photo'),
            (r'\b(record|video)\b', 'record_video'),
            (r'\b(play|music|song)\b', 'play_media'),
            
            # Control
            (r'\b(turn on|turn off|switch)\b', 'control_device'),
            (r'\b(set|create|add)\b.*(reminder|alarm|timer)\b', 'set_reminder'),
            
            # Search & Web
            (r'\b(search|find|look up|google)\b', 'search'),
            (r'\b(open|go to|navigate)\b.*(website|site|page)\b', 'open_url'),
            
            # System
            (r'\b(status|how are you|are you there)\b', 'status'),
            (r'\b(help|what can you do)\b', 'help'),
        ]
    
    def parse_intent(self, text: str) -> Tuple[str, Dict]:
        """
        Parse user intent from transcribed text
        
        Args:
            text: Transcribed voice command
            
        Returns:
            Tuple of (intent, params)
        """
        text_lower = text.lower()
        
        # Check patterns
        for pattern, intent in self.intent_patterns:
            if re.search(pattern, text_lower):
                logger.info(f"Detected intent: {intent}")
                return intent, {'text': text}
        
        # Default: treat as general query
        return 'general', {'text': text}
    
    def evaluate_capability(self, text: str) -> Dict:
        """
        Evaluate if a command can be executed BEFORE attempting it
        
        Args:
            text: Transcribed voice command
            
        Returns:
            Dict with 'can_execute', 'confirmation', 'intent', 'params'
        """
        intent, params = self.parse_intent(text)
        
        logger.info(f"Evaluating capability - Intent: {intent}, Text: '{text}'")
        
        # Define which intents are always available
        always_available = ['status', 'help', 'time', 'question', 'general']
        
        # Define intents that need capability checking
        needs_check = {
            'weather': self._check_weather_available,
            'send_message': self._check_messaging_available,
            'take_photo': self._check_camera_available,
            'search': self._check_search_available,
            'call': self._check_call_available,
            'record_video': self._check_camera_available,
            'play_media': self._check_media_available,
            'control_device': self._check_device_control_available,
            'set_reminder': self._check_reminder_available,
            'open_url': self._check_browser_available,
        }
        
        # Check if intent is available
        if intent in always_available:
            can_execute = True
            confirmation = "I can do that."
        elif intent in needs_check:
            can_execute, reason = needs_check[intent]()
            if can_execute:
                confirmation = "I can do that."
            else:
                confirmation = f"I cannot do that because {reason}."
        else:
            # Unknown intent, but we'll try anyway
            can_execute = True
            confirmation = "I'll try to help with that."
        
        return {
            'can_execute': can_execute,
            'confirmation': confirmation,
            'intent': intent,
            'params': params
        }
    
    def route_task(self, text: str) -> Dict:
        """
        Route voice command to appropriate handler
        
        Args:
            text: Transcribed voice command
            
        Returns:
            Dict with 'success', 'message', and optional 'data'
        """
        intent, params = self.parse_intent(text)
        
        logger.info(f"Routing task - Intent: {intent}, Text: '{text}'")
        
        # Route to appropriate handler
        handlers = {
            'question': self._handle_question,
            'weather': self._handle_weather,
            'time': self._handle_time,
            'send_message': self._handle_send_message,
            'take_photo': self._handle_take_photo,
            'search': self._handle_search,
            'status': self._handle_status,
            'help': self._handle_help,
            'general': self._handle_general,
        }
        
        handler = handlers.get(intent, self._handle_general)
        
        try:
            return handler(params)
        except Exception as e:
            logger.error(f"Handler error: {e}")
            return {
                'success': False,
                'message': f"Sorry, I encountered an error: {str(e)}"
            }
    
    # Capability check methods
    
    def _check_weather_available(self) -> Tuple[bool, str]:
        """Check if weather functionality is available"""
        # Try to check if openclaw weather command exists
        try:
            result = subprocess.run(
                [self.openclaw_bin, 'weather', '--help'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                return True, ""
            else:
                return False, "weather service is not configured"
        except:
            return False, "I don't have access to weather information"
    
    def _check_messaging_available(self) -> Tuple[bool, str]:
        """Check if messaging is available"""
        # Messaging not yet implemented
        return False, "messaging is not yet implemented"
    
    def _check_camera_available(self) -> Tuple[bool, str]:
        """Check if camera is available"""
        try:
            result = subprocess.run(
                [self.openclaw_bin, 'camera', '--help'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                return True, ""
            else:
                return False, "I don't have access to a camera right now"
        except:
            return False, "camera is not available"
    
    def _check_search_available(self) -> Tuple[bool, str]:
        """Check if search is available"""
        # Search should generally be available
        return True, ""
    
    def _check_call_available(self) -> Tuple[bool, str]:
        """Check if calling is available"""
        return False, "calling is not yet implemented"
    
    def _check_media_available(self) -> Tuple[bool, str]:
        """Check if media playback is available"""
        return False, "media playback is not yet implemented"
    
    def _check_device_control_available(self) -> Tuple[bool, str]:
        """Check if device control is available"""
        return False, "device control is not yet implemented"
    
    def _check_reminder_available(self) -> Tuple[bool, str]:
        """Check if reminders are available"""
        return False, "reminders are not yet implemented"
    
    def _check_browser_available(self) -> Tuple[bool, str]:
        """Check if browser control is available"""
        try:
            result = subprocess.run(
                [self.openclaw_bin, 'browser', '--help'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                return True, ""
            else:
                return False, "browser control is not available"
        except:
            return False, "browser control is not available"
    
    def _execute_openclaw_command(self, args: list, timeout: int = 30) -> Tuple[bool, str]:
        """
        Execute an OpenClaw CLI command
        
        Args:
            args: Command arguments (without 'openclaw' prefix)
            timeout: Timeout in seconds
            
        Returns:
            Tuple of (success, output)
        """
        try:
            result = subprocess.run(
                [self.openclaw_bin] + args,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            
            return success, output.strip()
            
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, str(e)
    
    # Handler methods
    
    def _handle_question(self, params: Dict) -> Dict:
        """Handle general questions"""
        # Send to OpenClaw agent for processing
        text = params['text']
        success, output = self._execute_openclaw_command(['ask', text], timeout=60)
        
        if success:
            return {
                'success': True,
                'message': output or "I found some information for you."
            }
        else:
            return {
                'success': False,
                'message': "Sorry, I couldn't answer that question."
            }
    
    def _handle_weather(self, params: Dict) -> Dict:
        """Handle weather requests"""
        # Try to get weather info
        success, output = self._execute_openclaw_command(['weather'])
        
        if success:
            return {
                'success': True,
                'message': f"Here's the weather: {output}"
            }
        else:
            return {
                'success': False,
                'message': "Sorry, I couldn't get the weather information."
            }
    
    def _handle_time(self, params: Dict) -> Dict:
        """Handle time/date requests"""
        success, output = self._execute_openclaw_command(['time'])
        
        if success:
            return {
                'success': True,
                'message': output
            }
        else:
            # Fallback to simple date command
            import datetime
            now = datetime.datetime.now()
            return {
                'success': True,
                'message': f"It's {now.strftime('%I:%M %p on %A, %B %d')}"
            }
    
    def _handle_send_message(self, params: Dict) -> Dict:
        """Handle message sending"""
        # This would require more complex parsing to extract recipient and message
        return {
            'success': False,
            'message': "Message sending from voice is not yet implemented. Please use the regular interface."
        }
    
    def _handle_take_photo(self, params: Dict) -> Dict:
        """Handle photo capture"""
        success, output = self._execute_openclaw_command(['camera', 'snap'])
        
        if success:
            return {
                'success': True,
                'message': "Photo taken successfully!"
            }
        else:
            return {
                'success': False,
                'message': "Sorry, I don't have access to a camera right now."
            }
    
    def _handle_search(self, params: Dict) -> Dict:
        """Handle web search"""
        text = params['text']
        # Extract search query
        query = re.sub(r'\b(search|find|look up|google|for)\b', '', text.lower()).strip()
        
        success, output = self._execute_openclaw_command(['search', query])
        
        if success:
            return {
                'success': True,
                'message': f"I found some results for {query}. Check your screen."
            }
        else:
            return {
                'success': False,
                'message': "Sorry, I couldn't perform that search."
            }
    
    def _handle_status(self, params: Dict) -> Dict:
        """Handle status check"""
        return {
            'success': True,
            'message': "Voice wake system is active and listening!"
        }
    
    def _handle_help(self, params: Dict) -> Dict:
        """Handle help request"""
        return {
            'success': True,
            'message': "You can ask me questions, check the weather, send messages, take photos, search the web, and more. Just start with 'Hey OpenClaw' and tell me what you need!"
        }
    
    def _handle_general(self, params: Dict) -> Dict:
        """Handle general/unknown commands"""
        text = params['text']
        
        # Send to OpenClaw agent for general processing
        success, output = self._execute_openclaw_command(['ask', text], timeout=60)
        
        if success and output:
            return {
                'success': True,
                'message': output
            }
        else:
            return {
                'success': False,
                'message': "I'm not sure how to help with that. Can you rephrase?"
            }


def main():
    """Test task router"""
    logging.basicConfig(level=logging.INFO)
    
    config = {'openclaw_bin': 'openclaw'}
    router = TaskRouter(config)
    
    test_commands = [
        "What's the weather?",
        "Send a message to John",
        "Take a photo",
        "What time is it?",
        "Search for Python tutorials",
    ]
    
    for cmd in test_commands:
        print(f"\nCommand: {cmd}")
        result = router.route_task(cmd)
        print(f"Result: {result}")


if __name__ == '__main__':
    main()
