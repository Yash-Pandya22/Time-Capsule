"""Time Capsule - Letters to Your Future Self (Version 1: single file, JSON storage)."""
import json
from datetime import date, datetime

DATA_FILE = "capsules.json"
DATE_FORMAT = "%d-%m-%Y"


def today():
    """Current date. The lock is checked against this every time, never against a stored flag."""
    return date.today()


class Capsule:
    def __init__(self, title, message, unlock_date):
        self.title = title
        self.message = message
        self.unlock_date = unlock_date          # datetime.date

    def is_ready(self):
        return today() >= self.unlock_date

    def days_left(self):
        return (self.unlock_date - today()).days

    def status(self):
        return "Ready" if self.is_ready() else "Locked"

    def to_dict(self):
        return {"title": self.title, "message": self.message,
                "unlock_date": self.unlock_date.strftime(DATE_FORMAT)}

    @staticmethod
    def from_dict(data):
        unlock = datetime.strptime(data["unlock_date"], DATE_FORMAT).date()
        return Capsule(data["title"], data["message"], unlock)


def load_capsules():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            records = json.load(f)
    except FileNotFoundError:
        print("No saved capsules found. Starting fresh.")
        return []
    except (json.JSONDecodeError, OSError):
        print("Saved file could not be read. Starting fresh.")
        return []

    capsules = []
    for record in records:
        try:
            capsules.append(Capsule.from_dict(record))
        except (KeyError, ValueError, TypeError):
            print("Skipped one damaged capsule in the file.")
    print(f"Loaded {len(capsules)} capsule(s).")
    return capsules


def save_capsules(capsules):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in capsules], f, indent=4)
    except OSError as error:
        print("Could not save capsules:", error)


def find_capsule(capsules, title):
    for capsule in capsules:
        if capsule.title.lower() == title.lower():
            return capsule
    return None


def create_capsule(capsules):
    while True:
        title = input("Enter title: ").strip()
        if title == "":
            print("Title cannot be empty.")
        elif find_capsule(capsules, title) is not None:
            print("A capsule with this title already exists. Choose another title.")
        else:
            break

    while True:
        message = input("Enter message: ").strip()
        if message != "":
            break
        print("Message cannot be empty.")

    while True:
        text = input("Enter unlock date (DD-MM-YYYY): ").strip()
        try:
            unlock = datetime.strptime(text, DATE_FORMAT).date()
        except ValueError:
            print("Invalid date. Use DD-MM-YYYY, for example 15-01-2027.")
            continue
        if unlock < today():
            print("The unlock date cannot be in the past.")
        else:
            break

    capsules.append(Capsule(title, message, unlock))
    save_capsules(capsules)
    print("Capsule sealed.")


def view_capsules(capsules):
    if not capsules:
        print("No capsules yet.")
        return
    print(f"{'No.':<4}{'Title':<30}{'Unlock date':<13}Status")
    for number, capsule in enumerate(capsules, start=1):
        print(f"{number:<4}{capsule.title:<30}{capsule.unlock_date.strftime(DATE_FORMAT):<13}{capsule.status()}")


def open_capsule(capsules):
    title = input("Enter title: ").strip()
    capsule = find_capsule(capsules, title)
    if capsule is None:
        print("No capsule found with that title.")
    elif capsule.is_ready():
        print(f"--- {capsule.title} ---")
        print(capsule.message)
    else:
        days = capsule.days_left()
        print(f"This capsule is locked. Come back in {days} day{'s' if days != 1 else ''}.")


def next_to_unlock(capsules):
    nearest = None
    for capsule in capsules:
        if not capsule.is_ready():
            if nearest is None or capsule.unlock_date < nearest.unlock_date:
                nearest = capsule
    if nearest is None:
        print("No locked capsules right now.")
    else:
        days = nearest.days_left()
        print(f"Next to unlock: {nearest.title} on {nearest.unlock_date.strftime(DATE_FORMAT)} "
              f"({days} day{'s' if days != 1 else ''} to go).")


def main():
    capsules = load_capsules()
    while True:
        print("\n===== TIME CAPSULE =====")
        print("1. Create a capsule")
        print("2. View all capsules")
        print("3. Open a capsule")
        print("4. Next capsule to unlock")
        print("5. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            create_capsule(capsules)
        elif choice == "2":
            view_capsules(capsules)
        elif choice == "3":
            open_capsule(capsules)
        elif choice == "4":
            next_to_unlock(capsules)
        elif choice == "5":
            save_capsules(capsules)
            print("Capsules saved. Goodbye!")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
