import json
import os
import time
import re
import ollama

# --- File Paths ---
BOOK_FILE = "book.txt"
MEMORY_FILE = "memory.txt"
CHARACTERS_FILE = "characters.json"
REASONING_FILE = "reasoning_log.txt"
LOGS_FILE = "logs.txt"

# --- Setup Preferences ---
PREFERENCE_PROMPTS = [
    {"key": "title", "question": "Book Title?"},
    {"key": "genre", "question": "Genre?"},
    {"key": "length", "question": "Target Length (e.g., Short Story, Novella, Epic Novel)?"},
    {"key": "pov", "question": "Point of View (1st, 2nd, 3rd)?"},
    {"key": "style", "question": "Writing Style?"},
    {"key": "description", "question": "Theme/Narrative Description?"},
]


# =====================================================================
# HELPERS & LOGGING
# =====================================================================

def extract_json(raw_text):
    """Safely extracts JSON even if the AI wraps it in markdown blocks."""
    try:
        # Find the first { and last }
        start = raw_text.find('{')
        end = raw_text.rfind('}')
        if start != -1 and end != -1:
            return raw_text[start:end + 1]
        return raw_text
    except:
        return "{}"


def update_rolling_logs(state, entry):
    """Adds a log, keeps only the newest 5, and writes to logs.txt."""
    state["rolling_logs"].append(entry)
    if len(state["rolling_logs"]) > 5:
        state["rolling_logs"].pop(0)

    with open(LOGS_FILE, "w", encoding="utf-8") as f:
        for i, log in enumerate(state["rolling_logs"]):
            f.write(f"--- RECENT LOG {i + 1} ---\n{log}\n\n")


def get_file_content(path, default=""):
    if not os.path.exists(path): return default
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
        return c if c.strip() else default


# =====================================================================
# COMMAND LOGIC
# =====================================================================

def cmd_write_text(state, args):
    text = args.get("text", "").strip()
    if not text: return "Error: No text provided in args."

    # REPETITION EXEMPTION: Compare against last written block
    if text == state.get("last_written_text", ""):
        error_msg = "REPETITION EXEMPTION: You tried to write the exact same text twice. Action blocked."
        print(f"⚠️  {error_msg}")
        return error_msg

    with open(BOOK_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n\n")

    state["last_written_text"] = text
    return f"Success: Wrote {len(text.split())} words."


def cmd_update_memory(state, args):
    new_fact = args.get("new_info", "")
    if not new_fact: return "Error: No new_info provided."
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"- {new_fact}\n")
    return "Success: Fact added to Recent Events in Memory."


def cmd_summarize_memory(state, args):
    """Highly optimized memory condensation."""
    current_memory = get_file_content(MEMORY_FILE)
    if "MASTER SUMMARY" in current_memory and len(current_memory.split()) < 300:
        return "Memory is already optimized. No need to summarize."

    # Extract the Master Plan to keep it safe from being overwritten
    plan_split = current_memory.split("RECENT EVENTS:")
    master_plan = plan_split[0] if len(plan_split) > 1 else "Master Plan Missing."
    events_to_summarize = plan_split[1] if len(plan_split) > 1 else current_memory

    prompt = f"Summarize these plot points into a dense 1-paragraph ongoing summary:\n{events_to_summarize}"
    response = ollama.generate(model='dolphin3:latest', prompt=prompt)
    summary = response['response'].strip()

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        f.write(f"{master_plan}\nRECENT EVENTS:\n- MASTER SUMMARY: {summary}\n")
    return "Success: Memory optimally compressed."


def cmd_create_character(state, args):
    name, desc, backstory = args.get("name"), args.get("description"), args.get("backstory")
    if not name: return "Error: Character name missing."
    chars = json.loads(get_file_content(CHARACTERS_FILE, "{}"))
    chars[name] = {"description": desc, "backstory": backstory}
    with open(CHARACTERS_FILE, "w", encoding="utf-8") as f:
        json.dump(chars, f, indent=4)
    return f"Success: Character '{name}' finalized."


def cmd_undo_last_action(state, args):
    if not state["history"]: return "Error: No history to undo."
    state["history"].pop()
    return "Success: Internal state reverted. Try a different approach."


def cmd_end_book(state, args):
    state["is_finished"] = True
    return "SUCCESS: BOOK COMPLETED."


COMMANDS = {
    "WRITE_TEXT": cmd_write_text,
    "UPDATE_MEMORY": cmd_update_memory,
    "SUMMARIZE_MEMORY": cmd_summarize_memory,
    "CREATE_CHARACTER": cmd_create_character,
    "UNDO_LAST": cmd_undo_last_action,
    "END_BOOK": cmd_end_book
}


# =====================================================================
# SYSTEM CORE
# =====================================================================

