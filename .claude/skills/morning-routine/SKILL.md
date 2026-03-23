# Skill: Morning Routine

Daily morning check-in — triage emails, check bookings, review tasks, surface what needs attention today.

## Trigger

User says "morning", "good morning", "let's do the morning routine", "daily check", "what's on today", or similar.

## Before You Start

Read `context/work.md` to get:
- Email account aliases (for email triage)
- Cloudbeds Property ID (or use `CLOUDBEDS_PROPERTY_ID` from `.env`)
- Task Tracker Sheet ID (or use `TASK_SHEET_ID` from `.env`)
- Primary calendar account alias

## Process

### 1. Check Emails

Use the **email-triage agent** (`.claude/agents/email-triage.md`) to check all inboxes for unread emails since yesterday.

```
Launch email-triage agent with today's date.
```

Present the agent's summary. If any booking inquiries are found, flag them for follow-up.

### 2. Check Calendar

Pull today's agenda from Google Calendar using the primary account alias from `context/work.md`:

```bash
.venv/bin/python3 tools/gws_account.py {primary_alias} -- gws calendar +agenda
```

Surface anything scheduled for today:
- Guest check-ins / check-outs
- Meetings or calls
- Deliveries or contractor visits
- Reminders or deadlines

If nothing is on the calendar, say "Calendar is clear today."

### 3. PMS Health Check

Run a quick check on Cloudbeds for issues that need attention:

```python
import os
from tools.cloudbeds_api import CloudbedsAPI
from dotenv import load_dotenv
load_dotenv()

api = CloudbedsAPI()
property_id = os.getenv("CLOUDBEDS_PROPERTY_ID")

# Check upcoming reservations (next 7 days) for issues
from datetime import date, timedelta
today = date.today().isoformat()
week_out = (date.today() + timedelta(days=7)).isoformat()
res = api.get_reservations(property_id, checkInFrom=today, checkInTo=week_out, status='confirmed,not_confirmed')
```

Flag any of these:
- **Unassigned rooms** — reservations with no room assigned
- **Unusual guest counts** — large parties that may need extra prep
- **Not confirmed** status — reservations that haven't been confirmed yet
- **Same-day check-in with same-day checkout** — tight turnarounds
- **Overlapping room assignments** — two reservations in the same room with no gap

Present as:
```
### PMS Flags
- {issue description} — {reservation name, dates}
```
Or "PMS looks clean — no issues" if everything checks out.

### 4. Review Task Sheet

Read the Task Tracker from Google Sheets:

```bash
SHEET_ID=$(grep TASK_SHEET_ID .env | cut -d= -f2)
.venv/bin/python3 tools/gws_account.py {primary_alias} -- gws sheets spreadsheets values get --params "{\"spreadsheetId\": \"$SHEET_ID\", \"range\": \"Tasks!A1:H50\"}"
```

Or read `TASK_SHEET_ID` from `.env` directly and pass it in.

Present tasks grouped by status:
- **In Progress** — what's actively being worked on
- **Urgent/High priority open items** — what should be tackled today
- **Recently completed** — quick wins from yesterday

### 5. Surface Recommendations

Based on emails + tasks, recommend what the owner should focus on today. Be specific:
- "Guest inquiry from yesterday hasn't been replied to — follow up?"
- "Check-in tomorrow for 6 guests — prep team alerted?"
- "Invoice from supplier still unpaid — action needed?"

### 6. Update Tasks Together

Ask the owner:
- Any new tasks to add?
- Any status updates on existing tasks?
- Anything to reprioritize?

Apply changes to the Google Sheet:

```bash
.venv/bin/python3 tools/gws_account.py {primary_alias} -- gws sheets spreadsheets values update --params '{"spreadsheetId": "{SHEET_ID}", "range": "Tasks!{range}", "valueInputOption": "USER_ENTERED"}' --json '{"values": [...]}'
```

### 7. Web Research (if needed)

If any task requires online research (finding suppliers, checking prices, looking up services), use the **web-research agent** if available, or ask the owner to research it themselves.

## Task Sheet Structure

| Column | Content |
|--------|---------|
| A | Task description |
| B | Category (Revenue, Property, Maintenance, Staff, Operations, Marketing, Other) |
| C | Priority (Urgent, High, Medium, Low) |
| D | Status (Open, In Progress, Done, Blocked, Waiting) |
| E | Owner (your name, staff name, etc.) |
| F | Due Date (YYYY-MM-DD or blank) |
| G | Notes (latest update, context) |
| H | Date Added (YYYY-MM-DD) |

## Output Format

Keep it scannable. Example:

```
## Morning Check-in — {date}

### Emails
{email triage summary or "All clear"}

### Calendar
{today's events or "Calendar is clear today"}

### PMS Flags
{issues or "PMS looks clean — no issues"}

### Tasks — In Progress
- {task} — {status note}

### Today's Focus
1. {recommended action}
2. {recommended action}
3. {recommended action}

### Any updates?
{prompt for owner to add/change tasks}
```

## Guardrails

- Never send emails — only create drafts
- Never modify task statuses without confirming with the owner
- Use cost-efficient agents for research subtasks
- Keep the whole routine under 2 minutes — respect the owner's time
