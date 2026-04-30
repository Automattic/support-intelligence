import json
import os
from datetime import datetime
from typing import Optional

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "memory_log.json")
TREND_THRESHOLD = 5


def _load() -> dict:
    if not os.path.exists(MEMORY_FILE):
        return {
            "last_full_scan": None,
            "last_incremental_scan": None,
            "issue_counts": {},
            "processed_tickets": {},
        }
    with open(MEMORY_FILE) as f:
        return json.load(f)


def _save(data: dict):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)


def update_ticket(ticket_id: str, analysis: dict):
    data = _load()
    previous = data["processed_tickets"].get(ticket_id, {})

    if previous.get("category") and previous["category"] != analysis["category"]:
        data["issue_counts"][previous["category"]] = max(
            0, data["issue_counts"].get(previous["category"], 1) - 1
        )

    category = analysis["category"]
    data["issue_counts"][category] = data["issue_counts"].get(category, 0) + 1

    data["processed_tickets"][ticket_id] = {
        "mood_score": analysis["mood_score"],
        "category": category,
        "is_urgent": analysis["is_urgent"],
        "summary": analysis["summary"],
        "last_seen": datetime.utcnow().isoformat(),
    }
    _save(data)


def get_trends() -> list:
    data = _load()
    return [
        {"category": cat, "count": count}
        for cat, count in data["issue_counts"].items()
        if count >= TREND_THRESHOLD
    ]


def get_frustrated_tickets() -> list:
    data = _load()
    return [
        {"ticket_id": tid, **info}
        for tid, info in data["processed_tickets"].items()
        if info.get("mood_score", 0) >= 4 or info.get("is_urgent")
    ]


def get_last_run_time(run_type: str = "incremental") -> Optional[datetime]:
    data = _load()
    key = f"last_{run_type}_scan"
    value = data.get(key)
    return datetime.fromisoformat(value) if value else None


def set_last_run_time(run_type: str = "incremental"):
    data = _load()
    data[f"last_{run_type}_scan"] = datetime.utcnow().isoformat()
    _save(data)