def main():
    state = {
        "prefs": {},
        "is_finished": False,
        "last_result": "System Started",
        "history": [],
        "rolling_logs": [],
        "last_written_text": ""
    }

    print("--- 📖 BOOK CONFIGURATION 📖 ---")
    for p in PREFERENCE_PROMPTS:
        state["prefs"][p["key"]] = input(f"{p['question']}: ")

    # Reset files
    for f in [BOOK_FILE, MEMORY_FILE, REASONING_FILE, LOGS_FILE]: open(f, "w", encoding="utf-8").close()
    with open(CHARACTERS_FILE, "w", encoding="utf-8") as f:
        json.dump({}, f)

    # --- STEP 1: AUTOMATIC PLANNING PHASE ---
    print(f"\n[System] Phase 1: Planning the {state['prefs']['length']}...")
    plan_prompt = f"""Based on these preferences: {state['prefs']}
Create a detailed Master Plan (Chapter-by-Chapter) paced for a {state['prefs']['length']}. 
Also create at least 3 detailed characters.
Output ONLY raw JSON format:
{{"plan": "Chapter 1: ... Chapter 2: ...", "characters": [{{"name": "...", "description": "...", "backstory": "..."}}]}}"""

    try:
        plan_res = ollama.generate(model='dolphin3:latest', prompt=plan_prompt, format='json')
        clean_json = extract_json(plan_res['response'])
        plan_data = json.loads(clean_json)

        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            f.write(
                f"=== MASTER PLAN ({state['prefs']['length']}) ===\n{plan_data.get('plan', 'No plan generated.')}\n\n=== RECENT EVENTS ===\n")

        for c in plan_data.get("characters", []):
            cmd_create_character(state, c)
        print("[System] Master plan and characters secured. Starting autonomous loop.\n")
    except Exception as e:
        print(f"[System] Planning phase JSON error: {e}. Generating default files.")
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            f.write("=== MASTER PLAN ===\nStandard start.\n\n=== RECENT EVENTS ===\n")

    # --- STEP 2: AUTONOMOUS LOOP ---
    loop_count = 1
    while not state["is_finished"]:
        # Data Gathering
        bible = get_file_content(MEMORY_FILE, "No memory.")
        chars = get_file_content(CHARACTERS_FILE, "{}")
        book = get_file_content(BOOK_FILE)[-3500:]  # Increased context window

        # Auto-Summarize trigger
        if len(bible.split()) > 800:
            print("[System] Memory file is getting large. Forcing auto-summary...")
            cmd_summarize_memory(state, {})
            bible = get_file_content(MEMORY_FILE)

        system_prompt = f"""You are an Autonomous AI Novelist writing a {state['prefs']['length']}.
TITLE: {state['prefs']['title']}
GENRE: {state['prefs']['genre']}
STYLE: {state['prefs']['style']}

=== MEMORY BIBLE ===
{bible}

=== CHARACTERS ===
{chars}

=== RECENT BOOK TEXT ===
...{book}

=== YOUR LAST RESULT ===
{state['last_result']}

RULES:
1. Progress the story according to the Master Plan.
2. DO NOT REPEAT phrases. If your last action was blocked due to repetition, change your text entirely.
3. Call UPDATE_MEMORY after major events.
4. When the Master Plan is fully written, call END_BOOK.

COMMAND SCHEMA (Must use this exact format):
- To write: {{"thought": "...", "command": "WRITE_TEXT", "args": {{"text": "Actual story paragraphs here..."}}}}
- To update memory: {{"thought": "...", "command": "UPDATE_MEMORY", "args": {{"new_info": "Plot fact..."}}}}
- To summarize memory: {{"thought": "...", "command": "SUMMARIZE_MEMORY", "args": {{}}}}
- To add character: {{"thought": "...", "command": "CREATE_CHARACTER", "args": {{"name": "...", "description": "...", "backstory": "..."}}}}
- To undo mistake: {{"thought": "...", "command": "UNDO_LAST", "args": {{}}}}
- To finish book: {{"thought": "...", "command": "END_BOOK", "args": {{}}}}

Output EXACTLY ONE JSON object."""

        try:
            response = ollama.generate(model='dolphin3:latest', system=system_prompt,
                                       prompt="Execute your next command.", format='json')
            clean_output = extract_json(response['response'])
            data = json.loads(clean_output)

            thought = data.get("thought", "Thinking...")
            cmd_name = data.get("command", "")
            args = data.get("args", {})

            if cmd_name in COMMANDS:
                result = COMMANDS[cmd_name](state, args)
                state["last_result"] = result

                # Update Logs
                log_entry = f"Loop {loop_count} | Cmd: {cmd_name}\nThought: {thought}\nResult: {result}"
                update_rolling_logs(state, log_entry)

                with open(REASONING_FILE, "a", encoding="utf-8") as f:
                    f.write(log_entry + "\n" + "=" * 40 + "\n")

                print(f"[{loop_count}] 🧠 {thought}\n      ⚡ {cmd_name} -> {result}\n")
            else:
                state["last_result"] = f"Error: Invalid command '{cmd_name}'"

            loop_count += 1
            time.sleep(1)

        except Exception as e:
            print(f"Warning: Failed to parse AI response. {e}")
            state["last_result"] = "JSON Error: Format your response perfectly as shown in the prompt."
            time.sleep(2)


if __name__ == "__main__":
    main()