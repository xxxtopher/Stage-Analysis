#!/usr/bin/env python3
"""
Aggregate stage results from individual ticker JSON files
and produce data/distribution.json
"""
import json
import os
from pathlib import Path
from datetime import datetime, timezone

TICKERS_DIR = Path("data/tickers")
OUTPUT = Path("data/distribution.json")

def main():
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    total = 0
    details = []

    if not TICKERS_DIR.exists():
        print("No tickers directory found")
        return

    for f in sorted(TICKERS_DIR.glob("*.json")):
        try:
            with open(f) as fp:
                raw = json.load(fp)

            # Handle both {"AAPL": {...}} and direct {...}
            if isinstance(raw, dict) and len(raw) == 1 and list(raw.keys())[0] == f.stem:
                data = raw[f.stem]
            elif "stage" in raw:
                data = raw
            else:
                # try first value
                data = next(iter(raw.values())) if raw else None

            if not data:
                continue

            stage = data.get("stage", {}).get("current")
            if stage in (1, 2, 3, 4):
                counts[stage] += 1
                total += 1
                details.append({
                    "ticker": data.get("ticker", f.stem),
                    "stage": stage,
                    "price": data.get("price")
                })
        except Exception as e:
            print(f"Skip {f.name}: {e}")

    result = {
        "stage1": counts[1],
        "stage2": counts[2],
        "stage3": counts[3],
        "stage4": counts[4],
        "total": total,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "source": "universe scan",
        "note": "Counts from individual ticker analyses in data/tickers/"
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w") as fp:
        json.dump(result, fp, indent=2)

    print(f"Distribution written: {result}")
    print(f"Total stocks counted: {total}")

if __name__ == "__main__":
    main()
