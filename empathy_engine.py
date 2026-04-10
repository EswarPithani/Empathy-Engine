"""
The Empathy Engine - Dynamic TTS with Emotion Detection
Challenge 1: Giving AI a Human Voice
Windows-Compatible Version
"""

import os
import re
import sys
import time
from enum import Enum
from typing import Dict, Tuple
from textblob import TextBlob
import pyttsx3
from gtts import gTTS
import tempfile
import subprocess
import platform

# Try to import pygame for audio playback, but don't fail if not available
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("Note: pygame not installed. Audio files will be saved but not auto-played.")

class Emotion(Enum):
    """Define the emotional categories"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"

class EmpathyEngine:
    """
    The Empathy Engine: Analyzes text emotion and modulates voice parameters
    to deliver emotionally resonant speech output.
    """
    
    def __init__(self, engine_type="gtts"):
        """
        Initialize the Empathy Engine
        
        Args:
            engine_type: 'pyttsx3' for offline or 'gtts' for better quality
        """
        self.engine_type = engine_type
        
        # Define emotion-to-voice parameter mappings
        self.emotion_configs = {
            Emotion.POSITIVE: {
                "rate": 180,      # Faster speech (default ~150)
                "pitch": 120,     # Higher pitch (default 100)
                "volume": 1.0,    # Full volume
                "description": "Enthusiastic, faster, higher-pitched"
            },
            Emotion.NEGATIVE: {
                "rate": 120,      # Slower speech
                "pitch": 80,      # Lower pitch
                "volume": 0.8,    # Slightly quieter
                "description": "Calm, slower, lower-pitched for comfort"
            },
            Emotion.NEUTRAL: {
                "rate": 150,      # Default speed
                "pitch": 100,     # Default pitch
                "volume": 0.9,    # Normal volume
                "description": "Balanced, natural delivery"
            }
        }
        
        # Initialize pyttsx3 engine for offline use
        if engine_type == "pyttsx3":
            try:
                self.engine = pyttsx3.init()
                # Get available voices
                voices = self.engine.getProperty('voices')
                if voices:
                    # Try to use a female voice if available
                    for voice in voices:
                        if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                            self.engine.setProperty('voice', voice.id)
                            break
                    else:
                        self.engine.setProperty('voice', voices[0].id)
            except Exception as e:
                print(f"Warning: Could not initialize pyttsx3: {e}")
                self.engine = None
    
    def detect_emotion(self, text: str) -> Tuple[Emotion, float]:
        """
        Detect the emotion in the input text using TextBlob sentiment analysis
        
        Args:
            text: Input text string
            
        Returns:
            Tuple of (Emotion, confidence_score)
        """
        # Analyze sentiment
        blob = TextBlob(text)
        sentiment_polarity = blob.sentiment.polarity  # Range: -1 (negative) to 1 (positive)
        
        # Classify into three emotions with intensity
        if sentiment_polarity > 0.3:
            emotion = Emotion.POSITIVE
            # Confidence based on how positive it is (0.3 to 1.0 range)
            confidence = min((sentiment_polarity - 0.3) / 0.7, 1.0)
        elif sentiment_polarity < -0.2:
            emotion = Emotion.NEGATIVE
            # Confidence based on how negative it is (-0.2 to -1.0 range)
            confidence = min((abs(sentiment_polarity) - 0.2) / 0.8, 1.0)
        else:
            emotion = Emotion.NEUTRAL
            # Confidence based on how close to zero it is
            confidence = 1.0 - (abs(sentiment_polarity) / 0.5)
        
        return emotion, max(0.1, confidence)  # Minimum 10% confidence
    
    def get_voice_parameters(self, emotion: Emotion, confidence: float) -> Dict:
        """
        Get the voice parameters for a given emotion with intensity scaling
        
        Args:
            emotion: Detected emotion
            confidence: Confidence score (0-1) of the emotion detection
            
        Returns:
            Dictionary of voice parameters
        """
        base_config = self.emotion_configs[emotion]
        
        # Apply intensity scaling based on confidence
        if emotion == Emotion.POSITIVE:
            # Higher confidence = faster rate and higher pitch
            adjusted_rate = base_config["rate"] + (confidence * 40)
            adjusted_pitch = base_config["pitch"] + (confidence * 30)
        elif emotion == Emotion.NEGATIVE:
            # Higher confidence = slower rate and lower pitch
            adjusted_rate = base_config["rate"] - (confidence * 30)
            adjusted_pitch = base_config["pitch"] - (confidence * 25)
        else:
            # Neutral remains mostly unchanged
            adjusted_rate = base_config["rate"]
            adjusted_pitch = base_config["pitch"]
        
        # Ensure values are within reasonable ranges
        adjusted_rate = max(80, min(300, adjusted_rate))
        adjusted_pitch = max(50, min(200, adjusted_pitch))
        
        return {
            "rate": int(adjusted_rate),
            "pitch": int(adjusted_pitch),
            "volume": base_config["volume"]
        }
    
    def speak_with_pyttsx3(self, text: str, emotion: Emotion, params: Dict, output_file: str = None):
        """
        Generate speech using pyttsx3 (offline engine)
        """
        if self.engine is None:
            print("  ❌ pyttsx3 engine not available")
            return None
            
        print(f"  🎤 Generating speech with pyttsx3...")
        print(f"  📊 Settings - Rate: {params['rate']}, Volume: {params['volume']}")
        
        try:
            # Set voice properties
            self.engine.setProperty('rate', params['rate'])
            self.engine.setProperty('volume', params['volume'])
            
            # Speak
            self.engine.say(text)
            self.engine.runAndWait()
            
            print(f"  ✅ Speech played successfully")
            return "live_playback"
            
        except Exception as e:
            print(f"  ❌ Error with pyttsx3: {e}")
            return None
    
    def speak_with_gtts(self, text: str, emotion: Emotion, params: Dict, output_file: str):
        """
        Generate speech using gTTS (Google TTS, better quality)
        """
        print(f"  🎤 Generating speech with gTTS...")
        print(f"  📊 Emotion-based speed: {'Fast' if params['rate'] > 160 else 'Slow' if params['rate'] < 130 else 'Normal'}")
        
        try:
            # Adjust text based on emotion for better delivery
            emotional_text = self._enhance_text_for_emotion(text, emotion)
            
            # For gTTS, we use the 'slow' parameter to approximate rate changes
            use_slow = params['rate'] < 130
            
            # Generate speech
            tts = gTTS(text=emotional_text, lang='en', slow=use_slow)
            
            # Save to file
            tts.save(output_file)
            print(f"  💾 Audio saved to: {output_file}")
            
            # Play the audio
            self._play_audio(output_file)
            
            return output_file
            
        except Exception as e:
            print(f"  ❌ Error with gTTS: {e}")
            print(f"  💡 Tip: Check your internet connection")
            return None
    
    def _enhance_text_for_emotion(self, text: str, emotion: Emotion) -> str:
        """
        Enhance text with emotional markers for better TTS output
        """
        if emotion == Emotion.POSITIVE:
            # Add enthusiasm markers
            if not text.startswith(("Great", "Wonderful", "Awesome", "Excellent")):
                return f"Great! {text}"
        elif emotion == Emotion.NEGATIVE:
            # Add empathetic markers
            if not text.startswith(("I understand", "I see")):
                return f"I understand. {text}"
        return text
    
    def _play_audio(self, file_path: str):
        """
        Play audio file using platform-appropriate method
        """
        if not os.path.exists(file_path):
            print(f"  ⚠️ Audio file not found: {file_path}")
            return
        
        system = platform.system()
        
        try:
            if PYGAME_AVAILABLE:
                # Try pygame first
                pygame.mixer.init()
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.play()
                print("  🔊 Playing audio...")
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                pygame.mixer.quit()
            elif system == "Windows":
                # Windows default player
                os.startfile(file_path)
                print(f"  🔊 Opening with default player: {file_path}")
            elif system == "Darwin":  # macOS
                subprocess.run(["afplay", file_path])
            elif system == "Linux":
                subprocess.run(["xdg-open", file_path])
            else:
                print(f"  ℹ️ Audio saved to: {file_path}")
                print(f"  📁 Please play the file manually")
        except Exception as e:
            print(f"  ℹ️ Audio saved to: {file_path}")
            print(f"  📁 Please play the file manually (auto-play failed: {e})")
    
    def process_text(self, text: str, output_file: str = None, verbose: bool = True):
        """
        Main processing pipeline: Detect emotion, modulate voice, generate audio
        
        Args:
            text: Input text to process
            output_file: Path to save output audio file
            verbose: Print detailed information
            
        Returns:
            Dictionary with results
        """
        # Generate output filename if not provided
        if output_file is None:
            timestamp = int(time.time())
            output_file = f"empathy_output_{timestamp}.mp3"
        
        if verbose:
            print("\n" + "="*60)
            print("🎙️  EMPATHY ENGINE - Processing Request")
            print("="*60)
            print(f"📝 Input Text: \"{text[:100]}{'...' if len(text) > 100 else ''}\"")
        
        # Step 1: Detect emotion
        emotion, confidence = self.detect_emotion(text)
        
        if verbose:
            print(f"\n🎭 Emotion Analysis:")
            print(f"   - Detected: {emotion.value.upper()}")
            print(f"   - Confidence: {confidence:.2%}")
            print(f"   - Style: {self.emotion_configs[emotion]['description']}")
        
        # Step 2: Get voice parameters
        params = self.get_voice_parameters(emotion, confidence)
        
        if verbose:
            print(f"\n⚙️ Voice Modulation Settings:")
            print(f"   - Speech Rate: {params['rate']} wpm (default: 150)")
            print(f"   - Pitch Level: {params['pitch']} (default: 100)")
            print(f"   - Volume: {params['volume']:.1f}")
            print(f"   - Modulation: {self._get_modulation_description(emotion, confidence)}")
        
        # Step 3: Generate speech
        if verbose:
            print(f"\n🔊 Generating Audio Output...")
        
        if self.engine_type == "pyttsx3":
            audio_result = self.speak_with_pyttsx3(text, emotion, params, output_file)
        else:
            audio_result = self.speak_with_gtts(text, emotion, params, output_file)
        
        result = {
            "emotion": emotion.value,
            "confidence": confidence,
            "parameters": params,
            "audio_file": audio_result,
            "text": text
        }
        
        if verbose:
            if audio_result:
                print(f"\n✅ Processing Complete!")
            else:
                print(f"\n❌ Processing Failed!")
            print("="*60 + "\n")
        
        return result
    
    def _get_modulation_description(self, emotion: Emotion, confidence: float) -> str:
        """Generate a human-readable description of the modulation"""
        if emotion == Emotion.POSITIVE:
            if confidence > 0.7:
                return "Highly enthusiastic - very fast and upbeat"
            elif confidence > 0.4:
                return "Moderately enthusiastic - faster and brighter"
            else:
                return "Slightly positive - a bit more energetic"
        elif emotion == Emotion.NEGATIVE:
            if confidence > 0.7:
                return "Highly empathetic - very slow and gentle"
            elif confidence > 0.4:
                return "Moderately concerned - slower and softer"
            else:
                return "Slightly concerned - a bit more measured"
        else:
            return "Neutral - natural conversational pace"


def run_cli_demo():
    """Run an interactive command-line demo"""
    print("\n" + "🎯"*30)
    print("THE EMPATHY ENGINE - Interactive Demo")
    print("🎯"*30)
    print("\nThis engine analyzes the emotion in your text")
    print("and adjusts voice parameters for emotional resonance.\n")
    
    # Choose engine
    print("Choose TTS Engine:")
    print("1. gTTS (Better quality, requires internet) [Recommended]")
    print("2. pyttsx3 (Offline, lower quality)")
    
    choice = input("\nEnter choice (1 or 2, default=1): ").strip()
    engine_type = "gtts" if choice != "2" else "pyttsx3"
    
    # Initialize engine
    engine = EmpathyEngine(engine_type=engine_type)
    
    while True:
        print("\n" + "-"*40)
        text = input("💬 Enter your text (or 'quit' to exit): ")
        
        if text.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thank you for using the Empathy Engine!")
            break
        
        if not text.strip():
            print("⚠️ Please enter some text.")
            continue
        
        # Process the text
        try:
            result = engine.process_text(text, verbose=True)
            
            if result['audio_file']:
                print(f"\n📊 Summary:")
                print(f"   Text: \"{result['text']}\"")
                print(f"   Emotion: {result['emotion'].upper()} ({result['confidence']:.1%})")
                print(f"   Audio: {result['audio_file']}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            print("   Check your internet connection for gTTS")


def run_test_cases():
    """Run predefined test cases to demonstrate functionality"""
    
    print("\n" + "🧪"*25)
    print("RUNNING TEST CASES")
    print("🧪"*25)
    
    # Choose engine
    print("\nChoose TTS Engine:")
    print("1. gTTS (Better quality) [Recommended]")
    print("2. pyttsx3 (Offline)")
    
    choice = input("\nEnter choice (1 or 2, default=1): ").strip()
    engine_type = "gtts" if choice != "2" else "pyttsx3"
    
    engine = EmpathyEngine(engine_type=engine_type)
    
    test_cases = [
        ("This is absolutely wonderful! I'm so happy today!", "Strong Positive"),
        ("I love this product! Best purchase ever!", "Positive"),
        ("That's pretty good, I like it.", "Mild Positive"),
        ("I'm really frustrated and angry about this situation.", "Strong Negative"),
        ("This is terrible. Everything went wrong.", "Negative"),
        ("I'm a bit disappointed with the service.", "Mild Negative"),
        ("The weather is okay. I'll go to the store later.", "Neutral"),
        ("My name is John and I work in IT.", "Neutral"),
    ]
    
    print("\n" + "="*60)
    
    for i, (text, expected) in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {expected}")
        print(f"   Text: \"{text}\"")
        
        output_file = f"test_case_{i}_{int(time.time())}.mp3"
        result = engine.process_text(text, output_file, verbose=True)
        
        if i < len(test_cases):
            print("\n⏸️  Press Enter to continue to next test...")
            input()
    
    print("\n✅ All test cases completed!")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("🤖 THE EMPATHY ENGINE - Giving AI a Human Voice")
    print("="*60)
    
    # Check if text provided as command line argument
    if len(sys.argv) > 1:
        # Command line mode: process single text
        text = " ".join(sys.argv[1:])
        engine = EmpathyEngine(engine_type="gtts")
        output_file = f"empathy_output_{int(time.time())}.mp3"
        result = engine.process_text(text, output_file, verbose=True)
        if result['audio_file']:
            print(f"\n✅ Audio saved to: {result['audio_file']}")
        return
    
    # Interactive mode
    while True:
        print("\n📋 Main Menu:")
        print("1. Interactive Demo (enter your own text)")
        print("2. Run Test Cases (demonstrate emotions)")
        print("3. Exit")
        
        choice = input("\nEnter choice (1, 2, or 3): ").strip()
        
        if choice == "1":
            run_cli_demo()
        elif choice == "2":
            run_test_cases()
        elif choice == "3":
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()