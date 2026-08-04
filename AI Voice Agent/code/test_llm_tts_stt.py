import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'stt_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'chatbot'))

from stt_engine.stt_engine import WhisperSTT
from tts_engine.tts_synthesizer import TTSSynthesizer

# Test the LLM function by setting a dummy API key
os.environ["OPENROUTER_API_KEY"] = "dummy_key"

def query_llm(prompt):
    """Query the LLM via OpenRouter API."""
    if not os.environ.get("OPENROUTER_API_KEY"):
        # Fallback to echo if no API key is provided
        return f"You said: {prompt}"
    
    headers = {
        "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY')}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "google/gemma-7b-it:free",
        "messages": [
            {"role": "system", "content": "You are a helpful AI assistant. Keep your responses concise and suitable for speech."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150
    }
    
    try:
        import requests
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data, timeout=10)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content'].strip()
    except Exception as e:
        print(f"Error querying LLM: {e}")
        return "Sorry, I encountered an error processing your request."

# Test the LLM function
print("Testing LLM function with dummy key:")
response = query_llm("Hello, how are you?")
print(f"Response: {response}")

# Test the TTS
print("\nTesting TTS:")
tts = TTSSynthesizer()
tts.synthesize_to_file("Hello, this is a test of the text to speech system.", "test_tts_output.wav")
print("Saved TTS output to test_tts_output.wav")

# Test the STT
print("\nTesting STT:")
stt = WhisperSTT()
transcription = stt.transcribe_from_file("test_tts_output.wav")
print(f"Transcription: {transcription}")

# Clean up
try:
    os.remove("test_tts_output.wav")
except:
    pass