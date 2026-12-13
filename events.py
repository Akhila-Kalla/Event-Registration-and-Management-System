"""Event management."""
import utils


def seats_left(data, event):
    # Calculated, never stored, so it cannot get out of step.
    used = utils.active_registrations(data, "event_id", event["id"])
    return event["max_seats"] - len(used)


def with_seats(data, events):
    return [{**e, "available": seats_left(data, e) if e["status"] == "Active" else 0}
            for e in events]


def create_event(data):
    event = {
        "id": utils.ask("Event ID", lambda v: utils.new_id(data["events"], v)),
        "name": utils.ask("Name"),
        "type": utils.ask("Type"),
        "date": utils.ask("Date (YYYY-MM-DD)", utils.event_date),
        "venue": utils.ask("Venue"),
        "max_seats": utils.ask("Maximum seats", utils.positive_int),
        "status": "Active",
    }
    data["events"].append(event)
    utils.save(data, "events")
    print("Event created.")


def view_events(data):
    utils.show(with_seats(data, data["events"]))


def search_events(data):
    found = utils.search(data["events"], utils.ask("Event ID or name"))
    utils.show(with_seats(data, found))


def update_event(data):
    event = utils.get(data, "events", utils.ask("Event ID"))
    if event["status"] == "Cancelled":
        raise ValueError("A cancelled event cannot be updated.")
    used = event["max_seats"] - seats_left(data, event)

    def seats(value):
        number = utils.positive_int(value)
        if number < used:
            raise ValueError(f"{used} seats are already booked.")
        return number

    changes = {
        "name": utils.ask("Name", current=event["name"]),
        "type": utils.ask("Type", current=event["type"]),
        "date": utils.ask("Date", utils.event_date, event["date"]),
        "venue": utils.ask("Venue", current=event["venue"]),
        "max_seats": utils.ask("Maximum seats", seats, event["max_seats"]),
    }
    event.update(changes)  # applied only after every answer is collected
    utils.save(data, "events")
    print("Event updated.")


def cancel_event(data, event_id=None):
    event = utils.get(data, "events", event_id or utils.ask("Event ID"))
    if event["status"] == "Cancelled":
        raise ValueError("Event is already cancelled.")
    event["status"] = "Cancelled"
    for registration in utils.active_registrations(data, "event_id", event["id"]):
        registration["status"] = "Cancelled"  # history is kept
    utils.save(data, "events")
    utils.save(data, "registrations")
    print("Event and its registrations cancelled.")


def check_seats(data):
    event = utils.get(data, "events", utils.ask("Event ID"))
    utils.show(with_seats(data, [event]))
