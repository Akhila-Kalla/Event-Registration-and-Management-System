"""Run: python -m unittest -v   (uses a temporary folder, not your data)"""
import tempfile
import unittest

import events
import registrations
import utils


class SystemTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(setattr, utils, "DATA_DIR", utils.DATA_DIR)
        utils.DATA_DIR = folder.name
        self.data = utils.load_all()
        self.data["events"].append({"id": "E1", "name": "Meet", "date": "2099-01-01",
                                    "max_seats": 1, "status": "Active"})
        for pid in ("P1", "P2"):
            self.data["participants"].append({"id": pid, "status": "Active"})
        for name in utils.NAMES:
            utils.save(self.data, name)

    def test_duplicate_ids(self):
        for name, value in (("events", "e1"), ("participants", "p1")):
            with self.assertRaises(ValueError):
                utils.new_id(self.data[name], value)

    def test_full_duplicate_cancel_and_restart(self):
        first = registrations.register(self.data, "P1", "E1")
        for pid in ("P1", "P2"):  # duplicate, then full
            with self.assertRaises(ValueError):
                registrations.register(self.data, pid, "E1")
        registrations.cancel(self.data, first["id"])
        with self.assertRaises(ValueError):
            registrations.cancel(self.data, first["id"])
        self.assertEqual(events.seats_left(self.data, self.data["events"][0]), 1)
        self.assertEqual(utils.load_all(), self.data)

    def test_cancelled_event(self):
        events.cancel_event(self.data, "E1")
        with self.assertRaises(ValueError):
            registrations.register(self.data, "P1", "E1")

    def test_invalid_input(self):
        cases = [(utils.email, "abc@"), (utils.mobile, "12345"),
                 (utils.event_date, "2099-02-30"), (utils.positive_int, "0"),
                 (utils.text, "")]
        for validator, value in cases:
            with self.assertRaises(ValueError):
                validator(value)


if __name__ == "__main__":
    unittest.main()
