"""Post each new lesson to the "Lessons" topic of the Ⓓ English Telegram group.

Run by .github/workflows/lessons.yml after lessons.json is built. tools/posted.json keeps, for each
posted lesson, the Telegram message id and a fingerprint of lesson-N.html. A new lesson is posted;
a lesson whose file changed is posted again marked "🔄 Updated" and its old post is deleted, so the
topic keeps one post per lesson. Worksheet links are never posted (they open only from the lesson's end).
The bot must be an admin with "Post messages" and "Delete messages" (without that, old posts stay).

Needs three repository secrets (Settings → Secrets and variables → Actions):
  TELEGRAM_BOT_TOKEN   the bot's token from @BotFather
  TELEGRAM_CHAT_ID     the group's id (starts with -100)
  TELEGRAM_THREAD_ID   the id of the "Lessons" topic
Without them the script only says so and does nothing.
"""
import json, os, sys, time, hashlib, urllib.request, urllib.error, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTED = os.path.join(ROOT, "tools", "posted.json")


def api(token, method, data):
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            r = json.load(e)
            wait = (r.get("parameters") or {}).get("retry_after")
            if not wait:
                return r
            time.sleep(wait + 1)
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(10)   # a dropped connection: try again
    return {"ok": False, "description": "too many tries"}


def fingerprint(url):
    path = os.path.join(ROOT, url.rsplit("/", 1)[1])
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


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


def message(unit, l, updated):
    """One topic chip per line: no dots between items."""
    chips = "".join(html.escape(c, quote=False) + "\n" for c in l.get("chips", []))
    head = ("🔄 <b>Updated</b>\n" if updated else "🆕 ") + f"<b>Lesson {l['number']}: {html.escape(l['title'], quote=False)}</b>\n"
    book = f"📘 Own It! 1, {html.escape(unit, quote=False)}, {html.escape(l.get('page', ''), quote=False)}\n"
    return (head + book + "\n" + chips +
            "\n🇺🇿 Darsni <b>Google Chrome</b>da oching.\n"
            "🇷🇺 Откройте урок в <b>Google Chrome</b>.\n"
            "🇹🇯 Дарсро дар <b>Google Chrome</b> кушоед.")

def main():
    token, chat, thread = (os.environ.get(k, "").strip() for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "TELEGRAM_THREAD_ID"))
    if not (token and chat and thread):
        print("Telegram secrets are not set: nothing posted.")
        return
    # one-time clean-up: posts listed in tools/delete.json are deleted, then the list is emptied
    dl = os.path.join(ROOT, "tools", "delete.json")
    if os.path.exists(dl):
        for mid in json.load(open(dl)):
            r = api(token, "deleteMessage", {"chat_id": chat, "message_id": mid})
            print("Deleted old post", mid, "" if r.get("ok") else r.get("description"))
            time.sleep(1)
        json.dump([], open(dl, "w"))
    posted = json.load(open(POSTED, encoding="utf-8"))
    if not isinstance(posted, dict):
        posted = {}
    data = json.load(open(os.path.join(ROOT, "lessons.json"), encoding="utf-8"))
    todo, edits = [], []
    for u in data["units"]:
        for l in u["lessons"]:
            fp, old = fingerprint(l["url"]), posted.get(str(l["number"]))
            if not old or old.get("fp") != fp:
                todo.append((l["number"], u["name"], l, fp, old))
            elif old.get("txt") != hashlib.sha256(message(u["name"], l, False).encode()).hexdigest()[:16]:
                edits.append((l["number"], u["name"], l, old))
    for n, unit, l, fp, old in sorted(todo, key=lambda x: x[0]):
        if not online(l["url"]):
            print(f"Lesson {n} is not online yet: not posted (it will be next time).")
            continue
        r = api(token, "sendMessage", {
            "chat_id": chat, "message_thread_id": int(thread), "parse_mode": "HTML",
            "text": message(unit, l, bool(old)), "link_preview_options": {"is_disabled": True},
            "reply_markup": {"inline_keyboard": [[{"text": "▶️ Open the lesson", "url": l["url"]}]]}})
        if not r.get("ok"):
            print("Telegram said:", r); sys.exit(1)
        if old and old.get("msg"):
            d = api(token, "deleteMessage", {"chat_id": chat, "message_id": old["msg"]})
            if not d.get("ok"):
                print(f"Old post of Lesson {n} could not be deleted (give the bot 'Delete messages'):", d.get("description"))
        posted[str(n)] = {"msg": r["result"]["message_id"], "fp": fp,
                          "txt": hashlib.sha256(message(unit, l, False).encode()).hexdigest()[:16]}
        json.dump(posted, open(POSTED, "w", encoding="utf-8"), indent=1, sort_keys=True)
        print(("Re-posted" if old else "Posted"), "Lesson", n)
        time.sleep(4)
    # the lesson didn't change, only how its post is written: change the post quietly (no new notification)
    for n, unit, l, old in sorted(edits, key=lambda x: x[0]):
        r = api(token, "editMessageText", {
            "chat_id": chat, "message_id": old["msg"], "parse_mode": "HTML",
            "text": message(unit, l, False), "link_preview_options": {"is_disabled": True},
            "reply_markup": {"inline_keyboard": [[{"text": "▶️ Open the lesson", "url": l["url"]}]]}})
        if r.get("ok") or "not modified" in str(r.get("description", "")):
            old["txt"] = hashlib.sha256(message(unit, l, False).encode()).hexdigest()[:16]
            json.dump(posted, open(POSTED, "w", encoding="utf-8"), indent=1, sort_keys=True)
            print("Edited the post of Lesson", n)
        else:
            print(f"Post of Lesson {n} could not be edited:", r.get("description"))
        time.sleep(3)

if __name__ == "__main__":
    main()
