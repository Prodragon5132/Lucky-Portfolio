import os
import torch
import numpy as np
import pyaudio
import wave
from typing import Optional, Callable
import threading
import queue
import time
from TTS.api import TTS
import torch
import numpy as np

class VoiceAgent:
    def __init__(self, 
                 stt_model_path: str = None,
                 tts_model_name: str = "tts_models/en/ljspeech/tacotron2-DDC",
                 vad_model_path: str = None,
                 audio_sample_rate: int = 16000,
                 audio_chunk_size: int = 1024,
                 audio_channels: int = 1,
                 audio_format: int = pyaudio.paInt16):
        """
        Initialize the Voice Agent with STT, TTS, and VAD components.
        
        Args:
            stt_model_path: Path to Whisper.cpp model file
            tts_model_name: TTS model name from TTS library
            vad_model_path: Path to Silero VAD model (optional)
            audio_sample_rate: Audio sample rate in Hz
            audio_chunk_size: Audio chunk size for processing
            audio_channels: Number of audio channels
            audio_format: PyAudio format constant
        """
        self.sample_rate = audio_sample_rate
        self.chunk_size = audio_chunk_size
        self.channels = audio_channels
        self.format = audio_format
        self.audio_queue = queue.Queue()
        self.is_listening = False
        self.is_speaking = False
        
        # Initialize PyAudio
        self.audio = pyaudio.PyAudio()
        
        # Initialize TTS
        print(f"Loading TTS model: {tts_model_name}")
        self.tts = TTS(model_name=tts_model_name, progress_bar=False, gpu=torch.cuda.is_available())
        print("TTS model loaded successfully")
        
        # Initialize STT (Whisper.cpp)
        if stt_model_path and os.path.exists(stt_model_path):
            self.stt_model_path = stt_model_path
            print(f"STT model will be loaded from: {stt_model_path}")
            # Note: Actual Whisper.cpp integration will be done via subprocess or custom wrapper
        else:
            raise FileNotFoundError(f"STT model not found at: {stt_model_path}")
            
        # Initialize VAD (Voice Activity Detection)
        if vad_model_path and os.path.exists(vad_model_path):
            self.vad_model_path = vad_model_path
            print(f"VAD model will be loaded from: {vad_model_path}")
            # Note: Actual VAD integration will be done via torch hub or custom wrapper
        else:
            print("VAD model not provided, using energy-based VAD as fallback")
            self.vad_model_path = None
            
        # Audio stream will be initialized when needed
        self.stream = None
        
    def start_listening(self, callback: Optional[Callable[[str], None]] = None):
        """
        Start listening for audio input and process speech to text.
        
        Args:
            callback: Function to call with transcribed text
        """
        if self.is_listening:
            print("Already listening")
            return
            
        self.is_listening = True
        self.callback = callback
        
        # Start audio stream
        self.stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        
        # Start processing thread
        self.process_thread = threading.Thread(target=self._audio_processing_loop)
        self.process_thread.daemon = True
        self.process_thread.start()
        
        print("Started listening for audio input")
        
    def stop_listening(self):
        """Stop listening for audio input."""
        self.is_listening = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        print("Stopped listening for audio input")
        
    def _audio_processing_loop(self):
        """Main audio processing loop running in separate thread."""
        print("Audio processing thread started")
        frames = []
        silence_threshold = 500  # Adjust based on testing
        silence_frames = 0
        max_silence_frames = 30  # ~1 second of silence at 16kHz with 1024 chunk size
        
        while self.is_listening:
            try:
                # Read audio chunk
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                # Simple energy-based VAD
                energy = np.sqrt(np.mean(audio_data.astype(np.float32)**2))
                
                if energy > silence_threshold:
                    frames.append(data)
                    silence_frames = 0
                else:
                    if len(frames) > 0:  # Only count silence if we have speech
                        silence_frames += 1
                        
                # If we have speech followed by enough silence, process the utterance
                if len(frames) > 0 and silence_frames > max_silence_frames:
                    print("Detected end of utterance, processing...")
                    self._process_audio_frames(frames)
                    frames = []  # Reset for next utterance
                    silence_frames = 0
                    
            except Exception as e:
                print(f"Error in audio processing loop: {e}")
                break
                
        print("Audio processing thread stopped")
        
    def _process_audio_frames(self, frames):
        """Process accumulated audio frames for speech-to-text."""
        if not frames:
            return
            
        # Convert frames to audio data
        audio_data = b''.join(frames)
        audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        
        # Save to temporary WAV file for Whisper processing
        temp_wav_path = "temp_input.wav"
        with wave.open(temp_wav_path, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_data)
            
        # Process with Whisper.cpp (this would be implemented with actual Whisper.cpp integration)
        print("Processing audio with STT...")
        # For now, we'll simulate this - in reality this would call Whisper.cpp
        transcript = self._transcribe_with_whisper(temp_wav_path)
        
        # Clean up temp file
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
            
        # Call callback if provided
        if hasattr(self, 'callback') and self.callback and transcript:
            self.callback(transcript)
            
    def _transcribe_with_whisper(self, wav_path: str) -> str:
        """
        Transcribe audio using Whisper.cpp.
        This is a placeholder - actual implementation would use Whisper.cpp CLI or API.
        """
        # In a real implementation, this would call the Whisper.cpp executable
        # For now, we'll return a placeholder
        print(f"Would transcribe {wav_path} using Whisper.cpp")
        return "This is a simulated transcription"
        
    def speak(self, text: str, callback: Optional[Callable[[], None]] = None):
        """
        Convert text to speech and play it.
        
        Args:
            text: Text to speak
            callback: Optional function to call when speaking completes
        """
        if self.is_speaking:
            print("Already speaking, please wait")
            return
            
        self.is_speaking = True
        
        def _speak_and_callback():
            try:
                # Generate speech
                print(f"Generating speech for: {text[:50]}...")
                wav = self.tts.tts(text)
                
                # Convert to proper format for playback
                # TTS typically returns float32 array in [-1, 1]
                audio_data = (np.array(wav) * 32767).astype(np.int16)
                
                # Play audio
                stream = self.audio.open(
                    format=self.format,
                    channels=self.channels,
                    rate=self.sample_rate,
                    output=True
                )
                
                # Play in chunks
                chunk_size = 1024
                for i in range(0, len(audio_data), chunk_size):
                    chunk = audio_data[i:i+chunk_size]
                    stream.write(chunk.tobytes())
                    
                stream.stop_stream()
                stream.close()
                
                print("Finished speaking")
                if callback:
                    callback()
                    
            except Exception as e:
                print(f"Error during TTS: {e}")
            finally:
                self.is_speaking = False
                
        # Run in separate thread to avoid blocking
        speech_thread = threading.Thread(target=_speak_and_callback)
        speech_thread.daemon = True
        speech_thread.start()
        
    def cleanup(self):
        """Clean up resources."""
        self.stop_listening()
        if self.audio:
            self.audio.terminate()
        print("Voice agent cleaned up")

# Example usage function
def example_usage():
    """Example of how to use the VoiceAgent class."""
    # This would be called after ensuring all models are properly installed
    print("Voice Agent initialized successfully")
    print("To use:")
    print("1. Initialize: agent = VoiceAgent(stt_model_path='path/to/whisper/model')")
    print("2. Start listening: agent.start_listening(callback=my_callback_function)")
    print("3. Speak: agent.speak('Hello world')")
    print("4. Cleanup: agent.cleanup()")

if __name__ == "__main__":
    example_usage()