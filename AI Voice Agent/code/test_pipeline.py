import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tts_engine'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'stt_engine'))

from tts_synthesizer import TTSSynthesizer
from stt_engine import WhisperSTT

def test_tts_stt_pipeline():
    print("Initializing TTS...")
    tts = TTSSynthesizer()
    
    test_text = "Hello, this is a test of the speech to text system."
    print(f"Synthesizing: {test_text}")
    
    # Synthesize to a temporary file
    wav_file = "test_output.wav"
    tts.synthesize_to_file(test_text, wav_file)
    print(f"Saved audio to {wav_file}")
    
    # Check if the file exists and get its size
    if os.path.exists(wav_file):
        size = os.path.getsize(wav_file)
        print(f"File size: {size} bytes")
    else:
        print("Error: Audio file was not created.")
        return
    
    print("\nInitializing STT...")
    # Initialize STT - note: the model path is set in the WhisperSTT constructor
    # We assume the model is in the default location as set up by install.bat
    stt = WhisperSTT()
    
    print("Transcribing audio...")
    try:
        transcribed_text = stt.transcribe_from_file(wav_file)
        print(f"Transcribed text: '{transcribed_text}'")
        
        # Simple comparison (case-insensitive, ignoring extra whitespace)
        normalized_original = ' '.join(test_text.lower().split())
        normalized_transcribed = ' '.join(transcribed_text.lower().split())
        
        print(f"\nOriginal (normalized): '{normalized_original}'")
        print(f"Transcribed (normalized): '{normalized_transcribed}'")
        
        if normalized_original == normalized_transcribed:
            print("\n✅ Transcription matches exactly (after normalization)!")
        else:
            print("\n⚠️ Transcription does not match exactly. This is expected due to TTS/STT limitations.")
            
    except Exception as e:
        print(f"Error during transcription: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up
        if os.path.exists(wav_file):
            os.remove(wav_file)
            print(f"\nCleaned up {wav_file}")

if __name__ == "__main__":
    test_tts_stt_pipeline()