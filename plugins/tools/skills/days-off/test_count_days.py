import unittest

from count_days import classify, event_dates


def ev(start, end, summary="Out of office"):
    return {
        "summary": summary,
        "start": {"dateTime": start},
        "end": {"dateTime": end},
    }


class TestClassify(unittest.TestCase):
    def test_midnight_to_midnight_is_full(self):
        self.assertEqual(
            classify(ev("2037-03-05T00:00:00+03:00", "2037-03-06T00:00:00+03:00")),
            "full",
        )

    def test_timed_within_a_day_is_partial(self):
        self.assertEqual(
            classify(ev("2037-04-29T09:00:00+03:00", "2037-04-29T13:00:00+03:00")),
            "partial",
        )


class TestEventDates(unittest.TestCase):
    def test_one_day_absence_is_one_date(self):
        # The exclusive-end trap: this is 5 March only, not 5 and 6.
        self.assertEqual(
            event_dates(ev("2037-03-05T00:00:00+03:00", "2037-03-06T00:00:00+03:00")),
            ["2037-03-05"],
        )

    def test_multi_day_absence_excludes_end_date(self):
        self.assertEqual(
            event_dates(ev("2037-07-13T00:00:00+03:00", "2037-07-15T00:00:00+03:00")),
            ["2037-07-13", "2037-07-14"],
        )

    def test_partial_event_yields_no_dates(self):
        self.assertEqual(
            event_dates(ev("2037-04-29T09:00:00+03:00", "2037-04-29T13:00:00+03:00")),
            [],
        )

    def test_range_spanning_a_month_boundary(self):
        self.assertEqual(
            event_dates(ev("2037-09-29T00:00:00+03:00", "2037-10-02T00:00:00+03:00")),
            ["2037-09-29", "2037-09-30", "2037-10-01"],
        )


from count_days import working_dates

MON_FRI = [0, 1, 2, 3, 4]
# A schedule other than Monday-Friday.
TUE_SAT = [1, 2, 3, 4, 5]


class TestWorkingDates(unittest.TestCase):
    def test_thursday_to_tuesday_drops_the_weekend(self):
        # 2037-09-10 is a Thursday; range runs Thu, Fri, Sat, Sun, Mon.
        dates = ["2037-09-10", "2037-09-11", "2037-09-12", "2037-09-13", "2037-09-14"]
        self.assertEqual(
            working_dates(dates, MON_FRI, []),
            ["2037-09-10", "2037-09-11", "2037-09-14"],
        )

    def test_same_range_for_a_saturday_worker(self):
        dates = ["2037-09-10", "2037-09-11", "2037-09-12", "2037-09-13", "2037-09-14"]
        self.assertEqual(
            working_dates(dates, TUE_SAT, []),
            ["2037-09-10", "2037-09-11", "2037-09-12"],
        )

    def test_a_holiday_inside_the_range_is_dropped(self):
        dates = ["2037-08-17", "2037-08-18", "2037-08-19"]
        self.assertEqual(
            working_dates(dates, MON_FRI, ["2037-08-17"]),
            ["2037-08-18", "2037-08-19"],
        )

    def test_duplicate_holidays_on_one_date_drop_one_day(self):
        # 25 March carries two public holidays in Greece. 2037-03-25 is a Wednesday.
        dates = ["2037-03-24", "2037-03-25", "2037-03-26"]
        self.assertEqual(
            working_dates(dates, MON_FRI, ["2037-03-25", "2037-03-25"]),
            ["2037-03-24", "2037-03-26"],
        )


from count_days import tally


class TestEventListing(unittest.TestCase):
    def test_every_event_is_listed_once_in_date_order(self):
        payload = {
            "period": {"start": "2037-07-01", "end": "2037-07-31"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev(
                            "2037-07-22T10:00:00+03:00",
                            "2037-07-22T13:00:00+03:00",
                            "Appointment",
                        ),
                        ev(
                            "2037-07-10T00:00:00+03:00",
                            "2037-07-16T00:00:00+03:00",
                            "Vacation",
                        ),
                        ev(
                            "2037-07-02T09:00:00+03:00",
                            "2037-07-02T12:00:00+03:00",
                            "Errand",
                        ),
                    ],
                }
            ],
        }
        events = tally(payload)["people"][0]["events"]
        self.assertEqual(
            [(e["date"], e["summary"], e["counted"]) for e in events],
            [
                ("2037-07-02", "Errand", False),
                ("2037-07-10", "Vacation", True),
                ("2037-07-22", "Appointment", False),
            ],
        )

    def test_a_listed_full_event_carries_its_span_and_a_partial_its_hours(self):
        payload = {
            "period": {"start": "2037-07-01", "end": "2037-07-31"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev(
                            "2037-07-10T00:00:00+03:00",
                            "2037-07-16T00:00:00+03:00",
                            "Vacation",
                        ),
                        ev(
                            "2037-07-02T09:00:00+03:00",
                            "2037-07-02T12:00:00+03:00",
                            "Errand",
                        ),
                    ],
                }
            ],
        }
        events = tally(payload)["people"][0]["events"]
        self.assertEqual(
            events[0],
            {
                "date": "2037-07-02",
                "summary": "Errand",
                "counted": False,
                "kind": "partial",
                "from": "09:00",
                "to": "12:00",
            },
        )
        self.assertEqual(
            events[1],
            {
                "date": "2037-07-10",
                "summary": "Vacation",
                "counted": True,
                "kind": "full",
                "until": "2037-07-15",
            },
        )


