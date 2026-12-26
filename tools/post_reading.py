"""Post the Learn to Read sheets to their own "Learn to Read" topic of the Ⓓ English Telegram group.

Run by .github/workflows/reading.yml on every push of a top-level page. The sheets are found by their
<title>: "N qadam: …" (Uzbek), "Шаг N: …" (Russian), "Қадами N: …" (Tajik). One post per step, in step
order, with a button for each language that has that step. tools/reading_posted.json keeps the topic's id
("_thread"), and for each step the message id and a fingerprint of its sheets. A new step is posted; a step
whose sheets changed is posted again as "🔄 Updated" and its old post is deleted (one post per step).

The first run creates the topic itself (the bot needs the admin right "Manage topics"); or set the secret
TELEGRAM_READ_THREAD_ID to the id of a topic made by hand. Uses TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID,
like the lessons. Without them it does nothing.
"""
import glob, hashlib, html, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_telegram import api, online  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTED = os.path.join(ROOT, "tools", "reading_posted.json")
SITE = "https://mr-dilshod.github.io/"
LANGS = [  # (code, title pattern, flag, button)
    ("uz", re.compile(r"^(\d+) qadam: (.+)$"), "🇺🇿", "🇺🇿 Oʻzbekcha"),
    ("ru", re.compile(r"^Шаг (\d+): (.+)$"), "🇷🇺", "🇷🇺 Русский"),
    ("tg", re.compile(r"^Қадами (\d+): (.+)$"), "🇹🇯", "🇹🇯 Тоҷикӣ"),
]


def sheets():
    """{step: {lang: (title, file)}} from the pages' <title>."""
    steps = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        s = open(path, encoding="utf-8").read(20000)
        m = re.search(r"<title>([^<]+)</title>", s)
        if not m or "Learn to Read" not in s:
            continue
        t = html.unescape(m.group(1)).strip()
        for code, pat, _, _ in LANGS:
            mm = pat.match(t)
            if mm:
                steps.setdefault(int(mm.group(1)), {})[code] = (t, os.path.basename(path))
    return steps


def fingerprint(step):
    h = hashlib.sha256()
    for code, _, _, _ in LANGS:
        if code in step:
            h.update(code.encode() + open(os.path.join(ROOT, step[code][1]), "rb").read())
    return h.hexdigest()[:16]


def message(n, step, updated):
    lines = [("🔄 <b>Updated</b>\n" if updated else "🆕 ") + f"📖 <b>Learn to Read · Step {n}</b>", ""]
    for code, _, flag, _ in LANGS:
        if code in step:
            lines.append(f"{flag} {html.escape(step[code][0], quote=False)}")
    lines += ["", "🇺🇿 Varaqni <b>Google Chrome</b>da oching.", "🇷🇺 Откройте лист в <b>Google Chrome</b>.",
              "🇹🇯 Варақаро дар <b>Google Chrome</b> кушоед."]
    return "\n".join(lines)


def buttons(step):
    return {"inline_keyboard": [[{"text": b, "url": SITE + step[c][1]}] for c, _, _, b in LANGS if c in step]}


def save(posted):
    json.dump(posted, open(POSTED, "w", encoding="utf-8"), indent=1, sort_keys=True, ensure_ascii=False)


def main():
    token, chat = (os.environ.get(k, "").strip() for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"))
    if not (token and chat):
        print("Telegram secrets are not set: nothing posted.")
        return
    posted = json.load(open(POSTED, encoding="utf-8")) if os.path.exists(POSTED) else {}
    thread = os.environ.get("TELEGRAM_READ_THREAD_ID", "").strip() or posted.get("_thread")
    if not thread:
        r = api(token, "createForumTopic", {"chat_id": chat, "name": "Learn to Read", "icon_color": 7322096})
        if not r.get("ok"):
            print("Could not create the Learn to Read topic (give the bot the admin right 'Manage topics',"
                  " or make the topic yourself and set TELEGRAM_READ_THREAD_ID):", r.get("description"))
            sys.exit(1)
        thread = r["result"]["message_thread_id"]
        posted["_thread"] = thread
        save(posted)
        print("Created the Learn to Read topic", thread)
    steps = sheets()
    for n in sorted(steps):
        step, fp, old = steps[n], fingerprint(steps[n]), posted.get(str(n))
        if old and old.get("fp") == fp:
            continue
        if not all(online(SITE + step[c][1]) for c, _, _, _ in LANGS if c in step):
            print(f"Step {n} is not online yet: not posted (it will be next time).")
            continue
        r = api(token, "sendMessage", {
            "chat_id": chat, "message_thread_id": int(thread), "parse_mode": "HTML",
            "text": message(n, step, bool(old)), "link_preview_options": {"is_disabled": True},
            "reply_markup": buttons(step)})
        if not r.get("ok"):
            print("Telegram said:", r)
            sys.exit(1)
        if old and old.get("msg"):
            d = api(token, "deleteMessage", {"chat_id": chat, "message_id": old["msg"]})
            if not d.get("ok"):
                print(f"Old post of Step {n} could not be deleted:", d.get("description"))
        posted[str(n)] = {"msg": r["result"]["message_id"], "fp": fp}
        save(posted)
        print(("Re-posted" if old else "Posted"), "Step", n)
        time.sleep(4)


if __name__ == "__main__":
    main()
