# The Empathy Engine - Giving AI a Human Voice

## Project Description

The Empathy Engine is a text-to-speech (TTS) service that dynamically modulates vocal characteristics based on the detected emotion in the input text. Unlike standard TTS systems that produce monotonic, robotic output, this engine analyzes text sentiment and adjusts voice parameters (rate, pitch, volume) to deliver emotionally resonant speech.

### Core Features Implemented

✅ **Text Input**: Accepts string input via CLI or interactive mode  
✅ **Emotion Detection**: Classifies into Positive, Negative, or Neutral using TextBlob  
✅ **Vocal Parameter Modulation**: Adjusts rate, pitch, and volume based on emotion  
✅ **Emotion-to-Voice Mapping**: Clear logic mapping emotions to parameters  
✅ **Audio Output**: Generates playable MP3 files  
✅ **Intensity Scaling**: Adjusts modulation strength based on emotion intensity

### How It Works

Input Text → Sentiment Analysis → Emotion Detection → Parameter Modulation → Speech Generation → Audio Output

1. **Text Input**: User provides a string of text via command line or interactive mode
2. **Sentiment Analysis**: TextBlob analyzes the text for polarity (-1 to 1)
3. **Emotion Classification**: Based on polarity score:
   - > 0.3 → Positive (Happy, Excited, Enthusiastic)
   - < -0.2 → Negative (Frustrated, Angry, Sad)
   - Otherwise → Neutral (Balanced, Informational)
4. **Parameter Modulation**: Maps emotion to voice parameters:
   - **Positive**: Faster rate (180-210 wpm), higher pitch (120-140), full volume
   - **Negative**: Slower rate (100-120 wpm), lower pitch (65-80), reduced volume
   - **Neutral**: Default rate (150 wpm), default pitch (100), normal volume
5. **Intensity Scaling**: Stronger emotions cause more extreme parameter changes
6. **Speech Generation**: Converts text+parameters to audio using gTTS or pyttsx3

## Technical Architecture

### Emotion Detection Logic

| Sentiment Score | Emotion  | Confidence Calculation   |
| --------------- | -------- | ------------------------ |
| > 0.3           | POSITIVE | (score - 0.3) / 0.7      |
| < -0.2          | NEGATIVE | (abs(score) - 0.2) / 0.8 |
| -0.2 to 0.3     | NEUTRAL  | 1.0 - (abs(score) / 0.5) |

### Voice Parameter Mapping

| Parameter  | Positive | Negative | Neutral | Range   |
| ---------- | -------- | -------- | ------- | ------- |
| Rate (wpm) | 180-210  | 100-120  | 150     | 80-300  |
| Pitch      | 120-140  | 65-80    | 100     | 50-200  |
| Volume     | 1.0      | 0.8      | 0.9     | 0.0-1.0 |

### Intensity Scaling Formula

**For Positive Emotion:**

- Rate = 180 + (confidence × 40)
- Pitch = 120 + (confidence × 30)

**For Negative Emotion:**

- Rate = 120 - (confidence × 30)
- Pitch = 80 - (confidence × 25)

## Setup Instructions

### System Requirements

- **Operating System**: Windows 11
- **Python Version**: 3.7 or higher
- **Internet Connection**: Required for gTTS (recommended)
- **Disk Space**: ~50MB for packages and audio files

### Installation

#### Step 1: Install Python

Download and install Python 3.7+ from [python.org](https://python.org)

#### Step 2: Clone or Create Project

```bash
mkdir empathy-engine
cd empathy-engine
```

#### Install Dependencies

- pip install textblob pyttsx3 gtts pydub pygame
- python -m textblob.download_corpora

## Usage Guide

# Process a single text and generate audio

- python empathy_engine.py "This is absolutely wonderful news!"

# With negative emotion

- python empathy_engine.py "I'm really frustrated with this problem"

# With neutral text

- python empathy_engine.py "The meeting is scheduled for 3 PM"

## Interactive Mode

- python empathy_engine.py
