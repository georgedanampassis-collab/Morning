# Hotel Morning Routine — Claude Code Template

A Claude Code template for hotel GMs and owners. Connect it to your Cloudbeds account and Gmail, and every morning it checks your emails, reviews your upcoming bookings, flags anything that needs attention, and tells you exactly what to focus on — before your first coffee.

Setup takes about 45 minutes. After that, just say **"good morning"** in Claude Code.

---

## What it does each morning

1. **Triages every inbox** — reads all your email accounts, classifies each message (booking inquiry, OTA notification, supplier, urgent, ignorable), and surfaces action items first
2. **Checks Cloudbeds** — pulls the next 7 days of reservations and flags real problems: unassigned rooms, unconfirmed bookings, tight same-day turnarounds
3. **Reviews your calendar** — check-ins, check-outs, deliveries, contractor visits, anything scheduled for today
4. **Shows your task list** — reads your Google Sheet task tracker, grouped by status and priority
5. **Recommends what to act on** — three specific things to focus on today, based on what it found
6. **Updates tasks with you** — you tell it what's changed, it writes it back to the sheet

The whole check-in takes under 2 minutes to read.

---

## What you need

- [Claude Code](https://claude.ai/code) installed and running
- A [Cloudbeds](https://www.cloudbeds.com) account with API access
- Gmail (one or more accounts) for email triage
- A Google account for Sheets and Calendar
- Python 3 installed on your machine
- A terminal (Mac Terminal, Windows Command Prompt, or similar)

No prior coding experience needed. The setup prompt walks you through every step.

---

## Getting started

**Step 1.** Download or clone this repository and open the folder in Claude Code.

```bash
git clone https://github.com/th1-ai/hotel-morning-routine-template.git
cd hotel-morning-routine-template
```

**Step 2.** Open `SETUP_PROMPT.md`, copy the entire contents, and paste it into the Claude Code chat.

Claude will guide you through the rest — no guessing, no skipped steps. It will interview you about your hotel, fill in your context files, connect your accounts, and run the morning routine for the first time.

---

## File structure

```
hotel-morning-routine-template/
│
├── SETUP_PROMPT.md              # Start here — paste this into Claude Code
├── CLAUDE.md                    # Claude's operating instructions
├── CLAUDE.local.md              # Your personal overrides (not committed to git)
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
│
├── context/
│   ├── me.md                    # About you — filled in during setup
│   └── work.md                  # Your hotel, email accounts, team — filled in during setup
│
├── tools/
│   ├── cloudbeds_api.py         # Cloudbeds API wrapper
│   └── gws_account.py           # Google Workspace account switcher
│
└── .claude/
    ├── settings.json            # Claude Code tool permissions
    ├── agents/
    │   └── email-triage.md      # Sub-agent: checks and classifies all inboxes
    └── skills/morning-routine/
        └── SKILL.md             # The morning routine skill definition
```

---

## How setup works

The setup prompt runs in 5 phases:

| Phase | What happens |
|-------|-------------|
| 1. Learn about your hotel | Claude interviews you — name, role, property, email accounts, team |
| 2. Fill in context files | Claude writes `context/me.md` and `context/work.md` from your answers |
| 3. Technical setup | Python environment, Cloudbeds API key, Google OAuth, email authentication |
| 4. First morning routine | Run it live for the first time |
| 5. Personalization | Claude saves your preferences to memory so it improves over time |

Each phase completes fully before moving to the next. You confirm at every step.

---

## Running the morning routine

Once set up, just open Claude Code in this folder and say:

> "Good morning"

That's it. Claude knows what to do.

You can also trigger it with: "daily check", "what's on today", or "let's do the morning routine".

---

## Guardrails

Claude will never:
- Send emails — it creates drafts only, you send them
- Modify or delete booking records in Cloudbeds
- Update task statuses without your confirmation

---

## Notes

- Built for **Cloudbeds** as the PMS. The pattern could be adapted for other PMS platforms with an API.
- Google Workspace is used for Gmail, Calendar, and Sheets via the [GWS CLI](https://github.com/googleworkspace/cli).
- Claude Code maintains persistent memory across sessions — the assistant gets more useful the more you use it.
- `CLAUDE.local.md` is your personal overrides file. It's excluded from git and stays on your machine.

---

## About

Built by [Piers Thackray](https://www.linkedin.com/in/piersthackray/) at [TH1.ai](https://th1.ai) — AI automation for independent hotels.

Questions or issues: open a GitHub issue or comment on the original LinkedIn post.
