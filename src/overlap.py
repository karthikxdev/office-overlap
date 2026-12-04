"""Measure the feasibility of fixed weekly meeting times for an India-based team."""
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from itertools import combinations
from pathlib import Path
from zoneinfo import ZoneInfo, reset_tzpath

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tzdata

# Use the pinned wheel even on hosts with a different system time-zone database.
reset_tzpath(())
ROOT = Path(__file__).resolve().parents[1]
INDIA = ZoneInfo("Asia/Kolkata")
CITIES = {
    "Singapore": "Asia/Singapore", "Tokyo": "Asia/Tokyo",
    "Dubai": "Asia/Dubai", "Berlin": "Europe/Berlin",
    "London": "Europe/London", "Sydney": "Australia/Sydney",
    "New York": "America/New_York", "San Francisco": "America/Los_Angeles",
}
STEP = 15
STARTS = range(9 * 60, 17 * 60 + 1, STEP)  # Last 30-minute meeting ends at 17:30.


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def open_for_meeting(start, end):
    return (start.weekday() < 5 and start.date() == end.date()
            and start.time() >= time(9) and end.time() <= time(17, 30))


def observations(year):
    day = date(year, 1, 1)
    while day.year == year:
        if day.weekday() < 5:
            for minute in STARTS:
                start = datetime.combine(day, time.min, INDIA) + timedelta(minutes=minute)
                end = start + timedelta(minutes=30)
                for city, key in CITIES.items():
                    local = start.astimezone(ZoneInfo(key))
                    yield (day.isoformat(), city, clock(minute), local.isoformat(),
                           int(open_for_meeting(local, end.astimezone(ZoneInfo(key)))))
        day += timedelta(days=1)


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rows = list(observations(2025))
    days = len({row[0] for row in rows})
    write_csv(ROOT / "data/meeting_slots.csv",
              ["india_date", "partner_city", "india_start", "partner_start", "fits"], rows)
    counts = Counter()
    daily = defaultdict(int)
    for day, city, slot, _, fits in rows:
        counts[city, slot] += fits
        daily[city, day] += fits
    summary, matrix = [], []
    for city in CITIES:
        scores = [counts[city, clock(m)] for m in STARTS]
        best = max(scores)
        winners = [clock(m) for m, score in zip(STARTS, scores) if score == best and best]
        daily_options = [n for (c, _), n in daily.items() if city == c]
        summary.append((city, days, best, "|".join(winners), min(daily_options), max(daily_options)))
        matrix.append([100 * n / days for n in scores])
    write_csv(ROOT / "results/fixed_slots.csv",
              ["partner_city", "weekdays", "best_covered_days", "best_starts_ist",
               "min_daily_options", "max_daily_options"], summary)
    # Solve a small set-cover problem. Each selected slot must work on all weekdays.
    stable = {clock(m): {city for city in CITIES if counts[city, clock(m)] == days}
              for m in STARTS}
    reachable = set.union(*stable.values())
    for size in range(1, len(reachable) + 1):
        plans = [plan for plan in combinations(stable, size)
                 if set.union(*(stable[slot] for slot in plan)) == reachable]
        if plans:
            break
    else:
        plans = []
    write_csv(ROOT / "results/minimum_plans.csv", ["plan_id", "india_start", "eligible_cities"],
              ((i, slot, "|".join(sorted(stable[slot]))) for i, plan in enumerate(plans, 1)
               for slot in plan))
    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    plot = ax.imshow(matrix, cmap="Blues", vmin=0, vmax=100, aspect="auto", interpolation="nearest")
    ax.set_yticks(range(len(CITIES)), CITIES)
    ax.set_xticks(range(0, len(STARTS), 4), [clock(m) for m in STARTS[::4]])
    ax.set_xlabel("Meeting start in Bengaluru (IST)")
    ax.set_title("When does a 30-minute meeting fit both offices?", loc="left", weight="bold")
    fig.colorbar(plot, ax=ax, label="Share of 2025 weekdays (%)")
    fig.savefig(ROOT / "results/availability.png", dpi=150)
    plt.close(fig)
    print(f"{len(rows):,} observations | {days} weekdays | IANA {tzdata.IANA_VERSION}")
    for city, _, best, slots, low, high in summary:
        print(city, best, slots, low, high)


if __name__ == "__main__":
    main()
