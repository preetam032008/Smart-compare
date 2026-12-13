"""Fetches prices for every study item and saves them in prices.json."""
import json, time, urllib.parse, urllib.request, os
from pathlib import Path

ITEMS = {
    "Books": {"Engineering textbook": "engineering mathematics textbook", "Reference book": "programming in C book",
              "Question papers": "VTU question paper book", "Competitive exam book": "GATE computer science book",
              "Dictionary": "English dictionary"},
    "Stationery": {"Notebooks": "long notebook pack", "Pens": "ball pen pack", "Highlighters": "highlighter set",
                   "A4 sheets": "A4 paper ream", "Files and folders": "project file folder"},
    "Maths and drawing": {"Scientific calculator": "scientific calculator", "Geometry box": "geometry box",
                          "Mini drafter": "mini drafter", "Drawing board": "engineering drawing board"},
    "Lab and college": {"Lab coat": "white lab coat", "College bag": "college backpack", "Water bottle": "water bottle"},
    "Electronics": {"Student laptop": "laptop for students", "Tablet": "tablet for study", "Pen drive": "pen drive",
                    "Headphones": "headphones with mic", "Study lamp": "LED study lamp"},
}
FILE = Path("prices.json")


def fetch(query):
    params = urllib.parse.urlencode({"engine": "google_shopping", "q": query, "gl": "in", "hl": "en",
                                     "location": "India", "api_key": os.environ["SERPAPI_KEY"]})
    with urllib.request.urlopen("https://serpapi.com/search.json?" + params, timeout=30) as reply:
        return json.load(reply)


def main():
    old = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {"items": {}}
    saved, updated = old["items"], 0
    for group in ITEMS.values():
        for name, query in group.items():
            try:
                found = fetch(query).get("shopping_results", [])
            except (OSError, ValueError) as error:
                print(f"{name}: failed ({error})")  # keep the previous prices
                continue
            rows = [{"title": r.get("title", ""), "price": r["extracted_price"], "store": r.get("source", "Unknown"),
                     "image": r.get("thumbnail", ""), "rating": r.get("rating"), "reviews": r.get("reviews"),
                     "delivery": r.get("delivery", "")} for r in found if r.get("extracted_price")]
            if rows:
                saved[name] = {"time": time.time(), "results": sorted(rows, key=lambda r: r["price"])[:20]}
                updated += 1
    if not updated:
        raise SystemExit("No prices fetched. Check the SERPAPI_KEY secret and your search quota.")
    FILE.write_text(json.dumps({"groups": {g: list(n) for g, n in ITEMS.items()}, "items": saved}), encoding="utf-8")
    print(f"Updated {updated} items")


if __name__ == "__main__":
    main()
