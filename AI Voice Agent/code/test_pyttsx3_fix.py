import sys
# Filter out paths containing 'hermes-agent'
sys.path = [p for p in sys.path if 'hermes-agent' not in p]
print("Filtered sys.path:")
for p in sys.path:
    print(p)

try:
    import pyttsx3
    print("pyttsx3 imported successfully")
    engine = pyttsx3.init()
    print("Engine initialized")
    engine.say("Hello world")
    engine.runAndWait()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()