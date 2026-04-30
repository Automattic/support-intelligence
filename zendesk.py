import os
import time
import requests
from datetime import datetime

RATE_LIMIT_BUFFER = 100


class ZendeskClient:
    def __init__(self):
        subdomain = os.getenv("ZENDESK_SUBDOMAIN")
        email = os.getenv("ZENDESK_EMAIL")
        token = os.getenv("ZENDESK_API_TOKEN")
        self.base_url = f"https://{subdomain}.zendesk.com/api/v2"
        self.auth = (f"{email}/token", token)
        self.views = {
            "MailPoet Happiness": os.getenv("MAILPOET_HAPPINESS_VIEW_ID"),
            "MailPoet Banned Users and Abuse": os.getenv("MAILPOET_BANNED_ABUSE_VIEW_ID"),
            "WooPayments": os.getenv("WOOPAYMENTS_VIEW_ID"),
            "Shipping": os.getenv("SHIPPING_VIEW_ID"),
        }

    def _get(self, url: str) -> dict:
        response = requests.get(url, auth=self.auth)
        response.raise_for_status()
        remaining = int(response.headers.get("X-Rate-Limit-Remaining", 700))
        if remaining < RATE_LIMIT_BUFFER:
            wait = 60 - (remaining / 700 * 60)
            print(f"  Rate limit buffer reached ({remaining} remaining), waiting {wait:.0f}s...")
            time.sleep(wait)
        return response.json()

    def get_tickets_from_view(self, view_id: str, view_name: str) -> list:
        tickets = []
        url = f"{self.base_url}/views/{view_id}/tickets.json"
        while url:
            data = self._get(url)
            for ticket in data.get("tickets", []):
                ticket["_view"] = view_name
            tickets.extend(data.get("tickets", []))
            url = data.get("next_page")
        return tickets

    def get_all_tickets(self) -> list:
        all_tickets = []
        for view_name, view_id in self.views.items():
            if view_id:
                all_tickets.extend(self.get_tickets_from_view(view_id, view_name))
        return all_tickets

    def get_updated_tickets(self, since: datetime) -> list:
        all_tickets = self.get_all_tickets()
        since_str = since.isoformat()
        return [t for t in all_tickets if t.get("updated_at", "") > since_str]
