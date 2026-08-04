import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))

from stt_engine.stt_engine import WhisperSTT
from tts_engine.tts_synthesizer import TTSSynthesizer

def test_tts():
    print("Testing TTS...")
    tts = TTSSynthesizer(rate=150, volume=0.9)
    tts.synthesize_to_file("Hello, this is a test of the text to speech system.", "test_tts_output.wav")
    if os.path.exists("test_tts_output.wav"):
        size = os.path.getsize("test_tts_output.wav")
        print(f"✓ TTS successful. File size: {size} bytes")
        return True
    else:
        print("✗ TTS failed: Output file not created")
        return False

def test_stt():
    print("\nTesting STT...")
    # Use the TTS output as input for STT
    if not os.path.exists("test_tts_output.wav"):
        print("✗ STT test skipped: TTS output file not found")
        return False
    
    try:
        stt = WhisperSTT(model_path=os.path.join("stt_engine", "whisper.cpp", "models", "ggml-small.en.bin"))
        result = stt.transcribe_from_file("test_tts_output.wav")
        print(f"✓ STTP result: '{result}'")
        
        # Clean up
        if os.path.exists("test_tts_output.wav"):
            os.remove("test_tts_output.wav")
        
        return True
    except Exception as e:
        print(f"✗ STT failed: {e}")
        return False

def main():
    print("=== AI Voice Agent Component Test ===")
    
    tts_ok = test_tts()
    stt_ok = test_stt() if tts_ok else False
    
    print("\n=== Summary ===")
    print(f"TTS: {'PASS' if tts_ok else 'FAIL'}")
    print(f"STT: {'PASS' if stt_ok else 'FAIL'}")
    
    if tts_ok and stt_ok:
        print("\n✓ All core components are working!")
        return 0
    else:
        print("\n✗ Some components failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())