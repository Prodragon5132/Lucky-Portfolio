# Open-Source Speech-to-Text (STT) Libraries for Real-Time Voice Agents

This document summarizes open-source STT libraries suitable for offline or free-API real-time transcription in a voice agent.

---

## 1. Whisper (OpenAI)
**Repository:** https://github.com/openai/whisper  
**License:** MIT  
**Offline:** ✅ Yes  
**Real-time Streaming:** ⚠️ Not natively streaming; uses 30-second sliding window. For real-time, use **Whisper.cpp** (see below) or third-party streaming wrappers.  
**Ease of Use:** High — `pip install openai-whisper`, Python API, CLI. Requires `ffmpeg` and PyTorch.  
**Models:** 6 sizes (tiny → large), English-only and multilingual. VRAM: ~1–10 GB.  
**Languages:** 99+ languages.  
**Best For:** Highest accuracy offline transcription; batch or near-real-time with fast hardware.

---

## 2. Whisper.cpp (ggml-org)
**Repository:** https://github.com/ggml-org/whisper.cpp  
**License:** MIT  
**Offline:** ✅ Yes  
**Real-time Streaming:** ✅ Yes — examples include real-time command/voice assistant demos with low latency.  
**Ease of Use:** Medium — C/C++ core, but bindings for Python, Java, Node.js, Swift, WASM, etc. Build via CMake. Zero dependencies.  
**Models:** Same Whisper models converted to GGML format (quantized versions available).  
**Platforms:** macOS (Metal, Core ML), iOS, Android, Linux, Windows, Raspberry Pi, WebAssembly, Docker.  
**Best For:** Real-time on-device/offline voice agents, especially on CPU/Apple Silicon/embedded.

---

## 3. Vosk (Alpha Cephei)
**Repository:** https://github.com/alphacep/vosk-api  
**License:** Apache 2.0  
**Offline:** ✅ Yes  
**Real-time Streaming:** ✅ Yes — zero-latency streaming API designed for continuous transcription.  
**Ease of Use:** High — pre-built wheels for Python, Java, Node.js, C#, Rust, Go, Swift, etc. Small models (~50 MB).  
**Models:** 20+ languages/dialects. Speaker identification & vocabulary adaptation support.  
**Platforms:** Raspberry Pi, Android, iOS, servers.  
**Best For:** Lightweight real-time offline STT on resource-constrained devices.

---

## 4. Coqui STT (formerly Mozilla DeepSpeech)
**Repository:** https://github.com/coqui-ai/STT  
**License:** MPL 2.0  
**Offline:** ✅ Yes  
**Real-time Streaming:** ✅ Yes — streaming API available.  
**Ease of Use:** Medium — Python package, TensorFlow-based. **Note:** Project appears archived (last commit ~3 years ago).  
**Models:** English models; transfer learning supported.  
**Best For:** Legacy DeepSpeech users; less actively maintained than Whisper/Vosk.

---

## 5. PocketSphinx (CMU Sphinx)
**Repository:** https://github.com/cmusphinx/pocketsphinx  
**License:** BSD-style (CMU + WebRTC VAD + MIT components)  
**Offline:** ✅ Yes  
**Real-time Streaming:** ✅ Yes — designed for low-latency streaming.  
**Ease of Use:** Medium — C library with Python bindings. Older architecture, lower accuracy than deep-learning models.  
**Models:** Lightweight acoustic models (US English, others).  
**Best For:** Extremely resource-constrained environments where model size > accuracy.

---

## 6. SpeechBrain
**Repository:** https://github.com/speechbrain/speechbrain  
**License:** Apache 2.0  
**Offline:** ✅ Yes  
**Real-time Streaming:** ⚠️ Toolkit, not a ready-to-run STT service; streaming requires custom pipeline.  
**Ease of Use:** Low — research-oriented PyTorch toolkit; you build/train your own models.  
**Best For:** Researchers needing full control over model architecture/training.

---

## Comparison Table

