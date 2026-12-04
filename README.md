# Office Overlap
**When should a Bengaluru team schedule recurring meetings with overseas colleagues?**

A meeting at 14:00 India time fits London's office hours on **150 of 261 weekdays** in 2025. Move it to **14:30** and it fits on **all 261**. This Python analysis measures that trade-off for eight partner cities, then finds the fewest recurring meeting times needed to reach the cities with year-round overlap.

![Heatmap showing year-round, seasonal and unavailable meeting times for eight partner cities](results/availability.png)

## A two-slot schedule

| Start in Bengaluru | Partners within office hours on every weekday |
| --- | --- |
| 09:00 | Singapore, Sydney, Tokyo |
| 14:30 | Berlin, Dubai, London, Singapore |

These two sessions cover six partner cities. A single session cannot do that because Sydney's latest year-round start is 11:30 and London's earliest is 14:30. New York and San Francisco have zero feasible slots under the specified hours. An asynchronous handoff would fit those teams better. There are 121 equally small two-slot plans. The table shows the first in chronological order.

## How the dataset was built

The unit of analysis is one India weekday × partner city × candidate start time. Python enumerates 261 weekdays in 2025 and 33 quarter-hour starts for eight cities, producing 68,904 unique observations. The same 09:00–17:30 local workday and 30-minute meeting length apply to both offices. A meeting ending exactly at closing counts.

Python's zoneinfo converts both endpoints using the IANA time-zone rules distributed in the pinned tzdata wheel. The resulting dataset describes calendar feasibility. Actual attendance, public holidays, leave, lunch breaks and individual schedules are outside the model. Restricting candidates to 15-minute intervals defines the scope of the optimization.

Source rules are available from the [IANA Time Zone Database](https://www.iana.org/time-zones).

## Analysis and outputs

| File | What to inspect |
| --- | --- |
| [Meeting slots](data/meeting_slots.csv) | India date, partner city, India start, offset-aware partner timestamp and a binary office-hours fit |
| [City summary](results/fixed_slots.csv) | Count of weekdays covered by the best fixed time, all tied starts, and minimum/maximum daily slot counts |
| [Minimum plans](results/minimum_plans.csv) | Each plan ID groups meeting starts whose combined partner list covers every year-round reachable city |
| [Python analysis](src/overlap.py) | Dataset construction, aggregation, exhaustive minimum set cover and heatmap |
| [Boundary tests](tests/test_overlap.py) | Seasonal changes, end-of-day cutoff and weekends |

For each city and start time, the analysis sums the daily fit indicator. The heatmap divides that count by 261. For scheduling, a city qualifies for a slot only if it fits on all 261 days. Python enumerates combinations in increasing size and retains every plan of the first size that covers all reachable cities.

## Reproduce

From the project directory in a Python 3.12 environment, run

```sh
python -m pip install -r requirements.txt
python src/overlap.py
python -m unittest discover -s tests
```

The script rebuilds the dataset, result tables and figure locally. To explore another scenario, change the partner list or analysis year in the script and rerun it. The findings above refer to the checked-in 2025 scenario.
