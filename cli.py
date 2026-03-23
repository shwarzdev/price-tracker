#!/usr/bin/env python3
import argparse
import sys

import storage
import scraper
import notifier


def cmd_add(args):
    name = args.name or args.url
    ok = storage.add_item(args.url, args.selector, args.target, name)
    if ok:
        print(f"Added: {name}")
        print(f"  URL:      {args.url}")
        print(f"  Selector: {args.selector}")
        print(f"  Target:   ${float(args.target):.2f}")

        # test the selector right away
        print("  Testing selector...")
        price = scraper.fetch_price(args.url, args.selector)
        if price is not None:
            print(f"  Current price: ${price:.2f}")
        else:
            print("  Could not fetch price right now (check selector?)")


def cmd_list(args):
    items = storage.get_all_items()
    if not items:
        print("Nothing tracked yet.")
        return

    print(f"{'ID':<4} {'Name':<30} {'Current':>10} {'Target':>10}  {'URL'}")
    print("-" * 80)
    for item in items:
        cur = f"${item['last_price']:.2f}" if item["last_price"] is not None else "—"
        print(f"{item['id']:<4} {item['name'][:30]:<30} {cur:>10} ${item['target_price']:>9.2f}  {item['url']}")


def cmd_remove(args):
    ok = storage.remove_item(args.id)
    if ok:
        print(f"Removed item {args.id}")
    else:
        print(f"No item with id {args.id}")


def cmd_check(args):
    items = storage.get_all_items()
    if not items:
        print("Nothing tracked.")
        return
    # just import and run directly rather than duplicating the logic
    from tracker import check_all
    check_all()


def cmd_test_notify(args):
    sent = notifier.send_message("price-tracker test message — it works!")
    if sent:
        print("Message sent.")
    else:
        print("Failed. Check TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")


def cmd_history(args):
    items = storage.get_all_items()
    item = next((i for i in items if i["id"] == args.id), None)
    if item is None:
        print(f"No item with id {args.id}")
        return

    print(f"Price history for: {item['name']}")
    if not item["history"]:
        print("  No history yet.")
        return
    for entry in item["history"][-20:]:  # last 20
        print(f"  {entry['timestamp'][:16]}  ${entry['price']:.2f}")


def main():
    parser = argparse.ArgumentParser(description="price-tracker CLI")
    sub = parser.add_subparsers(dest="command")
    sub.required = True

    # add
    p_add = sub.add_parser("add", help="track a new item")
    p_add.add_argument("url")
    p_add.add_argument("selector", help="CSS selector for the price element")
    p_add.add_argument("target", type=float, help="alert when price drops to this")
    p_add.add_argument("--name", help="friendly name for the item")
    p_add.set_defaults(func=cmd_add)

    # list
    p_list = sub.add_parser("list", help="show all tracked items")
    p_list.set_defaults(func=cmd_list)

    # remove
    p_rm = sub.add_parser("remove", help="stop tracking an item")
    p_rm.add_argument("id", type=int)
    p_rm.set_defaults(func=cmd_remove)

    # check now
    p_check = sub.add_parser("check", help="run a price check right now")
    p_check.set_defaults(func=cmd_check)

    # history
    p_hist = sub.add_parser("history", help="show price history for an item")
    p_hist.add_argument("id", type=int)
    p_hist.set_defaults(func=cmd_history)

    # test telegram
    p_test = sub.add_parser("test-notify", help="send a test Telegram message")
    p_test.set_defaults(func=cmd_test_notify)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
