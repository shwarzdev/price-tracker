# price-tracker

I was tired of manually checking prices on a few sites so I wrote this. Add a URL and a CSS selector for the price, set a target price, and it'll ping you on Telegram when it drops.

Works with requests + BeautifulSoup, so it's fine for most static/SSR sites. Won't work on heavy JS-rendered pages without some modifications.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# fill in your Telegram bot token and chat ID
```

To get a Telegram bot token: talk to [@BotFather](https://t.me/BotFather). To get your chat ID: message your bot, then hit `https://api.telegram.org/bot<token>/getUpdates`.

## Usage

**Add something to track:**
```bash
python cli.py add "https://www.amazon.com/dp/EXAMPLE" ".a-price .a-offscreen" 29.99 --name "Some Gadget"
```

The second argument is a CSS selector for the price element. Open devtools, inspect the price, figure out a selector that targets it. It'll test the selector immediately when you add the item.

**List what you're tracking:**
```bash
python cli.py list
```

**Check prices right now:**
```bash
python cli.py check
```

**Price history for an item:**
```bash
python cli.py history 1
```

**Remove an item:**
```bash
python cli.py remove 1
```

**Test your Telegram setup:**
```bash
python cli.py test-notify
```

**Run the tracker loop:**
```bash
python tracker.py
```

This runs forever, checking every `CHECK_INTERVAL_MINUTES` minutes (default 30). Run it in a screen session, tmux, or set up a systemd service if you want it always-on.

## Finding the right CSS selector

Open the product page in Chrome, right-click the price, Inspect. Look at the element, try to find a class that's specific to the price. You can test selectors in the browser console with `document.querySelector('.your-selector')`.

Some sites that work reasonably well out of the box:
- Sites that render prices server-side (most smaller shops, older platforms)
- Sites without aggressive bot detection

Amazon is hit or miss — they rotate class names. Something like `.a-price .a-offscreen` tends to work but may break.

## Config

All in `.env`:

| Variable | Default | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | required |
| `TELEGRAM_CHAT_ID` | — | required |
| `CHECK_INTERVAL_MINUTES` | 30 | how often to poll |
| `STORAGE_FILE` | tracked_items.json | where data lives |

## Limitations

- No JS rendering — if the price is loaded client-side, it won't work
- No proxy support (yet) — some sites will block you eventually
- Alert fires once per drop event; resets when price goes back above target
- Price parsing is a heuristic — works for most `$X.XX` formats but might misparse unusual ones
