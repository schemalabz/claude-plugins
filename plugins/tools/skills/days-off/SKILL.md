---
name: days-off
description: Use when someone needs a report of the leave team members took in a month — the accountant's monthly request, "how many days off did X take", "who was away in September". Reads Google Calendar out-of-office events.
---

# Monthly leave report

The accountant needs each month's leave at the start of the next one. Everyone records
absences as Google Calendar **out-of-office** events on their own calendar, and Workspace
sharing makes all of them readable. This skill counts them.

**Never write to a calendar.** This skill only reads.

## Step 0 — Make sure Google Calendar is connected

Run this every time; on a machine that is already set up it costs one call.

Look for the Google Calendar connector's `list_calendars` and `list_events` tools (they may be
deferred — search for them before concluding they are missing).

**Tools present** → call `list_calendars`. If it works, go to Step 1. If it fails with an
authentication error, the connector is installed but signed out: if a connector-suggestion
tool is available (`suggest_connectors`), call it with the failing server's id so the operator
gets a reconnect button; otherwise tell them to type `/mcp` and sign in to Google Calendar.

**Tools absent** → this is a first run. Do not continue, and do not try to work around it.
Guide the operator through connecting:

1. If a connector registry is available (`search_mcp_registry`), search it for `calendar`
   and, for the Google Calendar result, call `suggest_connectors(uuids=["<its directoryUuid>"])`
   — that shows a **Connect** button in the chat. Otherwise: claude.ai → **Settings → Connectors** → Google Calendar →
   **Connect**. Either way, sign in with the **work** Google account, not a personal one.
2. Google then asks what to grant. Tell them, before they click:
   - ✅ **View events on all your calendars** — needed: this is how leave is read
   - ✅ **See and download any calendar you can access** — needed: this is what reaches
     colleagues' calendars, not just their own
   - ⬜ **See, edit, share, and permanently delete…** — **leave unchecked**; this skill only
     reads, and granting write means a mistake could change a colleague's calendar
3. Ask them to say when it is done, then confirm with `list_calendars`. A connector added in
   another window may only appear in a new session — if the tools still are not there, say so
   and suggest starting a fresh session.

Use their own work account. There is no shared service account, and none is needed: everyone
in the Workspace can already read everyone's calendar.

Also check `python3 --version` works; the counting in Step 5 needs it.

## Step 1 — Roster

Call `list_calendars`. Keep the entries whose id is a person's address on the operator's own
work domain; drop holiday calendars, resource calendars (`@resource.calendar.google.com`),
shared calendars (`@group.calendar.google.com`) and any personal non-domain address.

**`list_calendars` returns only the calendars in the operator's own Google Calendar list**, not
everyone in the Workspace. On a first run that may be just the operator. So show the list and
ask whether anyone is missing. A missing colleague does not need to be added to the list —
`list_events` reads any Workspace calendar by its address — so just take the address and
include it. (If they want it to show up next time, Google Calendar → **Other calendars → + →
Subscribe to calendar**.)

Someone who joined or left mid-month still belongs in the report — and someone who has left
may no longer appear in any list. Ask.

## Step 2 — Working days

Default is Monday–Friday, but schedules differ from person to person.

Read `~/.config/schemalabz/days-off.json` if it exists:

```json
{ "workdays": { "someone@example.com": [1, 2, 3, 4, 5] } }
```

Weekday numbers are Monday=0 … Sunday=6.

For anyone in the roster with no entry, ask: *"Default is Mon–Fri. Does anyone work different
days?"* Write the answers back to that file. **Never put this file in the repo** — it holds
personal schedules and this repo is public.

The cache is a convenience, not a source of truth. The roster always comes from the Workspace.

## Step 3 — Holidays

Fetch the Greek public holidays for every year the period touches:

```bash
curl -s https://date.nager.at/api/v3/PublicHolidays/2026/GR
```

Keep entries whose `types` include `Public`. Show the ones falling inside the period and ask
whether the company observes them all — some teams work days the state does not.

Pass them to the script as ISO date strings. Duplicates are fine: 25 March carries two
holidays on one date, and the script deducts against a set.

## Step 4 — Fetch the events

Per person in the roster:

