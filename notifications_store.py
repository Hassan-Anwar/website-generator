"""Persistent notifications store — reads/writes notifications.json."""

import os
import json
import uuid
import datetime

NOTIF_FILE = os.path.join(os.path.dirname(__file__), "notifications.json")


def load() -> list:
    if not os.path.exists(NOTIF_FILE):
        return []
    try:
        with open(NOTIF_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save(notifications: list) -> None:
    with open(NOTIF_FILE, "w", encoding="utf-8") as f:
        json.dump(notifications[:100], f, indent=2)


def add(type_: str, title: str, message: str, link: str = "") -> dict:
    n = {
        "id": str(uuid.uuid4())[:8],
        "type": type_,
        "title": title,
        "message": message,
        "link": link,
        "read": False,
        "date": datetime.datetime.now().isoformat(),
    }
    items = load()
    items.insert(0, n)
    save(items)
    return n


def mark_read(notif_id: str) -> None:
    items = load()
    for n in items:
        if n.get("id") == notif_id:
            n["read"] = True
    save(items)


def mark_all_read() -> None:
    items = load()
    for n in items:
        n["read"] = True
    save(items)


def delete(notif_id: str) -> None:
    items = [n for n in load() if n.get("id") != notif_id]
    save(items)


def unread_count() -> int:
    return sum(1 for n in load() if not n.get("read"))
