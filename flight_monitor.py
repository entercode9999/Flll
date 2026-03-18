#!/usr/bin/env python3
"""
One-way flight monitor — Toronto to Tokyo & Fukuoka
Departs: March 18-22, 2026
Alerts when price drops under $700 CAD, tracks all-time lowest seen
"""
import time
import requests
from datetime import datetime

SERPAPI_KEY = "f0548f6c06e039760837be41dcd9fcc39f8cbf774c79dca320c6c51720f299e0"
PRICE_THRESHOLD = 700
CHECK_INTERVAL_SECONDS = 1800  # 30 minutes

DEPARTURE_DATES = [
    "2026-03-18",
    "2026-03-19",
    "2026-03-20",
    "2026-03-21",
    "2026-03-22",
]

ROUTES = [
    {"label": "Toronto -> Tokyo (NRT)", "departure_id": "YYZ", "arrival_id": "NRT"},
    {"label": "Toronto -> Tokyo (HND)", "departure_id": "YYZ", "arrival_id": "HND"},
    {"label": "Toronto -> Fukuoka (FUK)", "departure_id": "YYZ", "arrival_id": "FUK"},
]

lowest_seen = {}


def check_flights(route, date):
    params = {
        "engine": "google_flights",
        "api_key": SERPAPI_KEY,
        "departure_id": route["departure_id"],
        "arrival_id": route["arrival_id"],
        "outbound_date": date,
        "currency": "CAD",
        "hl": "en",
        "type": "2",  # one-way
    }
    try:
        resp = requests.get("https://serpapi.com/search", params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"  WARNING API error [{route['label']} {date}]: {e}")
        return []

    results = []
    for flight in data.get("best_flights", []) + data.get("other_flights", []):
        price = flight.get("price")
        if not price:
            continue
        legs = flight.get("flights", [])
        results.append({
            "price": price,
            "airline": legs[0].get("airline", "Unknown") if legs else "Unknown",
            "stops": len(legs) - 1 if legs else 0,
            "duration_min": flight.get("total_duration", 0),
        })
    return sorted(results, key=lambda x: x["price"])


def fmt_duration(minutes):
    h, m = divmod(minutes, 60)
    return f"{h}h {m}m"


def fmt_stops(stops):
    return "nonstop" if stops == 0 else f"{stops} stop{'s' if stops > 1 else ''}"


def run():
    check_count = 0
    print("ONE-WAY FLIGHT MONITOR")
    print(f"Routes : {', '.join(r['label'] for r in ROUTES)}")
    print(f"Dates  : {DEPARTURE_DATES[0]} to {DEPARTURE_DATES[-1]}")
    print(f"Alert  : under CAD ${PRICE_THRESHOLD}")
    print(f"Every  : {CHECK_INTERVAL_SECONDS // 60} min\n")

    while True:
        check_count += 1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print("-" * 65)
        print(f"  Check #{check_count} | {now}")
        print("-" * 65)

        deals_found = []
        for route in ROUTES:
            for date in DEPARTURE_DATES:
                key = f"{route['label']}|{date}"
                flights = check_flights(route, date)
                if not flights:
                    print(f"  x {route['label']} {date} -- no results")
                    continue

                cheapest = flights[0]
                price = cheapest["price"]
                new_low_tag = ""
                if key not in lowest_seen or price < lowest_seen[key]["price"]:
                    lowest_seen[key] = {**cheapest, "date": date, "label": route["label"]}
                    new_low_tag = " <- NEW LOW"

                prev_low = lowest_seen[key]["price"]
                status = "[DEAL]" if price <= PRICE_THRESHOLD else "      "
                print(
                    f"  {status} {route['label']} {date}"
                    f"  CAD ${price:,}"
                    f"  ({cheapest['airline']}, {fmt_stops(cheapest['stops'])}, {fmt_duration(cheapest['duration_min'])})"
                    f"  [lowest seen: ${prev_low:,}]{new_low_tag}"
                )
                if price <= PRICE_THRESHOLD:
                    deals_found.append({**cheapest, "date": date, "label": route["label"]})

        if deals_found:
            print(f"\n{'!'*60}")
            print(f"  {len(deals_found)} DEAL(S) FOUND UNDER CAD ${PRICE_THRESHOLD}!")
            print(f"{'!'*60}")
            for d in sorted(deals_found, key=lambda x: x["price"]):
                print(
                    f"  >> ${d['price']:,} -- {d['label']} on {d['date']}"
                    f"  | {d['airline']} | {fmt_stops(d['stops'])} | {fmt_duration(d['duration_min'])}"
                )
            print()
        else:
            print(f"\n  No deals under ${PRICE_THRESHOLD} this round.\n")

        if lowest_seen:
            print("  LOWEST PRICES SEEN THIS SESSION:")
            for v in sorted(lowest_seen.values(), key=lambda x: x["price"]):
                print(
                    f"    ${v['price']:,} -- {v['label']} on {v['date']}"
                    f"  ({v['airline']}, {fmt_stops(v['stops'])})"
                )

        print(f"\n  Next check in {CHECK_INTERVAL_SECONDS // 60} min...\n")
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    run()