```
list_events(
  calendarId = "<their address>",
  eventType  = ["OUT_OF_OFFICE"],
  startTime  = "<period start>T00:00:00",
  endTime    = "<period end>T23:59:59",
  timeZone   = "Europe/Athens",
  orderBy    = "startTime",
  pageSize   = 250,
)
```

Use `timeZone` rather than a fixed offset: Greece is `+03:00` in summer and `+02:00` in winter,
and a summer offset on a winter month ends the window an hour early.

The API returns every event that **overlaps** the window, so an absence that began last month
is included without widening anything. Do not filter results by start date; the script
clips to the period. If a response carries `nextPageToken`, fetch the next page.

**Check the response carries event details.** If `accessRole` is `freeBusyReader`, or events
come back without `summary`, the calendar is shared free/busy only and the real answer is
unknown. Say so and
stop. Reporting zero days off when you cannot see the data is the worst possible outcome.

## Step 5 — Count

Never count by hand or in your head. Exclusive end boundaries, overlapping events, per-person
schedules and movable holidays are where this goes silently wrong, and an accountant acts on
the number.

`count_days.py` sits next to this file, in the skill's base directory — not in the operator's
working directory. Run it by its full path. Build the payload and pipe it in:

```bash
python3 "<skill base directory>/count_days.py" <<'JSON'
{"period": {"start": "2026-09-01", "end": "2026-09-30"},
 "holidays": ["2026-09-14"],
 "people": [{"email": "someone@example.com",
             "workdays": [0,1,2,3,4],
             "events": [ ... events exactly as the connector returned them ... ]}]}
JSON
```

Pass events through unmodified — the script reads `summary`, `start.dateTime` and
`end.dateTime`.

## Step 6 — Report

Greek summary for the accountant:

```markdown
## Άδειες <Μήνας> <Έτος>

| Άτομο | Ημέρες |
|---|---|
| <όνομα> | 2 |
```

Then, beneath it, **one chronological list per person of every out-of-office event in the
period** — counted and not counted together, each on its own line. Use the script's `events`
array, which is already in date order; do not re-sort or merge by hand.

```markdown
### <όνομα> — 4 ημέρες

| Date | Event | Counted |
|---|---|---|
| 2 Jul | Out of office (09:00–12:00) | — |
| 10–15 Jul | Vacation | ✅ 10, 11, 14, 15 |
| 22 Jul | Out of office (10:00–13:00) | — |
```

Show the title of every event, and never aggregate the uncounted ones into a total. A line
per event is what lets someone notice that an entry is a lunch, an appointment or a
day worked from another location — the rules cannot tell, and a summary count would hide it.

Uncounted events are timed ones within a single date: appointments, errands, an afternoon worked
elsewhere. Mark them plainly as not counted rather than omitting them. An absence that covers
more than one date is leave whatever its end time: its last date counts unless the end is
exactly 00:00.

## Step 7 — Ask what type each absence was

The accountant may book leave differently by type. In Greece, sick leave, marriage leave,
military leave and student exam leave are each separate from annual leave, yet an
out-of-office event looks the same whichever it is. The data cannot tell them apart, and
this skill never guesses from titles — they are free text and not standardised.

So ask, once, at the end: list the counted absences with their titles and dates, and ask the
operator which, if any, were not annual leave — and what they were instead. Put the answer in
the report as a type next to each absence. Unanswered means annual leave; say so in the
report rather than leaving it implied.

If titles ever follow a convention, this step can read it instead of asking. Until
then, asking is more honest than guessing.

## What this skill does not do

- **Classify by title.** Titles are free text in any language, and an out-of-office event
  can mean "working from elsewhere today". A keyword rule would
  miscount silently, which is the worst failure mode for a number someone acts on.
- **Count half days.** Partial absences are surfaced, never quantified.
- **Run on a schedule.** Someone runs it when the accountant asks.

## Testing without a calendar

```bash
cd plugins/tools/skills/days-off
python3 -m unittest test_count_days -v
python3 count_days.py --fixture evals/fixtures/sample-month.json
```

The fixture is synthetic, and its hand-worked answer is recorded in `evals/evals.json`. Real
absence data never enters this public repo.
