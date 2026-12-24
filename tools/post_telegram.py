"""Post each new lesson to the "Lessons" topic of the Ⓓ English Telegram group.

Run by .github/workflows/lessons.yml after lessons.json is built. A lesson is posted once:
its number is then added to tools/posted.json. Edits of a lesson that was already posted
are not posted again. Worksheet links are never posted (they open only from the lesson's end).

Needs three repository secrets (Settings → Secrets and variables → Actions):
  TELEGRAM_BOT_TOKEN   the bot's token from @BotFather
  TELEGRAM_CHAT_ID     the group's id (starts with -100)
  TELEGRAM_THREAD_ID   the id of the "Lessons" topic
Without them the script only says so and does nothing.
"""
import json, os, sys, time, urllib.request, urllib.parse, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTED = os.path.join(ROOT, "tools", "posted.json")


def api(token, method, data):
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def online(url):
    """GitHub Pages needs a minute or two after a push; wait until the page answers."""
    for _ in range(30):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(20)
    return False


def message(unit, l):
    chips = " · ".join(html.escape(c, quote=False) for c in l.get("chips", []))
    return (f"🆕 <b>Lesson {l['number']}: {html.escape(l['title'], quote=False)}</b>\n"
            f"📘 {html.escape(unit, quote=False)} · Own It! 1 · {html.escape(l.get('page', '', quote=False))}\n"
            + (f"{chips}\n" if chips else "") +
            "\n🇺🇿 Darsni <b>Google Chrome</b>da oching.\n"
            "🇷🇺 Откройте урок в <b>Google Chrome</b>.\n"
            "🇹🇯 Дарсро дар <b>Google Chrome</b> кушоед.")


def main():
    token, chat, thread = (os.environ.get(k, "").strip() for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "TELEGRAM_THREAD_ID"))
    if not (token and chat and thread):
        print("Telegram secrets are not set: nothing posted.")
        return
    posted = json.load(open(POSTED, encoding="utf-8"))
    data = json.load(open(os.path.join(ROOT, "lessons.json"), encoding="utf-8"))
    new = [(u["name"], l) for u in data["units"] for l in u["lessons"] if l["number"] not in posted]
    for unit, l in sorted(new, key=lambda x: x[1]["number"]):
        if not online(l["url"]):
            print(f"Lesson {l['number']} is not online yet: not posted (it will be next time).")
            continue
        r = api(token, "sendMessage", {
            "chat_id": chat, "message_thread_id": int(thread), "parse_mode": "HTML",
            "text": message(unit, l), "link_preview_options": {"is_disabled": True},
            "reply_markup": {"inline_keyboard": [[{"text": "▶️ Open the lesson", "url": l["url"]}]]}})
        if not r.get("ok"):
            print("Telegram said:", r); sys.exit(1)
        posted.append(l["number"])
        json.dump(sorted(posted), open(POSTED, "w", encoding="utf-8"))
        print(f"Posted Lesson {l['number']}")


if __name__ == "__main__":
    main()
