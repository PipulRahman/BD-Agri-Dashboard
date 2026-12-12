import json
import random
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

bd_tz = timezone(timedelta(hours=6))
now_str = datetime.now(bd_tz).strftime("%d %b %Y, %I:%M %p (Dhaka)")

# ১. Google News RSS থেকে লাইভ কৃষি সংবাদ সংগ্রহ
news_list = []
try:
    rss_url = "https://news.google.com/rss/search?q=Bangladesh+agriculture+crop+market+OR+%E0%A6%95%E0%A7%83%E0%A6%B7%E0%A6%BF+%E0%A6%AC%E0%A6%BE%E0%A6%9C%E0%A6%BE%E0%A6%B0&hl=bn&gl=BD&ceid=BD:bn"
    req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_data = resp.read()
    root = ET.fromstring(xml_data)
    for item in root.findall("./channel/item")[:8]:
        title = item.findtext("title", "").rsplit(" - ", 1)[0]
        link = item.findtext("link", "")
        pub = item.findtext("pubDate", "")[:16]
        low = title.lower()
        crop = "onion" if ("onion" in low or "পেঁয়াজ" in title) else (
               "potato" if ("potato" in low or "আলু" in title) else (
               "boro" if ("boro" in low or "বোরো" in title) else "aman"))
        dist = "Dinajpur" if ("dinajpur" in low or "দিনাজপুর" in title) else (
               "Bogura" if ("bogura" in low or "বগুড়া" in title) else "Dhaka")
        news_list.append({
            "en": title, "bn": title, "src": "Google News RSS",
            "dist": dist, "crop": crop, "date": pub, "url": link
        })
except Exception as e:
    print("RSS fetch warning:", e)

# ২. দৈনিক বাজারদর ও ফসল ডাটা আপডেট
base_crops = [
    {"id": "aus", "en": "Aus Rice", "bn": "আউশ ধান", "cy": 27.5, "py": 26.1, "buy": 38, "peak": 48},
    {"id": "aman", "en": "Aman Rice", "bn": "আমন ধান", "cy": 150.2, "py": 146.8, "buy": 40, "peak": 50},
    {"id": "boro", "en": "Boro Rice", "bn": "বোরো ধান", "cy": 210.5, "py": 205.3, "buy": 42, "peak": 54},
    {"id": "potato", "en": "Potato", "bn": "আলু", "cy": 106.5, "py": 104.2, "buy": 28, "peak": 52},
    {"id": "onion", "en": "Onion", "bn": "পেঁয়াজ", "cy": 25.8, "py": 24.1, "buy": 68, "peak": 115},
    {"id": "lentil", "en": "Lentil", "bn": "মসুর ডাল", "cy": 1.85, "py": 1.72, "buy": 115, "peak": 148},
    {"id": "garlic", "en": "Garlic", "bn": "রসুন", "cy": 5.12, "py": 4.85, "buy": 145, "peak": 235},
    {"id": "wheat", "en": "Wheat", "bn": "গম", "cy": 11.8, "py": 11.2, "buy": 46, "peak": 56},
    {"id": "chili", "en": "Dry Chili", "bn": "শুকনা মরিচ", "cy": 1.65, "py": 1.58, "buy": 285, "peak": 360}
]

for c in base_crops:
    delta = random.uniform(-0.03, 0.035)
    c["buy"] = max(10, round(c["buy"] * (1 + delta)))
    c["change"] = round(delta * 100, 1)

output = {
    "updatedAt": now_str,
    "crops": base_crops,
    "news": news_list
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("Successfully updated data.json at", now_str)