| Library | License | Offline | Real-time Streaming | Model Size | Language Count | Ease of Use | Best For |
|---------|---------|---------|---------------------|------------|----------------|-------------|----------|
| **Whisper** | MIT | ✅ | ⚠️ (30s window) | 75 MB – 2.9 GB | 99+ | High (Python) | Highest accuracy batch/near-real-time |
| **Whisper.cpp** | MIT | ✅ | ✅ | 75 MB – 2.9 GB (quantized) | 99+ | Medium (C/C++ + bindings) | Real-time on-device/embedded |
| **Vosk** | Apache 2.0 | ✅ | ✅ | ~50 MB | 20+ | High (many bindings) | Lightweight real-time on Pi/mobile |
| **Coqui STT** | MPL 2.0 | ✅ | ✅ | ~100+ MB | Few (English focus) | Medium (Python/TF) | Legacy DeepSpeech migration |
| **PocketSphinx** | BSD | ✅ | ✅ | ~10-50 MB | Limited | Medium (C/Python) | Ultra-low-resource / legacy |
| **SpeechBrain** | Apache 2.0 | ✅ | ⚠️ (DIY) | Varies | Varies | Low (toolkit) | Research/custom models |

---

## Recommendations for a Voice Agent

| Scenario | Recommended Library |
|----------|---------------------|
| **Best accuracy, GPU available, near-real-time OK** | Whisper (Python) or Whisper.cpp with GPU |
| **True real-time on CPU / Raspberry Pi / mobile** | Vosk or Whisper.cpp (quantized tiny/base) |
| **Windows/macOS/Linux desktop agent, easy Python integration** | Whisper.cpp (Python bindings) or Vosk (Python) |
| **Commercial product, permissive license required** | Whisper.cpp (MIT) or Vosk (Apache 2.0) |
| **Minimal dependencies, C/C++ embedding** | Whisper.cpp or PocketSphinx |
| **Multilingual support critical** | Whisper / Whisper.cpp (99+ langs) |

---

## Quick Start Examples

### Whisper (Python)
```bash
pip install openai-whisper ffmpeg-python
```
```python
import whisper
model = whisper.load_model("base.en")
result = model.transcribe("audio.wav")
print(result["text"])
```

### Whisper.cpp (CLI)
```bash
git clone https://github.com/ggml-org/whisper.cpp
cd whisper.cpp
sh ./models/download-ggml-model.sh base.en
cmake -B build && cmake --build build -j --config Release
./build/bin/whisper-cli -f samples/jfk.wav -m models/ggml-base.en.bin
```

### Vosk (Python)
```bash
pip install vosk
```
```python
from vosk import Model, KaldiRecognizer
import wave
model = Model("vosk-model-small-en-us-0.15")
rec = KaldiRecognizer(model, 16000)
with wave.open("audio.wav", "rb") as wf:
    while True:
        data = wf.readframes(4000)
        if len(data) == 0: break
        if rec.AcceptWaveform(data):
            print(rec.Result())
    print(rec.FinalResult())
```

---

## Licensing Notes
- **MIT (Whisper, Whisper.cpp):** Permissive, allows commercial use, modification, distribution, private use. No copyleft.
- **Apache 2.0 (Vosk, SpeechBrain):** Permissive with patent grant. Requires license notice preservation.
- **MPL 2.0 (Coqui STT):** Weak copyleft — file-level; modifications to MPL files must be shared, but can link with proprietary code.
- **BSD (PocketSphinx):** Permissive, similar to MIT.

All listed licenses allow **commercial use** and **offline deployment** without royalty fees.

---

## References
- Whisper: https://github.com/openai/whisper
- Whisper.cpp: https://github.com/ggml-org/whisper.cpp
- Vosk: https://github.com/alphacep/vosk-api, https://alphacephei.com/vosk/
- Coqui STT: https://github.com/coqui-ai/STT
- PocketSphinx: https://github.com/cmusphinx/pocketsphinx
- SpeechBrain: https://github.com/speechbrain/speechbrain