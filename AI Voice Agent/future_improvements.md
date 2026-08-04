# Future Improvements Roadmap

## Phase 1: TTS Replacement (Week 1)

**Goal**: Replace pyttsx3 with modern neural TTS for natural voice quality and streaming support.

### Tasks
- [ ] Evaluate Piper TTS vs Kokoro TTS (benchmarks, voice quality, latency)
- [ ] Implement Piper TTS integration with ONNX runtime
- [ ] Add streaming/chunked synthesis (generate audio while speaking)
- [ ] Benchmark: target <1s for typical responses (currently ~2-3s)
- [ ] Add voice selection config (multiple speakers, languages)
- [ ] Implement voice cloning for brand voice (optional)

### Success Criteria
- TTS latency < 500ms for first audio chunk
- MOS score > 4.0 for voice naturalness
- Configurable voices without code changes

---

## Phase 2: Barge-In / Interruption Handling (Week 1-2)

**Goal**: Allow users to interrupt the agent mid-response naturally.

### Tasks
- [ ] Integrate Silero VAD (ONNX runtime) for real-time voice activity detection
- [ ] Rewrite audio playback to non-blocking callback mode (sounddevice/callback)
- [ ] Add interrupt flag shared between VAD thread and TTS player
- [ ] Implement graceful TTS stop on interruption
- [ ] Test: user speaks during TTS → immediate stop → process interruption
- [ ] Add configurable VAD sensitivity and hangover time

### Success Criteria
- Interrupt detection < 200ms after user starts speaking
- TTS stops within 100ms of interrupt signal
- No audio artifacts during interruption

---

## Phase 3: Telephony Integration (Week 2-3)

**Goal**: Connect agent to real phone numbers via SIP.

### Tasks
- [ ] Configure Asterisk `ari.conf` and `extensions.conf` for ARI application
- [ ] Set up Kamailio as SIP proxy/load balancer
- [ ] Implement ARI client in Python (websockets + aiohttp)
- [ ] Bridge RTP media to Python audio pipeline (rtpengine or custom)
- [ ] Handle SIP signaling: INVITE, 200 OK, BYE, re-INVITE
- [ ] Test with SIP provider (SIPgate free tier or Twilio trial)
- [ ] Provision DID number and configure inbound routing
- [ ] Implement call recording and CDR logging

### Architecture
```
SIP Provider → Kamailio (proxy) → Asterisk (media) ←ARI→ Python Agent
                                    ↓
                              RTP Media Bridge
                                    ↓
                              Audio Pipeline (STT/LLM/TTS)
```

### Success Criteria
- Receive inbound calls on real phone number
- Two-way audio with < 300ms additional latency
- Handle 5+ concurrent calls
- Graceful call teardown

---

## Phase 4: Optimization & Production Hardening (Week 3-4)

**Goal**: Production-ready deployment with monitoring and reliability.

### Tasks

#### Latency Optimization
- [ ] End-to-end latency measurement framework
- [ ] VAD tuning (sensitivity, hangover, min speech duration)
- [ ] TTS streaming optimization (first-chunk priority)
- [ ] Pipeline parallelism (overlap STT + LLM + TTS)
- [ ] Target: < 1.5s end-to-end for 90th percentile

#### Reliability
- [ ] Comprehensive logging (structured JSON, correlation IDs)
- [ ] Error recovery: STT failure → fallback, LLM timeout → retry, TTS failure → cached response
- [ ] Health checks for all components
- [ ] Graceful degradation (text-only mode if audio fails)

#### Operations
- [ ] Docker/containerize for deployment
- [ ] docker-compose for local dev (Asterisk + Kamailio + Agent)
- [ ] Kubernetes manifests for cloud deployment
- [ ] Prometheus metrics + Grafana dashboards
- [ ] Alerting on: call failure rate, latency SLA breach, component health

#### Quality
- [ ] Automated testing: unit, integration, load testing
- [ ] Conversation quality evaluation (automated + human)
- [ ] A/B testing framework for prompts/voices

---

## Phase 5: Advanced Features (Post-Launch)

### Conversation Intelligence
- [ ] Speaker diarization for multi-party calls
- [ ] Sentiment analysis and escalation triggers
- [ ] Call summarization and action item extraction
- [ ] CRM integration (HubSpot, Salesforce, custom webhooks)

### Multi-language Support
- [ ] Language detection in STT
- [ ] Multi-language LLM prompts
- [ ] Per-language TTS voices

### Scalability
- [ ] Horizontal scaling with Redis pub/sub for session state
- [ ] Load balancer for multiple agent instances
- [ ] Queue management for high call volumes

### Compliance & Security
- [ ] Call recording consent handling
- [ ] PII redaction in logs/recordings
- [ ] SOC2/HIPAA compliance features
- [ ] Encrypted media transport (SRTP/TLS)

---

## Technical Stack Decisions

| Component | Current | Target | Rationale |
|-----------|---------|--------|-----------|
| STT | Whisper.cpp | Whisper.cpp (faster-whisper) | Local, fast, accurate |
| LLM | OpenRouter | OpenRouter + local fallback | Flexibility, cost control |
| TTS | pyttsx3 | **Piper TTS** | Neural, streaming, ONNX, MIT license |
| VAD | None | **Silero VAD** | Best open-source, ONNX, real-time |
| Telephony | None | **Asterisk + Kamailio** | Industry standard, ARI support |
| Container | None | **Docker + docker-compose** | Reproducible deploys |

---

## Milestone Tracker

| Milestone | Target Date | Status |
|-----------|-------------|--------|
| TTS Replacement Complete | Week 1 | 🔄 Planned |
| Barge-In Working | Week 2 | 🔄 Planned |
| First SIP Call Connected | Week 3 | 🔄 Planned |
| Production Deploy Ready | Week 4 | 🔄 Planned |
| First Customer Pilot | Week 6 | 🔄 Planned |

---

## Notes

- Each phase builds on the previous — do not skip phases
- Prioritize user-facing latency improvements (TTS, barge-in) before telephony
- Telephony is the highest risk — start Asterisk/Kamailio learning early
- Document all configuration for reproducible deployments
- Consider commercial SIP provider costs in business model