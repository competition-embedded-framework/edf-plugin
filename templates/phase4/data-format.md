# Data file format specification — v[ ]

The interface between firmware, software and any future analysis tool. Must stay consistent with
the data dictionary of DAT v[ ].

## File type

Delimited text / ASAM MDF / other: __ — why: __ . Transmitted format = stored format? __ .

## Header (minimum)

| Field | Content | Example |
|---|---|---|
| Session | Unique ID that does not depend on the clock | S0127 (module's session counter) |
| Start date and time | ISO 8601 with time zone | 2026-11-28T14:05:00-03:00 |
| Vehicle and event | Vehicle, place, type of session | [vehicle]; track practice |
| Versions | Board revision, firmware and software versions | board rev B; firmware 1.2.0 |
| Channels | Name, unit, rate, resolution, source module per channel | engine_rpm; rpm; 100 Hz; 1 rpm; MOD-01 |
| Time base | Reference (UTC), timestamp unit, source of time (RTC, GNSS, network) | UTC, ns; time from RTC |
| Notes | Driver, track conditions, incidents | free text |

## Body

Column/record layout, timestamp column, handling of missing samples (flag, not fake values), file
segmentation and naming, behaviour on power cut.

## Version history

| Version | Date | Change | DAT version |
|---|---|---|---|