class TestTally(unittest.TestCase):
    def test_overlapping_events_count_a_shared_date_once(self):
        # Two adjacent single-day absences: 16 and 17 July, not three days.
        payload = {
            "period": {"start": "2037-07-01", "end": "2037-07-31"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev("2037-07-16T00:00:00+03:00", "2037-07-17T00:00:00+03:00"),
                        ev("2037-07-17T00:00:00+03:00", "2037-07-18T00:00:00+03:00"),
                    ],
                }
            ],
        }
        person = tally(payload)["people"][0]
        self.assertEqual(person["days"], 2)
        self.assertEqual(person["dates"], ["2037-07-16", "2037-07-17"])

    def test_range_crossing_the_month_end_is_clipped(self):
        # 29 Sept -> 6 Oct, asked for September: 29 and 30 only (both weekdays).
        payload = {
            "period": {"start": "2037-09-01", "end": "2037-09-30"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev("2037-09-29T00:00:00+03:00", "2037-10-06T00:00:00+03:00")
                    ],
                }
            ],
        }
        person = tally(payload)["people"][0]
        self.assertEqual(person["dates"], ["2037-09-29", "2037-09-30"])

    def test_partial_events_are_listed_but_not_counted(self):
        payload = {
            "period": {"start": "2037-09-01", "end": "2037-09-30"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev(
                            "2037-09-08T10:00:00+03:00",
                            "2037-09-08T14:30:00+03:00",
                            "Out of office (Elsewhere)",
                        )
                    ],
                }
            ],
        }
        person = tally(payload)["people"][0]
        self.assertEqual(person["days"], 0)
        self.assertEqual(
            person["partial_events"],
            [
                {
                    "summary": "Out of office (Elsewhere)",
                    "date": "2037-09-08",
                    "from": "10:00",
                    "to": "14:30",
                }
            ],
        )

    def test_counted_events_carry_their_titles(self):
        payload = {
            "period": {"start": "2037-09-01", "end": "2037-09-30"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev(
                            "2037-09-10T00:00:00+03:00",
                            "2037-09-12T00:00:00+03:00",
                            "Vacation",
                        )
                    ],
                }
            ],
        }
        person = tally(payload)["people"][0]
        self.assertEqual(
            person["counted_events"],
            [{"summary": "Vacation", "start": "2037-09-10", "end": "2037-09-11"}],
        )

    def test_long_absence_ending_late_evening_counts_in_every_month(self):
        # A multi-week absence ending at 23:00, crossing a month end and the
        # end of summer time. Counting only midnight-to-midnight events as
        # leave reported 0 days for the second month and left the absence out
        # of that month's listing.
        absence = ev(
            "2037-09-24T00:00:00+03:00", "2037-10-27T23:00:00+02:00"
        )

        def month(start, end):
            return tally(
                {
                    "period": {"start": start, "end": end},
                    "holidays": ["2037-10-28"],
                    "people": [
                        {"email": "a@example.com", "workdays": MON_FRI, "events": [absence]}
                    ],
                }
            )["people"][0]

        october = month("2037-10-01", "2037-10-31")
        self.assertEqual(october["days"], 19)
        self.assertEqual(october["dates"][0], "2037-10-01")
        self.assertEqual(october["dates"][-1], "2037-10-27")
        self.assertEqual(
            [(e["date"], e["counted"]) for e in october["events"]],
            [("2037-10-01", True)],
        )

        september = month("2037-09-01", "2037-09-30")
        self.assertEqual(
            september["dates"],
            ["2037-09-24", "2037-09-25", "2037-09-28", "2037-09-29", "2037-09-30"],
        )

    def test_a_partial_event_outside_the_period_is_dropped(self):
        payload = {
            "period": {"start": "2037-09-01", "end": "2037-09-30"},
            "holidays": [],
            "people": [
                {
                    "email": "a@example.com",
                    "workdays": MON_FRI,
                    "events": [
                        ev("2037-08-08T10:00:00+03:00", "2037-08-08T14:00:00+03:00")
                    ],
                }
            ],
        }
        person = tally(payload)["people"][0]
        self.assertEqual(person["partial_events"], [])


import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "evals", "fixtures", "sample-month.json")
SCRIPT = os.path.join(HERE, "count_days.py")


class TestFixtureEndToEnd(unittest.TestCase):
    def test_fixture_matches_the_hand_worked_answer(self):
        out = subprocess.run(
            [sys.executable, SCRIPT, "--fixture", FIXTURE],
            capture_output=True,
            text=True,
            check=True,
        )
        result = json.loads(out.stdout)
        by_email = {p["email"]: p for p in result["people"]}

        a = by_email["person-a@example.com"]
        self.assertEqual(a["dates"], ["2026-09-10", "2026-09-11"])
        self.assertEqual(a["days"], 2)
        self.assertEqual(len(a["partial_events"]), 1)

        b = by_email["person-b@example.com"]
        self.assertEqual(b["dates"], ["2026-09-29", "2026-09-30"])
        self.assertEqual(b["days"], 2)

    def test_stdin_and_fixture_agree(self):
        with open(FIXTURE) as fh:
            payload = fh.read()
        piped = subprocess.run(
            [sys.executable, SCRIPT],
            input=payload,
            capture_output=True,
            text=True,
            check=True,
        )
        filed = subprocess.run(
            [sys.executable, SCRIPT, "--fixture", FIXTURE],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(piped.stdout, filed.stdout)


if __name__ == "__main__":
    unittest.main()
