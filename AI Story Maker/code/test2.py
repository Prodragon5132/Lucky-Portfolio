import ollama
import json


def print_hi():
    print("--- EXECUTION: HI! 👋 ---")


def print_bye():
    print("--- EXECUTION: BYE! ✌️ ---")


def structured_command(user_input):
    # We define a 'format' as JSON to constrain the model
    response = ollama.generate(
        model='dolphin3:latest',
        prompt=f"Identify if the user wants to say hi or bye. User said: '{user_input}'",
        format='json',  # This is the magic "Shortcuts-style" constraint
        system="""Respond in JSON only. 
        Use the key 'command_id'. 
        If hi, command_id is 1. 
        If bye, command_id is 2. 
        Example: {"command_id": 1}"""
    )

    try:
        # Parse the string into a Python dictionary
        data = json.loads(response['response'])
        cmd_id = data.get("command_id")

        # Now we only check for numbers, like a 'Number Mode'
        if cmd_id == 1:
            print_hi()
        elif cmd_id == 2:
            print_bye()
        else:
            print("Unknown ID received.")

    except json.JSONDecodeError:
        print("Model failed to output a valid number format.")


# Test
structured_command("Hey there, how's it going?")