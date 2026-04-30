# Support Intelligence

Monitors your Zendesk support queue to flag frustrated customers and spot recurring issue patterns — before they become a flood.

Two agents run in a single pass over your ticket queue:
- **Frustration agent** — scores each ticket by mood (1–5) and flags urgent ones
- **Trend agent** — groups tickets by issue category to surface recurring patterns

A frustrated customer who is also part of a trend is surfaced as a higher priority than either signal alone.

## What you get

On startup and every hour after:
- A summary printed to your terminal
- The same summary posted to a Slack DM or channel (if you configure a webhook)

```
==================================================
  Support Intelligence — Start of Shift Briefing
==================================================
Tickets scanned: 42

TRENDS DETECTED:
  ⚠️  email delivery failure  (8 tickets)
  ⚠️  automation not triggering  (5 tickets)

FLAGGED TICKETS:
  🔴 Ticket #12345 [URGENT]
     Customer has been waiting 3 days with no resolution on failed email sends.
  😠 Ticket #12301
     Recurring automation trigger failure after recent plugin update.
==================================================
```

## Setup

**Prerequisites:** Python 3.9+, a Zendesk account with API access, an Anthropic API key.

```bash
git clone <repo-url>
cd agent
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and fill in your credentials:

| Variable | Where to find it |
|---|---|
| `ZENDESK_SUBDOMAIN` | Your Zendesk URL: `yoursubdomain.zendesk.com` |
| `ZENDESK_EMAIL` | Your Zendesk login email |
| `ZENDESK_API_TOKEN` | Zendesk Admin → Apps & Integrations → APIs → Zendesk API → Add Token |
| `ZENDESK_VIEW_1_ID` … `ZENDESK_VIEW_4_ID` | Open the view in Zendesk → check the URL: `.../agent/filters/123456789` — add one per queue you want monitored |
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `SLACK_WEBHOOK_URL` | Optional — [api.slack.com/apps](https://api.slack.com/apps) → Your App → Incoming Webhooks |

You only need to fill in the view IDs relevant to your queue. Any blank view IDs are skipped.

## Run

```bash
python3 main.py
```

The agent runs a full scan on startup, then checks for updated tickets every hour. Press `Ctrl+C` to stop.

## Customising your views

The default view names in `zendesk.py` are set up for MailPoet/WooCommerce queues. To use different views, edit the `self.views` dict in `zendesk.py`:

```python
self.views = {
    "My Queue Name": os.getenv("MY_VIEW_ENV_VAR"),
}
```

Then add the matching env var to `.env.example` and your `.env`.
