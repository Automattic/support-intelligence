import os
import requests


MOOD_ICONS = {1: "😊", 2: "🙂", 3: "😐", 4: "😠", 5: "🔴"}


def format_report(frustrated: list, trends: list, total_scanned: int, scan_type: str) -> str:
    lines = [f"\n{'='*50}", f"  Support Intelligence — {scan_type}", f"{'='*50}"]
    lines.append(f"Tickets scanned: {total_scanned}\n")

    if trends:
        lines.append("TRENDS DETECTED:")
        for t in sorted(trends, key=lambda x: x["count"], reverse=True):
            lines.append(f"  ⚠️  {t['category']}  ({t['count']} tickets)")
        lines.append("")

    if frustrated:
        lines.append("FLAGGED TICKETS:")
        for t in sorted(frustrated, key=lambda x: x["mood_score"], reverse=True):
            icon = MOOD_ICONS.get(t["mood_score"], "❓")
            urgent = " [URGENT]" if t.get("is_urgent") else ""
            lines.append(f"  {icon} Ticket #{t['ticket_id']}{urgent}")
            lines.append(f"     {t.get('summary', '')}")
        lines.append("")

    if not trends and not frustrated:
        lines.append("✅ Queue looks healthy — no trends or frustrated customers detected.")

    lines.append("=" * 50)
    return "\n".join(lines)


def print_report(message: str):
    print(message)


def send_slack(message: str):
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return
    requests.post(webhook_url, json={"text": f"```{message}```"})
