import ollama

def print_hi():
    print("--- EXECUTION: HI! 👋 ---")

def print_bye():
    print("--- EXECUTION: BYE! ✌️ ---")

def run_ollama_command(user_input):
    # System prompt forces the model to choose one of our commands
    system_prompt = (
        "You are a command generator. "
        "If the user wants to say hello, output ONLY the word: PRINT_HI. "
        "If the user wants to leave, output ONLY the word: PRINT_BYE."
    )

    response = ollama.generate(
        model='dolphin3:latest',
        system=system_prompt,
        prompt=user_input
    )

    command = response['response'].strip()

    # Logic to execute the functions based on model output
    if "PRINT_HI" in command:
        print_hi()
    elif "PRINT_BYE" in command:
        print_bye()
    else:
        print(f"Model outputted: {command} (No command executed)")

# Test it out
user_query = input("Speak to the model (e.g., 'Say hello' or 'I am leaving'): ")
run_ollama_command(user_query)