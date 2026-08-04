# AI Voice Agent

A production-ready AI voice agent designed to help businesses never miss a call and increase revenue through intelligent voice automation.

## Overview

This project provides a complete voice AI solution that can:
- Answer incoming calls automatically
- Understand and respond to customer inquiries using speech-to-text and LLM
- Convert responses back to natural speech with text-to-speech
- Integrate with telephony systems (SIP/Asterisk) for real phone number support

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Telephony  │────▶│    STT      │────▶│    LLM      │────▶│    TTS      │
│  (SIP/Asterisk)   │  (Whisper)  │     │ (OpenRouter)│     │  (Piper/    │
└─────────────┘     └─────────────┘     └─────────────┘     │  Kokoro)    │
                                                             └─────────────┘
```

## Components

- **STT Engine**: Whisper.cpp for fast, local speech recognition
- **LLM**: OpenRouter API (configurable models)
- **TTS Engine**: pyttsx3 (currently), migrating to Piper/Kokoro
- **Telephony**: Asterisk + Kamailio for SIP handling

## Project Structure

```
AI Voice Agent/
├── code/                 # Source code (modular architecture)
│   ├── chatbot/         # Conversation logic
│   ├── stt_engine/      # Speech-to-text
│   ├── tts_engine/      # Text-to-speech
│   └── telephony/       # SIP/Asterisk integration
├── config/              # Configuration files
├── tests/               # Unit and integration tests
├── docs/                # Documentation
├── README.md            # This file
├── obstacles.md         # Known issues and challenges
└── future_improvements.md # Roadmap
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure API keys in config/.env
cp config/.env.example config/.env
# Edit config/.env with your OpenRouter API key

# Run the agent (local microphone/speaker mode)
python -m code.main
```

## Configuration

Key settings in `config/.env`:
- `OPENROUTER_API_KEY` - Your OpenRouter API key
- `WHISPER_MODEL` - Whisper model size (tiny, base, small, medium, large)
- `TTS_VOICE` - Voice selection for TTS
- `SIP_*` - Telephony configuration (when enabled)

## Business Value

- **Never miss a call**: 24/7 automated answering
- **Increase revenue**: Capture leads that would go to voicemail
- **Reduce costs**: No need for human operators on every shift
- **Scale instantly**: Handle multiple concurrent calls

## License

MIT License - See LICENSE file for details.