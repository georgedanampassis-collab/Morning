# [HOTEL NAME] — Business Overview

## Property

- **Property name:** [HOTEL NAME]
- **Cloudbeds Property ID:** [FIND IN: Cloudbeds → Admin → Properties → click your property → check the URL, e.g. .../property/123456789]
- **Room count:** [NUMBER OF ROOMS]
- **Location:** [CITY, COUNTRY]
- **Type:** [e.g., boutique hotel, B&B, villa rental, resort]

## Email Accounts

List every email account you want checked in the morning routine. Each needs an **alias** — a short nickname used in commands.

| Alias | Email Address | Used For |
|-------|--------------|----------|
| main | [your-main@hotel.com] | General enquiries, supplier comms, admin |
| bookings | [bookings@hotel.com] | Guest booking enquiries |

Add or remove rows as needed.

> The alias is used in commands like: `.venv/bin/python3 tools/gws_account.py main -- gws gmail +triage`
> Token files are stored at `~/.config/gws/{alias}.json`

## Primary Calendar Account

- **Alias:** main
- *(Change to whichever alias holds the calendar you want checked each morning)*

## Task Tracker

- **Sheet ID:** [CREATED DURING SETUP — paste your Google Sheet ID here after setup is complete]
- **Sheet name:** Tasks
- **Columns:** Task | Category | Priority | Status | Owner | Due Date | Notes | Date Added

## Tools & Systems

| Tool | Purpose |
|------|---------|
| Cloudbeds | PMS — bookings, channel manager (Booking.com, Airbnb, etc.) |
| Google Workspace | Email, Calendar, Sheets |
| Claude Code | AI morning routine assistant |

## Team

| Name | Role | Notes |
|------|------|-------|
| [NAME] | [ROLE] | [e.g., "Handles check-ins and breakfast"] |

*(Update this as your team changes. Claude uses this to understand who to assign tasks to and who's responsible for what.)*

## Revenue & Goals

- **Primary revenue:** [e.g., hotel rooms, villa rentals, events]
- **Key goal this year:** [e.g., "Hit €X revenue", "Improve occupancy to X%"]
