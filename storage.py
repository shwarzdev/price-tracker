import json
import os
from datetime import datetime
from config import STORAGE_FILE


def load_data():
    if not os.path.exists(STORAGE_FILE):
        return {"items": []}
    with open(STORAGE_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(STORAGE_FILE, "w") as f:
        json.dump(data, f, indent=2)


def add_item(url, selector, target_price, name=None):
    data = load_data()

    # check for dupes
    for item in data["items"]:
        if item["url"] == url:
            print(f"Already tracking {url}")
            return False

    item = {
        "id": _next_id(data),
        "name": name or url,
        "url": url,
        "selector": selector,
        "target_price": float(target_price),
        "added": datetime.now().isoformat(),
        "last_checked": None,
        "last_price": None,
        "history": [],
        "alerted": False,
    }
    data["items"].append(item)
    save_data(data)
    return True


def remove_item(item_id):
    data = load_data()
    before = len(data["items"])
    data["items"] = [i for i in data["items"] if i["id"] != item_id]
    if len(data["items"]) == before:
        return False
    save_data(data)
    return True


def update_price(item_id, price):
    data = load_data()
    for item in data["items"]:
        if item["id"] == item_id:
            item["last_price"] = price
            item["last_checked"] = datetime.now().isoformat()
            item["history"].append({
                "price": price,
                "timestamp": datetime.now().isoformat(),
            })
            # keep history from ballooning
            if len(item["history"]) > 500:
                item["history"] = item["history"][-500:]
            save_data(data)
            return True
    return False


def set_alerted(item_id, state=True):
    data = load_data()
    for item in data["items"]:
        if item["id"] == item_id:
            item["alerted"] = state
            save_data(data)
            return


def get_all_items():
    return load_data()["items"]


def _next_id(data):
    if not data["items"]:
        return 1
    return max(i["id"] for i in data["items"]) + 1
