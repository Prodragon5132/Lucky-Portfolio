import os
import pyttsx3
import tempfile
import time

class TTSSynthesizer:
    """
    TTS Synthesizer using pyttsx3 (Windows SAPI).
    
    Creates a fresh engine instance for each synthesis to avoid
    COM state issues that cause hangs on subsequent calls.
    """
    
    def __init__(self, rate=300, volume=0.8):
        self.rate = rate
        self.volume = volume
        self._voice_id = None
        
        # Initialize once to get available voices
        temp_engine = pyttsx3.init()
        voices = temp_engine.getProperty('voices')
        if voices:
            self._voice_id = voices[0].id
        temp_engine.stop()
        del temp_engine
        
    def _create_engine(self):
        """Create a fresh pyttsx3 engine instance."""
        engine = pyttsx3.init()
        engine.setProperty('rate', self.rate)
        engine.setProperty('volume', self.volume)
        if self._voice_id:
            engine.setProperty('voice', self._voice_id)
        return engine
    
    def synthesize_to_file(self, text, file_path):
        """
        Synthesize speech and save to a file.
        
        Creates a fresh engine for each call to avoid COM hangs.
        """
        # Use a fresh engine for each synthesis
        engine = self._create_engine()
        try:
            engine.save_to_file(text, file_path)
            engine.runAndWait()
        finally:
            engine.stop()
            del engine
            
    def speak(self, text):
        """
        Speak the given text using the default audio output.
        
        Creates a fresh engine for each call to avoid COM hangs.
        """
        engine = self._create_engine()
        try:
            engine.say(text)
            engine.runAndWait()
        finally:
            engine.stop()
            del engine
    
    def get_sample_rate(self):
        """Return the sample rate (pyttsx3 default)."""
        return 22050


# Example usage
if __name__ == "__main__":
    tts = TTSSynthesizer()
    print("Testing first synthesis...")
    tts.synthesize_to_file("Hello, this is the first test.", "test1.wav")
    print("First done, testing second...")
    tts.synthesize_to_file("Hello, this is the second test.", "test2.wav")
    print("Second done!")
    
    # Cleanup
    for f in ["test1.wav", "test2.wav"]:
        if os.path.exists(f):
            os.remove(f)