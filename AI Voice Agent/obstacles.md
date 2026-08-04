# Obstacles & Challenges

## Resolved Issues

| Issue | Description | Resolution |
|-------|-------------|------------|
| **LLM not working** | OpenRouter API calls failing or returning errors | Fixed API key configuration, added proper error handling and retry logic |
| **Gradle not syncing** | Build system issues during Android/integration testing | Updated Gradle wrapper, fixed dependency versions |
| **Java OutOfMemoryError** | JVM heap exhaustion during processing | Increased heap size (`-Xmx4g`), optimized memory usage in audio pipeline |
| **Transcription not syncing** | STT output lagging behind audio input | Implemented proper buffering, adjusted Whisper.cpp parameters |
| **Speech translation not syncing** | Translation pipeline introducing latency | Removed unnecessary translation layer, direct STT→LLM path |
| **Second response freezing** | Agent hangs after first interaction | Fixed conversation state management, proper session reset |

## Current Obstacles (Unresolved)

| Priority | Obstacle | Impact | Notes |
|----------|----------|--------|-------|
| **HIGH** | **Latency** | End-to-end delay ~3-5s, target <1.5s | Need streaming TTS, VAD optimization, pipeline parallelism |
| **HIGH** | **Phone number compatibility** | Cannot receive real calls yet | Requires Asterisk/Kamailio setup + SIP provider integration |
| **MEDIUM** | **Barge-in/Interruption** | User cannot interrupt agent mid-response | Need Silero VAD + non-blocking audio playback |
| **MEDIUM** | **TTS Quality** | pyttsx3 sounds robotic | Migrating to Piper/Kokoro (see future_improvements.md) |
| **LOW** | **Multi-turn context** | Limited conversation memory | Need proper context window management |
| **LOW** | **Speaker diarization** | Cannot distinguish multiple speakers | Not needed for single-caller use case |

## Latency Breakdown (Current)

| Stage | Estimated Latency |
|-------|-------------------|
| Audio capture | ~50ms |
| Whisper.cpp STT | ~800-1500ms |
| LLM (OpenRouter) | ~1000-2000ms |
| pyttsx3 TTS | ~500-1000ms |
| Audio playback | ~100ms |
| **Total** | **~2.5-5s** |

## Phone Number Integration Requirements

- [ ] Asterisk ARI configuration (`ari.conf`, `extensions.conf`)
- [ ] Kamailio SIP proxy setup
- [ ] Python ARI client (websockets)
- [ ] RTP media bridging to Python audio pipeline
- [ ] SIP provider account (SIPgate free tier / Twilio trial)
- [ ] DID number provisioning
- [ ] Call routing and IVR logic

## Technical Debt

- No comprehensive logging/monitoring
- Error recovery not implemented (agent crashes on STT/LLM failures)
- No Docker containerization
- Configuration scattered, needs centralized config management
- No unit tests for audio pipeline components