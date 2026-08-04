import os
import subprocess
import tempfile
import numpy as np
import soundfile as sf
from typing import Optional, Union

class WhisperSTT:
    def __init__(self, model_path: str = None, whisper_cpp_dir: str = None):
        """
        Initialize the Whisper STT engine using whisper.cpp.

        Args:
            model_path: Path to the ggml model file. If None, looks for default model.
            whisper_cpp_dir: Directory where whisper.cpp is built. If None, assumes 
                             stt_engine/whisper.cpp relative to this file.
        """
        if whisper_cpp_dir is None:
            # Assume this file is in stt_engine/
            self.whisper_cpp_dir = os.path.join(os.path.dirname(__file__), "whisper.cpp")
        else:
            self.whisper_cpp_dir = whisper_cpp_dir

        # Set the main executable path - prefer whisper-cli.exe over deprecated main.exe
        possible_exe_paths = [
            os.path.join(self.whisper_cpp_dir, "whisper-cli.exe"),
            os.path.join(self.whisper_cpp_dir, "build", "bin", "Release", "whisper-cli.exe"),
            os.path.join(self.whisper_cpp_dir, "build", "bin", "Debug", "whisper-cli.exe"),
            os.path.join(self.whisper_cpp_dir, "main.exe"),  # fallback (deprecated)
            os.path.join(self.whisper_cpp_dir, "build", "bin", "Release", "main.exe"),
            os.path.join(self.whisper_cpp_dir, "build", "bin", "Debug", "main.exe")
        ]
        
        self.main_exe = None
        for path in possible_exe_paths:
            if os.path.exists(path):
                self.main_exe = path
                break
                
        if self.main_exe is None:
            raise FileNotFoundError(
                f"Whisper.cpp executable not found. Tried: {possible_exe_paths}. "
                "Please build whisper.cpp first using the install.bat script."
            )

        # Set model path - use the ggml-small.en.bin model we have in the models subdirectory
        if model_path is None:
            self.model_path = os.path.join(self.whisper_cpp_dir, "models", "ggml-large-v3-turbo.bin")
        else:
            self.model_path = model_path

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Whisper model not found at {self.model_path}. "
                "Please download the model first using the install.bat script."
            )

        # Verify that the executable and model exist
        if not os.path.exists(self.main_exe):
            raise FileNotFoundError(f"Whisper.cpp executable not found: {self.main_exe}")
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Whisper model not found: {self.model_path}")

        print(f"WhisperSTT initialized with model: {self.model_path}")
        print(f"Using executable: {self.main_exe}")

    def transcribe(self, audio: Union[np.ndarray, str], sample_rate: int = 16000, language: str = "en") -> str:
        """
        Transcribe audio to text.

        Args:
            audio: Either a numpy array of audio samples (float32, normalized to [-1, 1]) 
                   or a path to an audio file.
            sample_rate: Sample rate of the audio (if audio is numpy array). 
                         Whisper expects 16kHz mono audio.
            language: Language code for transcription (e.g., "en" for English). 
                      Use "auto" for automatic language detection.

        Returns:
            Transcribed text as a string.
        """
        # If audio is a numpy array, save it to a temporary wav file
        if isinstance(audio, np.ndarray):
            # Ensure audio is mono and float32
            if audio.ndim > 1:
                audio = np.mean(axis=1)  # Convert to mono by averaging channels
            # Resample if necessary (we assume input is already 16kHz for simplicity)
            # In a production system, you might want to use resample here.
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                sf.write(f.name, audio, sample_rate)
                audio_path = f.name
            cleanup_temp = True
        else:
            # Assume it's a file path
            audio_path = audio
            cleanup_temp = False

        # Convert paths to Windows style (backslashes) for subprocess with shell=True
        audio_path_win = os.path.abspath(audio_path).replace('/', '\\')
        model_path_win = os.path.abspath(self.model_path).replace('/', '\\')
        exe_path_win = os.path.abspath(self.main_exe).replace('/', '\\')

        # Prepare command line arguments for whisper.cpp executable
        # We need to quote paths that contain spaces
        command = f'"{exe_path_win}" -m "{model_path_win}" -f "{audio_path_win}" -l {language} -t 4 --no-timestamps'

        try:
            # Run the command via shell and capture output
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                check=False  # Don't raise exception on non-zero exit
            )
            
            # Special handling: main.exe returns 1 but shows a deprecation warning in stdout
            # whisper-cli.exe should return 0 on success
            if result.returncode != 0:
                # If it's the deprecated main.exe and the output contains the warning, 
                # we can still treat it as success if we got transcription
                if ("main.exe" in self.main_exe.lower() and 
                    "deprecated" in result.stdout.lower() and
                    result.stderr == ""):
                    # This is the known deprecation warning case - try to extract transcript anyway
                    pass
                else:
                    raise RuntimeError(
                        f"Whisper.cpp failed with return code {result.returncode}. "
                        f"Stderr: {result.stderr}"
                    )
                
            # Extract the transcribed text from stdout
            # The output typically ends with the transcribed text on its own line
            lines = result.stdout.strip().split('\n')
            # The last non-empty line is usually the transcription
            transcript = ""
            for line in reversed(lines):
                if line.strip():
                    transcript = line.strip()
                    break
                    
            return transcript
            
        finally:
            # Clean up temporary file if we created one
            if cleanup_temp and os.path.exists(audio_path):
                os.unlink(audio_path)

    def transcribe_from_file(self, file_path: str, language: str = "en") -> str:
        """
        Transcribe audio from a file.

        Args:
            file_path: Path to audio file (wav, mp3, etc. - whatever whisper.cpp supports)
            language: Language code for transcription (e.g., "en" for English).

        Returns:
            Transcribed text.
        """
        return self.transcribe(file_path, language=language)

# Example usage (for testing)
if __name__ == "__main__":
    # This is just for demonstration - in practice, you would initialize with the correct paths
    try:
        stt = WhisperSTT()
        print("WhisperSTT initialized successfully.")
        # To test, you would need an audio file. For now, we just show the interface.
        print("To transcribe an audio file, call: stt.transcribe_from_file('path/to/audio.wav')")
        print("To transcribe numpy audio array, call: stt.transcribe(audio_array, sample_rate=16000)")
    except FileNotFoundError as e:
        print(f"Initialization failed: {e}")
        print("Please run the install.bat script to build whisper.cpp and download the model.")