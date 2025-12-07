import json
from datetime import datetime

ENCYCLOPEDIA_FILE = "encyclopedia.json"
HISTORY_FILE = "history.txt"

history = []

def load_encyclopedia():
    try:
        with open(ENCYCLOPEDIA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_to_encyclopedia(entry):
    enc = load_encyclopedia()
    enc.append(entry)
    with open(ENCYCLOPEDIA_FILE, "w", encoding="utf-8") as f:
        json.dump(enc, f, ensure_ascii=False, indent=2)

def add_history(item):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append({"timestamp": timestamp, "action": item})

def save_history():
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ Could not save history: {e}")

def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
