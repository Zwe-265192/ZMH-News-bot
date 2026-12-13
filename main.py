import feedparser
import requests
import os
import json

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
RSS_URL_1 = os.environ.get("RSS_URL_1")
RSS_URL_2 = os.environ.get("RSS_URL_2")
RSS_URL_3 = os.environ.get("RSS_URL_3")
RSS_URL_4 = os.environ.get("RSS_URL_4")
RSS_URL_5 = os.environ.get("RSS_URL_5")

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
    rss_urls = [RSS_URL_1, RSS_URL_2, RSS_URL_3, RSS_URL_4, RSS_URL_5]
    
    for url in rss_urls:
        if not url:
            continue
            
        feed = feedparser.parse(url)
        
        if not feed.entries:
            continue

        for entry in reversed(feed.entries[:5]):
            link = entry.link
            # link တစ်ခုတည်းမဟုတ်ဘဲ title ပါ တွဲစစ်မယ်
            unique_id = f"{entry.title}_{link}" 
            
            if unique_id not in state["sent_links"]:
                title = entry.title
                message = f"🔔 <b>သတင်းအသစ်</b> 🔔\n\n📌 <b>{title}</b>\n\n🔗 <a href='{link}'>ဒီနေရာကို နှိပ်ပြီး ကြည့်ပါ</a>"
                send_telegram(message)
                state["sent_links"].append(unique_id)
    
    if len(state["sent_links"]) > 100:
        state["sent_links"] = state["sent_links"][-100:]
    
    save_state(state)

if __name__ == "__main__":
    main()
