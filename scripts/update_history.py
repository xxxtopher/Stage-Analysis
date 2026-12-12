#!/usr/bin/env python3
"""
Update data/history.json with today's stage distribution + SPY close.
- One entry per calendar day (latest overwrites same-day duplicates)
- Skips non-trading days (weekends + US market holidays)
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


def get_latest_trading_day_and_spy():
    """
    Return (date_str, spy_close) for the most recent US trading day.
    Returns (None, None) if unavailable.
    """
    if yf is None:
        return None, None
    try:
        t = yf.Ticker("SPY")
        hist = t.history(period="10d")
        if hist is None or hist.empty:
            return None, None

        last = hist.iloc[-1]
        ts = hist.index[-1]
        try:
            ts = ts.tz_convert("America/New_York")
        except Exception:
            pass
        date_str = ts.strftime("%Y-%m-%d")
        spy_close = round(float(last["Close"]), 2)
        return date_str, spy_close
    except Exception as e:
        print(f"SPY fetch failed: {e}")
        return None, None


def main():
    if not DIST_FILE.exists():
        print("No distribution.json found – run aggregate_stages.py first")
        return

    with open(DIST_FILE) as f:
        dist = json.load(f)

    trade_date, spy = get_latest_trading_day_and_spy()

    if trade_date is None:
        print("Could not determine latest trading day – skipping history update")
        return

    entry = {
        "date": trade_date,
        "stage1": dist.get("stage1", 0),
        "stage2": dist.get("stage2", 0),
        "stage3": dist.get("stage3", 0),
        "stage4": dist.get("stage4", 0),
        "total": dist.get("total", 0),
        "spy": spy,
    }

    history = []
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE) as f:
                history = json.load(f)
            if not isinstance(history, list):
                history = []
        except Exception:
            history = []

    # One entry per trading day only
    history = [h for h in history if h.get("date") != trade_date]
    history.append(entry)
    history.sort(key=lambda x: x.get("date", ""))

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

    print(f"History updated for trading day {trade_date}: {entry}")
    print(f"Total history points: {len(history)}")


if __name__ == "__main__":
    main()
