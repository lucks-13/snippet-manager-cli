import json
import os
import sys

data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets.json")

def load_data():
    if not os.path.exists(data_file):
        return {}
    try:
        with open(data_file, "r", encoding = "utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        print("Notice : Saved snippets file could not be read. Starting fresh.")
        return {}

def save_data(data):
    try:
        with open(data_file, "w", encoding = "utf-8") as file:
            json.dump(data, file, indent = 2, ensure_ascii = False)
        return True
    except OSError:
        print("Error : Could not save your snippets to disk.")
        return False

def show_help():
    print("Snippet Manager")
    print('snip save <name> "<text>" => Save a snippet')
    print("snip get <name> => Show a saved snippet")
    print("snip list => list all saved snippet names")
    print()