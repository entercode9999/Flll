import requests
import time
from datetime import datetime

# ========================
# CONFIG
# ========================
API_KEY = "f0548f6c06e039760837be41dcd9fcc39f8cbf774c79dca320c6c51720f299e0"

# Routes to monitor
ROUTES = [
    {"departure": "YYZ", "arrival": "FUK", "label": "Toronto → Fukuoka"},
    {"departure": "YYZ", "arrival": "NRT", "label": "Toronto → Tokyo (Narita)"},
    {"departure": "YYZ", "arrival": "HND", "label": "Toronto → Tokyo (Haneda)"},
]

DATES = [
    "2026-03-29",
    "2026-03-31",
]

# Markets to compare
MARKETS = [
    {"gl": "ca", "currency": "CAD"},
]

TARGET_PRICE = 800  # Alert threshold (CAD)

CHECK_INTERVAL = 600  # 10 minutes

URL = "https://serpapi.com/search.json"

# ========================
# STATE
# ========================
seen_deals = set()

# ========================
# PRICE CHECK
# ========================
def check_prices():
    for route in ROUTES:
        for date in DATES:
            for market in MARKETS:

                params = {
                    "engine": "google_flights",
                    "departure_id": route["departure"],
                    "arrival_id": route["arrival"],
                    "hl": "en",
                    "type": "1",  # 1 = one-way
                    "deep_search": "true",
                    "api_key": API_KEY,
                    "outbound_date": date,
                    "gl": market["gl"],
                    "currency": market["currency"],
                }

                try:
                    response = requests.get(URL, params=params, timeout=20)
                    data = response.json()

                    if "error" in data:
                        print(f"[{datetime.now().strftime('%H:%M:%S')}] {route['label']} {date} ({market['gl']}) → API error: {data['error']}")
                        continue

                    flights = data.get("best_flights", []) or data.get("other_flights", [])

                    if not flights:
                        print(f"[{datetime.now().strftime('%H:%M:%S')}] {route['label']} {date} ({market['gl']}) → No flights found")
                        continue

                    prices = [f["price"] for f in flights if "price" in f]

                    if not prices:
                        print(f"[{datetime.now().strftime('%H:%M:%S')}] {route['label']} {date} ({market['gl']}) → No price data")
                        continue

                    lowest_price = min(prices)

                    print(f"[{datetime.now().strftime('%H:%M:%S')}] {route['label']} | {date} ({market['gl'].upper()}) → {lowest_price} {market['currency']}")

                    deal_key = f"{route['departure']}-{route['arrival']}-{date}-{market['gl']}-{lowest_price}"

                    if lowest_price <= TARGET_PRICE and deal_key not in seen_deals:
                        seen_deals.add(deal_key)
                        print("\n*** PRICE DROP DETECTED ***")
                        print(f"  Route : {route['label']}")
                        print(f"  Date  : {date}")
                        print(f"  Market: {market['gl'].upper()}")
                        print(f"  Price : {lowest_price} {market['currency']}")
                        print("  BOOK NOW\n")
                        print("\a")

                except Exception as e:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] {route['label']} {date} ({market['gl']}) → Error: {e}")

            time.sleep(2)  # small delay between API calls to avoid rate limiting

# ========================
# MAIN LOOP
# ========================
print(f"Flight tracker started — checking every {CHECK_INTERVAL // 60} minutes")
print(f"Routes: Toronto → Fukuoka | Tokyo (NRT/HND)")
print(f"Dates:  2026-03-29, 2026-03-31")
print(f"Market: CA | One-way")
print(f"Alert threshold: under {TARGET_PRICE} CAD")
print("-" * 60)

while True:
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Checking prices...")
    check_prices()
    print(f"Next check in {CHECK_INTERVAL // 60} minutes.")
    time.sleep(CHECK_INTERVAL)
