"""Participant management."""
import utils


def add_participant(data):
    person = {
        "id": utils.ask("Participant ID",
                        lambda v: utils.new_id(data["participants"], v)),
        "name": utils.ask("Name"),
        "email": utils.ask("Email", utils.email),
        "mobile": utils.ask("Mobile", utils.mobile),
        "status": "Active",
    }
    data["participants"].append(person)
    utils.save(data, "participants")
    print("Participant added.")


def view_participants(data):
    utils.show(data["participants"])


def search_participants(data):
    term = utils.ask("Participant ID or name")
    utils.show(utils.search(data["participants"], term))


def get_active(data, participant_id):
    person = utils.get(data, "participants", participant_id)
    if person["status"] == "Cancelled":
        raise ValueError("This participant profile is cancelled.")
    return person


def update_participant(data):
    person = get_active(data, utils.ask("Participant ID"))
    changes = {
        "name": utils.ask("Name", current=person["name"]),
        "email": utils.ask("Email", utils.email, person["email"]),
        "mobile": utils.ask("Mobile", utils.mobile, person["mobile"]),
    }
    person.update(changes)
    utils.save(data, "participants")
    print("Participant updated.")


def cancel_participant(data, participant_id=None):
    person = get_active(data, participant_id or utils.ask("Participant ID"))
    person["status"] = "Cancelled"
    for registration in utils.active_registrations(data, "participant_id", person["id"]):
        registration["status"] = "Cancelled"
    utils.save(data, "participants")
    utils.save(data, "registrations")
    print("Profile and its registrations cancelled.")
