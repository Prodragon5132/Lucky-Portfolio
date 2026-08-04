import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))

from tts_synthesizer import TTSSynthesizer
from stt_engine import WhisperSTT

# Initialize TTS
tts = TTSSynthesizer()
# Generate a test audio file
test_text = "Hello, this is a test of the speech to text system."
tts.synthesize_to_file(test_text, "test_input.wav")

# Initialize STT
stt_model_path = os.path.join(os.path.dirname(__file__), 'stt_engine', 'whisper.cpp', 'models', 'ggml-small.en.bin')
stt = WhisperSTT(model_path=stt_model_path)

# Transcribe the audio
result = stt.transcribe("test_input.wav")
print(f"Transcription: {result}")

# Clean up
os.remove("test_input.wav")