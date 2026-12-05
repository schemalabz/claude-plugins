"""Turn Google Calendar out-of-office events into per-person day counts.

Pure arithmetic: no network, no credentials. Input is JSON on stdin or via
--fixture; output is JSON on stdout.

Shape decides whether an event is leave, never the title. Titles are free
text in any language, and an out-of-office event can mean "working from
elsewhere today" rather than leave at all.
"""

from datetime import date, datetime, timedelta


def _parse(stamp):
    """Parse an ISO 8601 timestamp from the Calendar API."""
    return datetime.fromisoformat(stamp)


def _at_midnight(moment):
    return (moment.hour, moment.minute, moment.second) == (0, 0, 0)


def _last_date(end):
    """The last date an absence covers.

    An end at exactly 00:00 is EXCLUSIVE: 2037-03-05T00:00 -> 2037-03-06T00:00
    is one day off, not two. Any other end time means that date was covered too,
    and dropping it undercounts.
    """
    if _at_midnight(end):
        return end.date() - timedelta(days=1)
    return end.date()


def classify(event):
    """Return "full" for a whole-day absence, "partial" otherwise.

    An absence that covers more than one date, or a whole date midnight to
    midnight, is leave. A timed event within a single date -- an appointment,
    an errand, an afternoon working from another location -- is partial and is
    never counted.
    """
    start = _parse(event["start"]["dateTime"])
    end = _parse(event["end"]["dateTime"])
    if end <= start:
        return "partial"
    if _at_midnight(start) and _at_midnight(end):
        return "full"
    if _last_date(end) > start.date():
        return "full"
    return "partial"


def event_dates(event):
    """Dates covered by a whole-day absence, as YYYY-MM-DD strings."""
    if classify(event) != "full":
        return []
    start = _parse(event["start"]["dateTime"]).date()
    last = _last_date(_parse(event["end"]["dateTime"]))
    out = []
    cursor = start
    while cursor <= last:
        out.append(cursor.isoformat())
        cursor += timedelta(days=1)
    return out


DEFAULT_WORKDAYS = [0, 1, 2, 3, 4]  # Monday=0 .. Sunday=6


def working_dates(dates, workdays, holidays):
    """Keep only the dates the person would otherwise have worked.

    Holidays are compared as a set: 25 March carries two Greek public holidays
    on one date, and deducting per holiday would remove the day twice.
    """
    off = set(holidays)
    return [
        d
        for d in dates
        if date.fromisoformat(d).weekday() in workdays and d not in off
    ]


def _in_period(iso_date, period):
    return period["start"] <= iso_date <= period["end"]


def _listing(counted, partial):
    """Every out-of-office event in the period, in date order.

    The report shows each event on its own line rather than a per-person
    summary, so an entry that is not really leave stays visible instead of
    disappearing into a bucket. Nothing here is aggregated.
    """
    rows = [
        {
            "date": e["start"],
            "summary": e["summary"],
            "counted": True,
            "kind": "full",
            "until": e["end"],
        }
        for e in counted
    ]
    rows += [
        {
            "date": e["date"],
            "summary": e["summary"],
            "counted": False,
            "kind": "partial",
            "from": e["from"],
            "to": e["to"],
        }
        for e in partial
    ]
    return sorted(rows, key=lambda r: (r["date"], r["summary"]))


def tally(payload):
    """Per-person leave for the period.

    Dates are unioned before counting: two absences that share a date are one
    day off, not two.
    """
    period = payload["period"]
    holidays = payload.get("holidays", [])
    people = []

    for person in payload["people"]:
        workdays = person.get("workdays", DEFAULT_WORKDAYS)
        counted, partial, dates = [], [], set()

        for event in person["events"]:
            if classify(event) == "partial":
                start = _parse(event["start"]["dateTime"])
                end = _parse(event["end"]["dateTime"])
                if _in_period(start.date().isoformat(), period):
                    partial.append(
                        {
                            "summary": event.get("summary", ""),
                            "date": start.date().isoformat(),
                            "from": start.strftime("%H:%M"),
                            "to": end.strftime("%H:%M"),
                        }
                    )
                continue

            covered = [d for d in event_dates(event) if _in_period(d, period)]
            if not covered:
                continue
            dates.update(covered)
            counted.append(
                {
                    "summary": event.get("summary", ""),
                    "start": covered[0],
                    "end": covered[-1],
                }
            )

        kept = working_dates(sorted(dates), workdays, holidays)
        people.append(
            {
                "email": person["email"],
                "days": len(kept),
                "dates": kept,
                "events": _listing(counted, partial),
                "counted_events": counted,
                "partial_events": partial,
            }
        )

    return {"period": period, "people": people}


def main(argv):
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixture",
        help="read the payload from this file instead of stdin",
    )
    args = parser.parse_args(argv)

    if args.fixture:
        with open(args.fixture) as fh:
            payload = json.load(fh)
    else:
        payload = json.load(sys.stdin)

    json.dump(tally(payload), sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
