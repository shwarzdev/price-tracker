import time
import schedule
from datetime import datetime

import storage
import scraper
import notifier
from config import CHECK_INTERVAL_MINUTES


def check_all():
    items = storage.get_all_items()
    if not items:
        print("No items being tracked.")
        return

    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Checking {len(items)} item(s)...")

    for item in items:
        print(f"  {item['name']}")
        price = scraper.fetch_price(item["url"], item["selector"])

        if price is None:
            print(f"    could not get price, skipping")
            continue

        prev = item["last_price"]
        storage.update_price(item["id"], price)
        print(f"    price: ${price:.2f} (target: ${item['target_price']:.2f})")

        if price <= item["target_price"]:
            # only alert once per "drop event" — reset alerted flag when price goes back up
            if not item["alerted"]:
                print(f"    -> below target! sending alert")
                sent = notifier.send_alert(item, price)
                if sent:
                    storage.set_alerted(item["id"], True)
            else:
                print(f"    -> still below target (already alerted)")
        else:
            # price is above target again, reset so we alert next time it drops
            if item["alerted"]:
                storage.set_alerted(item["id"], False)


def run():
    print(f"Starting price tracker (checking every {CHECK_INTERVAL_MINUTES} min)")
    check_all()  # run once immediately on start

    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(check_all)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    run()
