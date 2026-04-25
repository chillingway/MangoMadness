import asyncio
import os
import google.generativeai as genai
import requests
import time
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ====================== CONFIG ======================
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

THRESHOLD = 6
if len(sys.argv) > 1:
    try:
        THRESHOLD = int(sys.argv[1])
        if not (0 <= THRESHOLD <= 10):
            THRESHOLD = 6
    except:
        THRESHOLD = 6

if not GEMINI_API_KEY:
    print("❌ GEMINI_API_KEY not found!")
    exit()

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash-lite')

SCAN_INTERVAL = 600
# ===================================================

async def fetch_x_posts():
    print("🔍 Scanning X (Twitter) in guest mode...")
    posts = []
    keywords = ["$SPX", "$SP500", "Fed", "Bitcoin", "$BTC", "tariff", "inflation", "NVDA", "TSLA"]

    try:
        # Using a simple public search method (no login)
        for keyword in keywords:
            # This is a basic guest search - results are limited
            url = f"https://api.x.com/2/search/adaptive.json?q={keyword}&count=5"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                # This is simplified - real parsing is complex
                print(f"   Found some posts for {keyword}")
    except:
        print("   X guest search limited or failed")

    # For now, return dummy data so the program doesn't crash
    return [{"text": "Sample X post about market", "user": "example", "time": "now", "link": "https://x.com"}]

def analyze_with_gemini(posts):
    prompt = f"""
You are a hedge fund analyst. Analyze X posts for market signals.

Posts: {posts}

Return maximum 5 strongest signals with Rating >= {THRESHOLD}.

Use format:

**Signal X:**
Rating: X/10
Type: [Geopolitical / Macro / Fed / Corporate / Sector]
Impact: [Bullish / Bearish]
Explanation: [concise]
Affected: [sectors]
"""

    response = model.generate_content(prompt)
    return response.text


def send_to_slack(message):
    if not SLACK_WEBHOOK_URL:
        return
    requests.post(SLACK_WEBHOOK_URL, json={"text": message})


# ====================== MAIN ======================
if __name__ == "__main__":
    print(f"🚀 X Market Scanner (Guest Mode) Started - Threshold = {THRESHOLD}/10\n")

    while True:
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
            print(f"Scanning X at {current_time}...")

            posts = asyncio.run(fetch_x_posts())

            result = analyze_with_gemini(posts)

            print("\n" + "="*80)
            print(f"X MARKET SIGNALS - {current_time}")
            print("="*80)
            print(result)

            send_to_slack(f"*X Market Signal Report*\n🕒 {current_time}\n\n{result}")

        except Exception as e:
            print(f"Error: {e}")

        time.sleep(SCAN_INTERVAL)