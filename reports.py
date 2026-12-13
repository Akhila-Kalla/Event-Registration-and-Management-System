"""Reports."""
from datetime import date

import utils
from events import seats_left


def show_reports(data):
    events = data["events"]
    active = [e for e in events if e["status"] == "Active"]
    upcoming = [e for e in active if e["date"] >= date.today().isoformat()]
    print("\nTotal events:", len(events))
    print("Active events:", len(active))
    print("Upcoming events:", len(upcoming))
    print("Cancelled events:", len(events) - len(active))
    print("Total participants (including cancelled):", len(data["participants"]))
    print("Active registrations:", len(utils.active_registrations(data)))

    print("\nEvent-wise registrations and seats:")
    for e in events:
        booked = len(utils.active_registrations(data, "event_id", e["id"]))
        left = seats_left(data, e) if e["status"] == "Active" else 0
        print(f"  {e['id']} {e['name']}: registered {booked}, available {left}")

    for title, wanted_full in (("Events with available seats", False),
                               ("Full events", True)):
        names = [e["name"] for e in upcoming
                 if (seats_left(data, e) <= 0) == wanted_full]
        print(f"{title}: {', '.join(names) or 'None'}")
