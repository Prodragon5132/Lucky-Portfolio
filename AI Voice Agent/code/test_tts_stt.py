import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))

from stt_engine.stt_engine import WhisperSTT
from tts_engine.tts_synthesizer import TTSSynthesizer

def test_tts_stt():
    print("Testing TTS and STT...")
    # Initialize TTS
    tts = TTSSynthesizer(model_name="tts_models/en/ljspeech/tacotron2-DDC")
    # Synthesize some text
    text = "Hello, this is a test of the text to speech system."
    print(f"Synthesizing: {text}")
    audio = tts.synthesize(text)
    # Save to file for inspection
    tts.synthesize_to_file(text, "test_output.wav")
    print("Saved to test_output.wav")
    
    # Initialize STT
    stt_model_path = os.path.join(os.path.dirname(__file__), 'stt_engine', 'whisper.cpp', 'models', 'ggml-small.en.bin')
    stt = WhisperSTT(model_path=stt_model_path)
    # Transcribe the generated audio
    print("Transcribing generated audio...")
    result = stt.transcribe("test_output.wav")
    print(f"Transcription: {result}")
    
    # Clean up
    if os.path.exists("test_output.wav"):
        os.remove("test_output.wav")

if __name__ == "__main__":
    test_tts_stt()