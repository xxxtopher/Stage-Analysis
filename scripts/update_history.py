#!/usr/bin/env python3
"""
Update data/history.json with today's stage distribution + SPY close.
Keeps only ONE entry per calendar day (latest overwrites any previous entry for the same day).
"""
import json
from pathlib import Path
from datetime import datetime, timezone

try:
    import yfinance as yf
except ImportError:
    yf = None

DIST_FILE = Path("data/distribution.json")
HISTORY_FILE = Path("data/history.json")


def get_spy_close():
    if yf is None:
        return None
    try:
        t = yf.Ticker("SPY")
        hist = t.history(period="5d")
        if hist is not None and not hist.empty:
            return round(float(hist["Close"].iloc[-1]), 2)
    except Exception as e:
        print(f"SPY fetch failed: {e}")
    return None


def main():
    if not DIST_FILE.exists():
        print("No distribution.json found – run aggregate_stages.py first")
        return

    with open(DIST_FILE) as f:
        dist = json.load(f)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    spy = get_spy_close()

    entry = {
        "date": today,
        "stage1": dist.get("stage1", 0),
        "stage2": dist.get("stage2", 0),
        "stage3": dist.get("stage3", 0),
        "stage4": dist.get("stage4", 0),
        "total": dist.get("total", 0),
        "spy": spy,
    }

    # Load existing history
    history = []
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE) as f:
                history = json.load(f)
            if not isinstance(history, list):
                history = []
        except Exception:
            history = []

    # Remove any existing entry for the same day, then append the new one
    history = [h for h in history if h.get("date") != today]
    history.append(entry)

    # Keep sorted by date
    history.sort(key=lambda x: x.get("date", ""))

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

    print(f"History updated for {today}: {entry}")
    print(f"Total history points: {len(history)}")


if __name__ == "__main__":
    main()
