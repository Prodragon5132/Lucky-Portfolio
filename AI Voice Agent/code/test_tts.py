import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'tts_engine'))
from tts_synthesizer import TTSSynthesizer

tts = TTSSynthesizer()
tts.speak("Hello, this is a test of the text to speech system.")