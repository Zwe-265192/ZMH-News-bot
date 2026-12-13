import feedparser
import requests
import os
import json

# GitHub Secrets ကနေ ဖတ်မယ်
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
RSS_URL = os.environ.get("RSS_URL")

# ပို့ပြီးသား သတင်းတွေကို မှတ်ထားမယ့် ဖိုင်
STATE_FILE = "last_sent.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {"sent_links": []}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
    requests.post(url, data=payload, timeout=15)

def main():
    state = load_state()
    feed = feedparser.parse(RSS_URL)
    
    if not feed.entries:
        print("RSS မှာ သတင်း မရှိပါ")
        return

    # အသစ်ဆုံး သတင်း ၅ ခုလောက်ကို စစ်မယ်
    for entry in reversed(feed.entries[:5]):
        link = entry.link
        if link not in state["sent_links"]:
            title = entry.title
            message = f"📰 <b>{title}</b>\n\n{link}"
            send_telegram(message)
            state["sent_links"].append(link)
            print(f"ပို့ပြီး: {title}")
    
    # မှတ်ဉာဏ် မပြည့်အောင် ရှေးအကျဆုံး ၁၀၀ ကို ပြန်ဖျက်မယ်
    if len(state["sent_links"]) > 100:
        state["sent_links"] = state["sent_links"][-100:]
    
    save_state(state)

if __name__ == "__main__":
    main()

