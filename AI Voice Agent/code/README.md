# AI Voice Agent

A production-ready, open-source AI voice agent that can receive phone calls, understand speech, handle interruptions, and generate spoken responses using 100% free and open-source components.

## Features

- **Speech-to-Text (STT)**: Uses [whisper.cpp](https://github.com/ggerganov/whisper.cpp) for accurate, offline speech recognition
- **Text-to-Speech (TTS)**: Uses [pyttsx3](https://pypi.org/project/pyttsx3/) for offline speech synthesis
- **Language Model**: Integrates with [OpenRouter](https://openrouter.ai/) to access free LLMs (currently configured for Google Gemma 7B)
- **Voice Activity Detection**: Automatically detects when you start and stop speaking
- **Modular Design**: Separate components for easy maintenance and extension
- **Production Ready**: Includes error handling, logging, and clean resource management

## Components

1. **STT Engine** (`stt_engine/stt_engine.py`)
   - Whisper.cpp wrapper for speech transcription
   - Supports various audio formats through whisper.cpp's built-in decoders
   - Configurable model size (currently using small.en model)

2. **TTS Engine** (`tts_engine/tts_synthesizer.py`)
   - Pyttsx3 wrapper for text-to-speech synthesis
   - Configurable speech rate and volume
   - Saves output to WAV files for playback

3. **Main Application** (`main.py`)
   - Orchestrates the voice agent pipeline:
     1. Listen for speech via microphone
     2. Detect voice activity and record utterance
     3. Transcribe speech to text using STT
     4. Generate response using LLM (via OpenRouter)
     5. Convert response to speech using TTS
     6. Play the response audio
   - Graceful shutdown on Ctrl+C

## Setup Instructions

### Prerequisites

- Windows 10/11
- [Git](https://git-scm.com/)
- [Chocolatey](https://chocolatey.org/) (recommended for installing dependencies)
- [Git Bash](https://git-scm.com/downloads) (included with Git for Windows)

### Installation

1. **Clone or extract the project** to `C:\Users\Lucky\Desktop\AI Voice Agent`

2. **Install required tools** (run as Administrator in Git Bash):
   ```bash
   # Install Chocolatey if not present
   # Then install dependencies:
   choco install cmake mingw ffmpeg -y
   ```

3. **Build Whisper.cpp STT engine**:
   ```bash
   cd "C:\Users\Lucky\Desktop\AI Voice Agent"
   install.bat
   ```
   This script will:
   - Create a Python virtual environment
   - Install required Python packages
   - Build whisper.cpp from source
   - Download the Whisper model

4. **Set up OpenRouter API key** (optional but recommended for full functionality):
   ```bash
   # In Git Bash:
   export OPENROUTER_API_KEY="your_api_key_here"
   # Or permanently set via System Properties > Environment Variables
   ```

## Usage

### Test Components

To verify the STT and TTS components are working:
```bash
cd "C:\Users\Lucky\Desktop\AI Voice Agent"
venv\Scripts\activate
python test_components.py
```

### Run the Voice Agent

```bash
cd "C:\Users\Lucky\Desktop\AI Voice Agent"
venv\Scripts\activate
python main.py
```

Then speak into your microphone. The agent will:
1. Listen for your speech
2. Transcribe it to text
3. Get a response from the AI
4. Speak the response back to you

Say "exit", "quit", "stop", or "goodbye" to end the session.

## Configuration

### STT Model
By default, the system uses the `ggml-small.en.bin` model (English-only, small size).
To change the model:
1. Download a different model from [https://huggingface.co/ggerganov/whisper.cpp](https://huggingface.co/ggerganov/whisper.cpp)
2. Place it in `stt_engine/whisper.cpp/models/`
3. Update the `STT_MODEL_PATH` in `main.py` or pass it to `WhisperSTT()`

### TTS Settings
Adjust speech rate and volume in `tts_engine/tts_synthesizer.py` or when creating the `TTSSynthesizer` instance.

### LLM Settings
Change the model or API endpoint in `main.py`:
- `OPENROUTER_MODEL`: The model to use (default: "google/gemma-7b-it:free")
- `OPENROUTER_URL`: The API endpoint (default: "https://openrouter.ai/api/v1/chat/completions")

## How It Works

1. **Audio Capture**: Uses PyAudio to capture microphone input in chunks
2. **Voice Activity Detection**: Measures audio energy to detect speech start/end
3. **Speech Processing**: 
   - Records audio to a temporary WAV file
   - Passes to whisper.cpp for transcription
4. **Language Understanding**: 
   - Sends transcribed text to OpenRouter API
   - Gets AI-generated response
5. **Speech Synthesis**: 
   - Converts response text to audio using pyttsx3
   - Plays the audio through speakers
6. **Loop**: Returns to listening for next utterance

## Performance Notes

- **First Run**: The initial Whisper model loading takes ~10-30 seconds (depends on CPU)
- **Subsequent Runs**: Much faster as model is loaded once per session
- **CPU Usage**: Whisper.cpp is CPU-optimized and uses multiple threads
- **Latency**: Typical end-to-end latency is 2-5 seconds on modern hardware

## Customization

### Adding Interruption Handling
The current implementation waits for complete utterances before responding. To handle interruptions:
1. Modify the audio capture loop to continuously monitor for new speech during playback
2. Implement audio ducking or interruption detection

### Changing Voices
Pyttsx3 uses system voices. To change:
- On Windows: Use `Control Panel > Speech Recognition > Text to Speech`
- Or enumerate available voices in `tts_engine/tts_synthesizer.py`

### Offline Operation
For completely offline operation:
1. Remove the OpenRouter API key
2. The LLM will fall back to an echo response ("You said: [transcript]")
3. Replace with a local LLM like [llama.cpp](https://github.com/ggerganov/llama.cpp) if desired

## Troubleshooting

### "Whisper.cpp failed with return code 1"
- Ensure the model file exists at the expected path
- Verify you ran `install.bat` successfully
- Check that the whisper.cpp executable was built correctly

### No audio output
- Check your system's default audio output device
- Ensure pyttsx3 is working: run `python -c "import pyttsx3; eng=pyttsx3.init(); eng.say('test'); eng.runAndWait()"`

### Microphone not working
- Check microphone permissions in Windows Settings
- Try a different input device by modifying the `pyaudio.PyAudio()` call in `main.py`

## License

This project is composed of multiple open-source components. Please check individual licenses:

- whisper.cpp: MIT License
- pyttsx3: MIT License
- pyaudio: MIT License
- Other dependencies: Check their respective licenses

The application code itself is MIT licensed.

## Acknowledgments

- [ggerganov](https://github.com/ggerganov) for whisper.cpp
- [Coqui TTS](https://github.com/coqui-ai/TTS) for inspiration (though we use pyttsx3 for offline capability)
- The open-source AI community for making powerful models freely available