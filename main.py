"""Entry point. Run: python main.py"""
import events as ev
import participants as pt
import registrations as rg
import utils
from reports import show_reports

EVENT_MENU = [("Create event", ev.create_event), ("View events", ev.view_events),
              ("Search events", ev.search_events), ("Update event", ev.update_event),
              ("Cancel event", ev.cancel_event), ("Check seats", ev.check_seats)]
PARTICIPANT_MENU = [("Register new participant", pt.add_participant),
                    ("View participants", pt.view_participants),
                    ("Search participants", pt.search_participants),
                    ("Update participant", pt.update_participant),
                    ("Cancel profile", pt.cancel_participant)]
REGISTRATION_MENU = [("Register for event", rg.register_menu),
                     ("View registrations", rg.view_registrations),
                     ("Participants of an event", rg.participants_of_event),
                     ("Events of a participant", rg.events_of_participant),
                     ("Check seats", rg.check_seats),
                     ("Cancel registration", rg.cancel_menu)]


def main():
    try:
        data = utils.load_all()
        while True:
            print("\n=== MAIN MENU ===\n1. Event Management\n2. Participant Management"
                  "\n3. Registration Management\n4. Reports\n5. Exit")
            choice = input("Choice: ").strip()
            if choice == "1":
                utils.menu("Events", EVENT_MENU, data)
            elif choice == "2":
                utils.menu("Participants", PARTICIPANT_MENU, data)
            elif choice == "3":
                utils.menu("Registrations", REGISTRATION_MENU, data)
            elif choice == "4":
                show_reports(data)
            elif choice == "5":
                break
            else:
                print("Invalid choice. Enter 1 to 5.")
    except (KeyboardInterrupt, EOFError):
        print()
    except OSError as error:
        print("File error:", error)
    print("Goodbye!")


if __name__ == "__main__":
    main()
