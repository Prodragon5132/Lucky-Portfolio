import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))

from stt_engine.stt_engine import WhisperSTT
from tts_engine.tts_synthesizer import TTSSynthesizer

print("Testing TTS:")
tts = TTSSynthesizer()
tts.synthesize_to_file("Hello, this is a test of the speech to text system.", "test_tts_output.wav")
print("Saved TTS output to test_tts_output.wav")

print("\nTesting STT:")
stt = WhisperSTT()
transcription = stt.transcribe_from_file("test_tts_output.wav")
print(f"Transcription: '{transcription}'")

# Clean up
try:
    os.remove("test_tts_output.wav")
    print("Cleaned up test file")
except:
    pass