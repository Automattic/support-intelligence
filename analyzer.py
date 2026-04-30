import json
import os
import anthropic

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a support ticket analyzer for WooCommerce and MailPoet.
Analyze the given support ticket and return a JSON object with exactly these fields:
- mood_score: integer 1-5 (1=very satisfied, 3=neutral, 5=very frustrated or angry)
- category: short issue label (e.g. "automation not triggering", "email delivery failure", "payment declined", "shipping not updating", "setup help", "billing question", "plugin conflict")
- is_urgent: boolean (true if customer is at breaking point, threatening to leave, or ticket is long with no resolution)
- summary: one sentence describing the issue

Return ONLY valid JSON. No explanation, no markdown."""


def analyze_ticket(ticket: dict) -> dict:
    description = ticket.get("description", "")[:1500]
    subject = ticket.get("subject", "No subject")
    view = ticket.get("_view", "unknown")
    created = ticket.get("created_at", "")
    updated = ticket.get("updated_at", "")
    comment_count = ticket.get("comment_count", 0)

    user_message = f"""Subject: {subject}
Queue: {view}
Created: {created}
Updated: {updated}
Reply count: {comment_count}

Description:
{description}"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_message}],
    )

    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
