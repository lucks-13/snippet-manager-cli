import json
import os
import sys
import subprocess
from datetime import datetime

if getattr(sys, "frozen", False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

data_file = os.path.join(base_dir, "snippets.json")

def copy_to_clipboard(text):
    try:
        subprocess.run(["clip"], input = text, text = True, encoding = "utf-8", check = True)
        return True
    except OSError:
        return False

def normalize_entry(entry):
    if isinstance(entry, str):
        return {"text" : entry, "tag" : "general", "updated_at" : ""}
    if isinstance(entry, dict):
        return {
            "text" : str(entry.get("text", "")),
            "tag" : str(entry.get("tag", "general")),
            "updated_at" : str(entry.get("updated_at", ""))
        }
    return {"text" : "", "tag" : "general", "updated_at" : ""}

def load_data():
    if not os.path.exists(data_file):
        return {}
    try:
        with open(data_file, "r", encoding = "utf-8") as file:
            data = json.load(file)
            if not isinstance(data, dict):
                return {}
            return {name : normalize_entry(val) for name, val in data.items()}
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

def parse_save_args(raw_args):
    tag = "general"
    parts = []
    i = 0
    while i < len(raw_args):
        if raw_args[i] == "--tag" and i + 1 < len(raw_args):
            tag = raw_args[i + 1].strip() or "general"
            i += 2
        else:
            parts.append(raw_args[i])
            i += 1
    return " ".join(parts).strip(), tag

def show_help():
    print("Snippet Manager")
    print("snip menu => Open interactive menu")
    print('snip save <name> "<text>" [--tag <tag>] => Save a snippet')
    print("snip get <name> => Show a saved snippet")
    print('snip edit <name> ["<new text>"] [--tag <tag>] => Update a snippet')
    print("snip rename <old_name> <new_name> => Rename a saved snippet")
    print("snip list [--tag <tag>] => List saved snippets")
    print("snip search <word> => Find matching snippets")
    print("snip delete <name> => Remove a saved snippet")
    print("snip export <file.json> => Save a backup file")
    print("snip import <file.json> => Load snippets from a backup file")
    print("snip help => To Show this guide")

def run_menu():
    while True:
        data = load_data()
        print("\nSnippet Menu")
        print("1. Get snippet ( copies to clipboard )")
        print("2. Save snippet")
        print("3. List snippets")
        print("4. Search snippets")
        print("5. Edit snippet")
        print("6. Delete snippet")
        print("7. Exit")
        choice = input("Choose ( 1- 7 ) : ").strip()
        if choice == "1":
            name = input("Snippet name : ").strip()
            if name in data:
                snip_text = data[name]["text"]
                print(snip_text)
                if copy_to_clipboard(snip_text):
                    print("( Copied to clipboard )")
            else:
                print(f'No snippet found named "{name}".')
        elif choice == "2":
            name = input("Snippet name : ").strip()
            if not name:
                print("Name cannot be empty.")
                continue
            if name in data:
                overwrite = input(f'Snippet "{name}" already exists. Overwrite ? (y/n) : ').strip().lower()
                if overwrite not in ("y", "yes"):
                    print("Cancelled.")
                    continue
            text = input("Snippet text : ").strip()
            if not text:
                print("Snippet text cannot be empty.")
                continue
            tag = input("Tag ( press enter for general ) : ").strip() or "general"
            data[name] = {
                "text" : text,
                "tag" : tag,
                "updated_at" : datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            if save_data(data):
                print(f'Saved snippet "{name}".')
        elif choice == "3":
            if not data:
                print("No snippets saved yet.")
            else:
                print("Saved snippets : ")
                for name, info in data.items():
                    print(f" - {name} [{info['tag']}]")
        elif choice == "4":
            query = input("Search word : ").strip().lower()
            if not query:
                print("Please enter a search word.")
                continue
            matches = [
                (name, info) for name, info in data.items()
                if query in name.lower() or query in info["text"].lower() or query in info["tag"].lower()
            ]
            if not matches:
                print(f'No snippets matching "{query}".')
            else:
                print("Matching snippets : ")
                for name, info in matches:
                    print(f" - {name} [{info['tag']}]")
        elif choice == "5":
            name = input("Snippet name to edit : ").strip()
            if name not in data:
                print(f'No snippet found named "{name}".')
                continue
            current = data[name]
            entered = input("New text ( press enter to keep current ) : ").strip()
            new_text = entered if entered else current["text"]
            entered_tag = input("New tag ( press enter to keep current ) : ").strip()
            new_tag = entered_tag if entered_tag else current["tag"]
            data[name] = {
                "text" : new_text,
                "tag" : new_tag,
                "updated_at" : datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            if save_data(data):
                print(f'Updated snippet "{name}".')
        elif choice == "6":
            name = input("Snippet name to delete : ").strip()
            if name in data:
                del data[name]
                if save_data(data):
                    print(f'Deleted snippet "{name}".')
            else:
                print(f'No snippet found named "{name}".')
        elif choice == "7":
            break
        else:
            print("Invalid choice. Enter 1 - 7.")

def main():
    args = sys.argv[1:]
    if not args or args[0].lower() in ("help", "-h", "--help"):
        show_help()
        return
    command = args[0].lower()
    if command == "menu":
        run_menu()
        return
    data = load_data()
    if command == "save":
        if len(args) < 2:
            print('Please enter a snippet name. Example : snip save greeting "Hello there!"')
            return
        name = args[1]
        if name in data:
            choice = input(f'Snippet "{name}" already exists. Overwrite ? (y/n) : ').strip().lower()
            if choice not in ("y", "yes"):
                print("Cancelled.")
                return
        text, tag = parse_save_args(args[2:])
        if not text:
            text = input("Enter snippet text : ").strip()
            if not text:
                print("Snippet text cannot be empty.")
                return
        data[name] = {
            "text" : text,
            "tag" : tag,
            "updated_at" : datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        if save_data(data):
            print(f'Saved snippet "{name}".')
    elif command == "get":
        if len(args) < 2:
            print("Please enter a snippet name. Example : snip get greeting")
            return
        name = args[1]
        if name in data:
            snip_text = data[name]["text"]
            print(snip_text)
            if copy_to_clipboard(snip_text):
                print("( Copied to clipboard )")
        else:
            print(f'No snippet found named "{name}".')
    elif command == "edit":
        if len(args) < 2:
            print("Please enter a snippet name to edit. Example : snip edit greeting")
            return
        name = args[1]
        if name not in data:
            print(f'No snippet found named "{name}".')
            return
        current = data[name]
        new_text = current["text"]
        new_tag = current["tag"]
        has_tag_flag = "--tag" in args[2:]
        parsed_text, parsed_tag = parse_save_args(args[2:])
        if parsed_text:
            new_text = parsed_text
        elif len(args) == 2:
            entered = input(f"New text (press Enter to keep current) : ").strip()
            if entered:
                new_text = entered
        if has_tag_flag:
            new_tag = parsed_tag
        data[name] = {
            "text" : new_text,
            "tag" : new_tag,
            "updated_at" : datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        if save_data(data):
            print(f'Updated snippet "{name}".')
    elif command == "list":
        if not data:
            print("No snippets saved yet.")
            return
        filter_tag = None
        if len(args) >= 3 and args[1] == "--tag":
            filter_tag = args[2].strip().lower()
        items = [
            (name, info) for name, info in data.items()
            if not filter_tag or info["tag"].lower() == filter_tag
        ]
        if not items:
            print("No matching snippets found.")
            return
        print("Saved snippets : ")
        for name, info in items:
            print(f" - {name} [{info['tag']}]")
    elif command == "search":
        if len(args) < 2:
            print("Please enter a word to search. Example : snip search hello")
            return
        query = " ".join(args[1:]).strip().lower()
        matches = [
            (name, info) for name, info in data.items()
            if query in name.lower() or query in info["text"].lower() or query in info["tag"].lower()
        ]
        if not matches:
            print(f'No snippets matching "{query}".')
            return
        print("Matching snippets : ")
        for name, info in matches:
            print(f" - {name} [{info['tag']}]")
    elif command == "export":
        if len(args) < 2:
            print("Please enter a file name to export to. Example : snip export backup.json")
            return
        target = args[1]
        if not os.path.isabs(target):
            target = os.path.join(os.getcwd(), target)
        try:
            with open(target, "w", encoding = "utf-8") as file:
                json.dump(data, file, indent = 2, ensure_ascii = False)
            print(f'Exported {len(data)} snippet(s) to "{target}".')
        except OSError:
            print("Error : Could not write export file.")
    elif command == "import":
        if len(args) < 2:
            print("Please enter a file name to import from. Example : snip import backup.json")
            return
        source = args[1]
        if not os.path.isabs(source):
            source = os.path.join(os.getcwd(), source)
        if not os.path.exists(source):
            print(f'File not found : "{source}".')
            return
        try:
            with open(source, "r", encoding = "utf-8") as file:
                imported_raw = json.load(file)
            if not isinstance(imported_raw, dict):
                print("Error : Backup file format is not valid.")
                return
            added = 0
            skipped = 0
            for name, raw_val in imported_raw.items():
                if name in data:
                    choice = input(f'Snippet "{name}" already exists. Overwrite ? (y/n) : ').strip().lower()
                    if choice not in ("y", "yes"):
                        skipped += 1
                        continue
                data[name] = normalize_entry(raw_val)
                added += 1
            if save_data(data):
                print(f"Imported {added} snippet(s), skipped {skipped}.")
        except (json.JSONDecodeError, OSError):
            print("Error : Could not read import file.")
    elif command == "rename":
        if len(args) < 3:
            print("Please provide old and new names. Example : snip rename old_name new_name")
            return
        old_name = args[1]
        new_name = args[2].strip()
        if old_name not in data:
            print(f'No snippet found named "{old_name}".')
            return
        if not new_name:
            print("New snippet name cannot be empty.")
            return
        if old_name == new_name:
            print("Old and new names are the same.")
            return
        if new_name in data:
            choice = input(f'Snippet "{new_name}" already exists. Overwrite ? (y/n) : ').strip().lower()
            if choice not in ("y", "yes"):
                print("Cancelled.")
                return
        entry = dict(data[old_name])
        entry["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        data[new_name] = entry
        del data[old_name]
        if save_data(data):
            print(f'Renamed snippet "{old_name}" to "{new_name}".')
    elif command == "delete":
        if len(args) < 2:
            print("Please enter a snippet name to delete. Example : snip delete greeting")
            return
        name = args[1]
        if name in data:
            del data[name]
            if save_data(data):
                print(f'Deleted snippet "{name}".')
        else:
            print(f'No snippet found named "{name}".')
    else:
        print(f'Unknown command "{args[0]}". Type "snip help" to see available commands.')

if __name__ == "__main__":
    main()