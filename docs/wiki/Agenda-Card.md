# Events & to-dos card

`custom:hapanel-agenda-card` shows calendar events and to-dos **only while they matter**: each entry appears a set time before it starts (or is due) and disappears a set time after it ends. When nothing is due the card hides itself. It works in the browser (the integration loads it on every Home Assistant page, from integration 3.2.2b4) and natively on the displays (from app 3.4.2b5).

## Add the card

1. Edit a dashboard › **Add card** › search for **HA Panel: Events & to-dos**.
2. Pick one or more **calendars** and/or **to-do lists**.
3. Set **Show from** (before start / due) and **Show until** (after end / due).

```yaml
type: custom:hapanel-agenda-card
title: Coming up
calendars:
  - calendar.family
  - entity: calendar.waste
    color: "#8bc34a"
todos:
  - todo.chores
show_before: { hours: 2 }     # from 2 h before the start
show_after: { minutes: 30 }   # until 30 min after the end
```

## Options

| Option | Default | Meaning |
|---|---|---|
| `calendars` | – | Calendar entities, as text or `{entity, color}` |
| `todos` | – | To-do list entities |
| `show_before` | `60` (min) | How long before the start (event) or due time (to-do) the entry appears |
| `show_after` | `0` | How long after the end (event) or due time (to-do) it stays |
| `until` | `end` | `start`: count `show_after` from the start of the event instead of its end |
| `todo_without_due` | `hide` | `show`: to-dos without due date are always listed |
| `keep_overdue` | `true` | Unfinished to-dos stay (marked *Overdue*) until they are done |
| `show_description` | `false` | Show the first two lines of the description |
| `hide_when_empty` | `true` | `false`: show *Nothing coming up* instead of hiding the card |
| `max_items` | `0` | Show at most this many entries (0 = all) |
| `days_ahead` | `7` | How far ahead events are loaded (1–60 days); raise it for long lead times |

Durations accept minutes (`90`), `HH:MM` (`01:30`), units (`1d 2h 30m`, also `t`/`std`) or the editor's `{days, hours, minutes}`.

A to-do with only a date counts as the whole day (from 00:00 to 24:00). All-day events do the same.

## Per entry: `[show …]` in the description

Put a line in the description of an event or to-do to override the card's times for that one entry (the line itself is not shown):

| Line | Effect |
|---|---|
| `[show -1d]` | from 1 day before the start |
| `[show -12h +1h]` | from 12 h before the start until 1 h after the end |
| `[show +2h]` | until 2 h after the end, start as set on the card |
| `[show always]` | always listed (also a to-do without due date) |

German works too: `[anzeige -1d +2h]`, `[anzeige immer]`.

**Example:** the waste calendar has *Paper* all day on Friday. With `[show -6h]` it appears Thursday at 18:00 and disappears Friday at midnight.

## Using it

- Tap an entry to open the calendar or list.
- Tap the box of a to-do to mark it done; it disappears.
- The card refreshes exactly when the next entry appears or disappears, not every minute (no load on the display).
