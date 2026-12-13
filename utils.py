"""Shared helpers: JSON storage, validation, input and menus."""
import json
import os
import re
from datetime import datetime, date

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
NAMES = ("events", "participants", "registrations")


# ---------- File handling ----------
def file_path(name):
    return os.path.join(DATA_DIR, name + ".json")


def save(data, name):
    """Write a temp file first, so a crash cannot leave a half-written file."""
    temp = file_path(name) + ".tmp"
    with open(temp, "w", encoding="utf-8") as file:
        json.dump(data[name], file, indent=4)
    os.replace(temp, file_path(name))


def load_all():
    data = {}
    for name in NAMES:
        path = file_path(name)
        try:
            with open(path, encoding="utf-8") as file:
                data[name] = json.load(file)
            if not isinstance(data[name], list):
                raise ValueError("expected a list")
        except FileNotFoundError:
            data[name] = []
            save(data, name)
        except ValueError:  # includes invalid JSON
            backup = path + datetime.now().strftime(".%Y%m%d%H%M%S.bad")
            os.replace(path, backup)  # keep the damaged file for recovery
            print(f"Warning: {name}.json was invalid. Saved as {backup}")
            data[name] = []
            save(data, name)
    return data


# ---------- Validators: return a clean value or raise ValueError ----------
def text(value):
    if not value:
        raise ValueError("This field cannot be empty.")
    return value


def record_id(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("ID may contain only letters, digits, - and _.")
    return value.upper()


def email(value):
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}", value):
        raise ValueError("Invalid email. Example: name@example.com")
    return value.lower()


def mobile(value):
    if not re.fullmatch(r"[6-9][0-9]{9}", value):
        raise ValueError("Enter 10 digits starting with 6, 7, 8 or 9.")
    return value


def event_date(value):
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError
        day = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Enter a real date as YYYY-MM-DD.")
    if day < date.today():
        raise ValueError("Event date cannot be in the past.")
    return value


def positive_int(value):
    if not re.fullmatch(r"[0-9]+", value) or int(value) == 0:
        raise ValueError("Enter a whole number greater than 0.")
    return int(value)


# ---------- Record helpers ----------
def find(records, wanted_id):
    for record in records:
        if record["id"] == wanted_id.upper():
            return record
    return None


def get(data, name, wanted_id):
    record = find(data[name], wanted_id)
    if record is None:
        raise ValueError(f"No record in {name} with ID '{wanted_id}'.")
    return record


def new_id(records, value):
    value = record_id(value)
    if find(records, value):
        raise ValueError(f"ID {value} already exists.")
    return value


def search(records, term):
    term = term.lower()
    return [r for r in records
            if term == r["id"].lower() or term in r["name"].lower()]


def active_registrations(data, key=None, value=None):
    """Active registrations, optionally filtered by event_id/participant_id."""
    return [r for r in data["registrations"]
            if r["status"] == "Active" and (key is None or r[key] == value)]


# ---------- Console input and output ----------
def ask(prompt, validator=text, current=None):
    """Repeat until valid. Blank keeps 'current'; 'back' abandons."""
    while True:
        hint = f" [{current}]" if current is not None else ""
        value = input(f"{prompt}{hint}: ").strip()
        if value.lower() == "back":
            raise ValueError("Operation abandoned.")
        if not value and current is not None:
            return current
        try:
            return validator(value)
        except ValueError as error:
            print("  Error:", error)


def show(records):
    if not records:
        print("No records found.")
    for record in records:
        print(" | ".join(f"{k}: {v}" for k, v in record.items()))


def menu(title, options, data):
    while True:
        print(f"\n--- {title} (type 'back' at a prompt to abandon) ---")
        for number, (label, _) in enumerate(options, 1):
            print(f"{number}. {label}")
        print("0. Back")
        choice = input("Choice: ").strip()
        if choice == "0":
            return
        if choice not in [str(n) for n in range(1, len(options) + 1)]:
            print("Invalid choice. Try again.")
            continue
        try:
            options[int(choice) - 1][1](data)
        except ValueError as error:
            print("Error:", error)
