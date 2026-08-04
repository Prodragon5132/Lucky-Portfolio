import os
import sys
import time
import threading
import queue
import numpy as np
import pyaudio
import wave
import subprocess
from pathlib import Path
import json
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the project directories to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))

from stt_engine.stt_engine import WhisperSTT
from tts_engine.tts_synthesizer import TTSSynthesizer

# Configuration
STT_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'stt_engine', 'whisper.cpp', 'models', 'ggml-small.en.bin')
TTS_RATE = 150  # Words per minute
TTS_VOLUME = 0.9  # Volume level (0.0 to 1.0)
SAMPLE_RATE = 16000  # Whisper expects 16kHz
CHUNK_SIZE = 1024
CHANNELS = 1
FORMAT = pyaudio.paInt16
VAD_THRESHOLD = 500  # Adjust based on microphone and environment
SILENCE_LIMIT = 1.0  # Seconds of silence to consider end of utterance
MAX_RECORD_SECONDS = 10  # Maximum recording length to prevent infinite loops

# OpenRouter configuration
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "poolside/laguna-s-2.1:free"  # Using free Laguna S 2.1 model

def query_llm(prompt):
    """Query the LLM via OpenRouter API."""
    if not OPENROUTER_API_KEY:
        # Fallback to echo if no API key is provided
        return f"You said: {prompt}"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful AI assistant. Keep your responses concise and suitable for speech."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150
    }
    
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=10)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content'].strip()
    except Exception as e:
        print(f"Error querying LLM: {e}")
        return "Sorry, I encountered an error processing your request."

def record_until_silence(audio_stream, format, channels, rate, chunk, threshold, silence_limit, max_seconds):
    """Record audio from the microphone until silence is detected."""
    frames = []
    silent_chunks = 0
    speech_started = False
    
    stream = audio_stream.open(
        format=format,
        channels=channels,
        rate=rate,
        input=True,
        frames_per_buffer=chunk
    )
    
    max_chunks = int(rate / chunk * max_seconds)
    silent_chunk_limit = int(silence_limit * rate / chunk)
    
    try:
        for i in range(max_chunks):
            data = stream.read(chunk, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
            
            # Calculate RMS (Root Mean Square) for volume
            rms = np.sqrt(np.mean(np.square(audio_data, dtype=np.float64)))
            
            if rms > threshold:
                if not speech_started:
                    print("Speech detected, recording...")
                    speech_started = True
                frames.append(data)
                silent_chunks = 0
            else:
                if speech_started:
                    silent_chunks += 1
                    if silent_chunks > silent_chunk_limit:
                        print("Silence detected, stopping recording.")
                        break
                # else: still waiting for speech to start
    finally:
        stream.stop_stream()
        stream.close()
    
    if not frames:
        return None
    
    return b''.join(frames)

def save_wav_file(data, filename, channels, rate, sample_width):
    """Save audio data to a WAV file."""
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(rate)
        wf.writeframes(data)

def play_audio_file(filename, audio_stream):
    """Play a WAV file through the audio output."""
    wf = wave.open(filename, 'rb')
    
    stream = audio_stream.open(
        format=audio_stream.get_format_from_width(wf.getsampwidth()),
        channels=wf.getnchannels(),
        rate=wf.getframerate(),
        output=True
    )
    
    data = wf.readframes(CHUNK_SIZE)
    
    while len(data) > 0:
        stream.write(data)
        data = wf.readframes(CHUNK_SIZE)
    
    stream.stop_stream()
    stream.close()
    wf.close()

def main():
    print("Initializing AI Voice Agent...")
    
    # Check if STT model exists
    if not os.path.exists(STT_MODEL_PATH):
        print(f"Error: STT model not found at {STT_MODEL_PATH}")
        print("Please run the install.bat script to download the model.")
        return 1
    
    # Initialize components
    print("Loading STT model...")
    stt = WhisperSTT(model_path=STT_MODEL_PATH)
    
    print("Loading TTS model...")
    tts = TTSSynthesizer(rate=TTS_RATE, volume=TTS_VOLUME)
    
    # Initialize PyAudio
    audio = pyaudio.PyAudio()
    
    print("AI Voice Agent is ready. Speak into your microphone.")
    print("Press Ctrl+C to exit.")
    
    try:
        while True:
            # Record audio until silence is detected
            print("\nListening...")
            audio_data = record_until_silence(audio, FORMAT, CHANNELS, SAMPLE_RATE, CHUNK_SIZE, VAD_THRESHOLD, SILENCE_LIMIT, MAX_RECORD_SECONDS)
            
            if audio_data is None or len(audio_data) == 0:
                print("No speech detected, continuing to listen...")
                continue
            
            # Save audio to temporary WAV file for STT processing
            temp_wav = "temp_input.wav"
            save_wav_file(audio_data, temp_wav, CHANNELS, SAMPLE_RATE, pyaudio.get_sample_size(FORMAT))
            
            # Transcribe audio
            print("Transcribing...")
            try:
                transcript = stt.transcribe_from_file(temp_wav)
                print(f"You said: \"{transcript}\"")
            except Exception as e:
                print(f"Transcription error: {e}")
                os.remove(temp_wav) if os.path.exists(temp_wav) else None
                continue
            
            # Clean up temp file
            os.remove(temp_wav)
            
            if not transcript.strip():
                print("Empty transcription, continuing...")
                continue
            
            # Check for exit command
            if transcript.lower().strip() in ["exit", "quit", "stop", "goodbye"]:
                print("Goodbye!")
                break
            
            # Get response from LLM
            print("Getting response...")
            response = query_llm(transcript)
            print(f"Assistant: \"{response}\"")
            
            # Convert response to speech and play
            print("Generating speech...")
            try:
                # Synthesize to a temporary file
                tts_file = "temp_response.wav"
                print(f"  Synthesizing to {tts_file}...")
                tts.synthesize_to_file(response, tts_file)
                print(f"  Synthesis complete, file size: {os.path.getsize(tts_file)}")
                
                # Play the audio
                print("  Playing audio...")
                play_audio_file(tts_file, audio)
                print("  Playback complete")
                
                # Clean up
                os.remove(tts_file)
                print("  Cleanup done")
            except Exception as e:
                print(f"TTS playback error: {e}")
                import traceback
                traceback.print_exc()
                
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        audio.terminate()
        print("Goodbye!")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())