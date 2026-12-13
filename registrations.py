"""Registration management."""
import uuid
from datetime import date

import utils
from events import seats_left, check_seats
from participants import get_active


def register(data, participant_id, event_id):
    """Apply every business rule, then save the registration."""
    person = get_active(data, participant_id)
    event = utils.get(data, "events", event_id)
    if event["status"] == "Cancelled":
        raise ValueError("This event is cancelled.")
    if event["date"] < date.today().isoformat():
        raise ValueError("This event has already taken place.")
    for r in utils.active_registrations(data, "event_id", event["id"]):
        if r["participant_id"] == person["id"]:
            raise ValueError("Participant is already registered for this event.")
    if seats_left(data, event) <= 0:
        raise ValueError("Event is full.")

    new = "R" + uuid.uuid4().hex[:8].upper()
    while utils.find(data["registrations"], new):
        new = "R" + uuid.uuid4().hex[:8].upper()
    registration = {"id": new, "participant_id": person["id"],
                    "event_id": event["id"], "date": date.today().isoformat(),
                    "status": "Active"}
    data["registrations"].append(registration)
    utils.save(data, "registrations")
    return registration


def cancel(data, registration_id):
    registration = utils.get(data, "registrations", registration_id)
    if registration["status"] == "Cancelled":
        raise ValueError("Registration is already cancelled.")
    registration["status"] = "Cancelled"  # this frees exactly one seat
    utils.save(data, "registrations")


def register_menu(data):
    result = register(data, utils.ask("Participant ID"), utils.ask("Event ID"))
    print("Registered. Registration ID:", result["id"])


def cancel_menu(data):
    cancel(data, utils.ask("Registration ID"))
    print("Registration cancelled.")


def view_registrations(data):
    utils.show(data["registrations"])


def participants_of_event(data):
    event = utils.get(data, "events", utils.ask("Event ID"))
    rows = utils.active_registrations(data, "event_id", event["id"])
    utils.show([utils.get(data, "participants", r["participant_id"]) for r in rows])


def events_of_participant(data):
    person = utils.get(data, "participants", utils.ask("Participant ID"))
    rows = utils.active_registrations(data, "participant_id", person["id"])
    utils.show([utils.get(data, "events", r["event_id"]) for r in rows])
