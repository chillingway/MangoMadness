import feedparser
import requests
from bs4 import BeautifulSoup
import ollama
import time
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ====================== CONFIG ======================
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

# Read system prompt from .env (with fallback)
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", 
    "You are a professional hedge fund analyst specialized in detecting high-impact market signals.")

THRESHOLD = 6
if len(sys.argv) > 1:
    try:
        THRESHOLD = int(sys.argv[1])
        if not (0 <= THRESHOLD <= 10):
            THRESHOLD = 6
    except:
        THRESHOLD = 6

SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", 600))   # Default 10 minutes

MODEL_NAME = "qwen3.6:35b-a3b"   # Your local Ollama model

print(f"🚀 Market Scanner Started (using local Qwen3.6-35B-A3B)")
print(f"Threshold: {THRESHOLD}/10 | Scan every {SCAN_INTERVAL//60} minutes")
print(f"System Prompt loaded from .env\n")
# ===================================================

def fetch_marketwatch():
    try:
        feed = feedparser.parse("https://feeds.marketwatch.com/marketwatch/topstories")
        return [{"title": e.title, "summary": e.summary[:250] if hasattr(e, 'summary') else "", 
                 "source": "MarketWatch", "link": e.link} for e in feed.entries[:8]]
    except:
        return []

def fetch_yahoo_finance():
    try:
        feed = feedparser.parse("https://finance.yahoo.com/rss/topstories")
        return [{"title": e.title, "summary": e.summary[:250] if hasattr(e, 'summary') else "", 
                 "source": "Yahoo Finance", "link": e.link} for e in feed.entries[:8]]
    except:
        return []

def fetch_porssihuone():
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get("https://porssihuone.fi/", headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, 'html.parser')
        threads = soup.find_all('a', class_='thread-link')[:8]
        return [{"title": thread.get_text(strip=True), "summary": "", 
                 "source": "Pörssihuone.fi", "link": "https://porssihuone.fi" + thread.get('href', '')} 
                for thread in threads if thread.get('href')]
    except:
        return []

def analyze_with_qwen(all_posts):
    if not all_posts:
        return "No relevant posts found from any source."

    text = "\n\n".join([f"[{p['source']}] {p['title']} {p.get('summary', '')}\nLink: {p.get('link', 'No link')}" 
                        for p in all_posts])

    prompt = f"""
{SYSTEM_PROMPT}

Content:
{text}

Return maximum 5 strongest signals with Rating >= {THRESHOLD}.

Use this exact format:

**Signal X:**
Rating: X/10
Source: [MarketWatch / Yahoo Finance / Pörssihuone.fi]
Type: [Geopolitical / Macro / Fed / Corporate / Sector / Sentiment]
Impact: [Bullish / Bearish]
Explanation: [Clear and concise]
Affected: [sectors or stocks]
Link: [paste the link here]

Only include signals with Rating >= {THRESHOLD}.
If none, reply only: "No major market-moving signals detected at this time."
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[{'role': 'user', 'content': prompt}]
    )

    return response['message']['content']


def send_to_slack(message):
    if not SLACK_WEBHOOK_URL:
        return
    payload = {"text": message}
    try:
        requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=10)
        print(f"✅ Sent to Slack at {datetime.now().strftime('%H:%M')}")
    except Exception as e:
        print(f"❌ Slack error: {e}")


# ====================== MAIN ======================
if __name__ == "__main__":
    while True:
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
            print(f"\n🔄 Scanning at {current_time}...")

            all_posts = []
            all_posts.extend(fetch_marketwatch())
            all_posts.extend(fetch_yahoo_finance())
            all_posts.extend(fetch_porssihuone())

            print(f"   Total posts collected: {len(all_posts)}")

            result = analyze_with_qwen(all_posts)

            print("\n" + "="*90)
            print(f"🔥 MARKET SIGNALS (Threshold: {THRESHOLD}/10) - {current_time}")
            print("="*90)
            print(result)

            slack_message = f"""
*🔥 Market Signal Report*
🕒 {current_time} | Threshold: **{THRESHOLD}/10**

{result}
            """.strip()

            send_to_slack(slack_message)

        except Exception as e:
            print(f"❌ Error: {e}")

        print(f"\n⏳ Next scan in {SCAN_INTERVAL//60} minutes...\n")
        time.sleep(SCAN_INTERVAL)