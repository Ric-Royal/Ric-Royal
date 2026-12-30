# Which fields deserve a second look?

An agricultural field officer in Kenya has ten days of rain readings and three
satellite observations. Which fields should the team revisit? This demonstration
compares rainfall and greenness over the same calendar days across years.
All readings are synthetic. The output is a review flag, never a planting
recommendation, yield estimate or insurance decision.

From the repository root, run these commands with Python 3.10 or later.

```sh
python -B climate.py
python -B climate.py --gap
python -B -m unittest test_climate
```

| Scenario | Rainfall | Change in NDVI | Result |
| --- | --- | --- | --- |
| Complete readings | 30 mm vs 60 mm median | −0.14 | `field_review` |
| Last reading missing | 9 of 10 days | Withheld | `withhold` |

The last rain reading in the first run is zero. Removing it in the second run
changes the decision. A day with no recorded measurement could have been wet.

## How the comparison works

1. Supply one field's daily records to `screen(rows, cutoff)`. Use the tenth
   day of the month as the cutoff. Each record includes the observation date
   and the date it became available. Exclude any later data.
2. Require all ten daily gauge readings and at least two clear satellite images
   on the example schedule of days 3, 6 and 9. Exclude invalid or flagged values.
3. Select the same month in the past five years. Keep years with complete rain
   observations and vegetation data on each usable current image date. Require
   at least four matched years and a positive median rain total.
4. Compare total rainfall with the median of historical totals. Compare median
   greenness with the median of the corresponding yearly medians.

The illustrative review thresholds are rainfall below 70% of the reference
and a drop of over 0.08 in the normalized difference vegetation index (NDVI).
Two flags prompt a field review. A single flag calls for a closer look at the
disagreement. Otherwise, continue monitoring.

## What the example leaves open

[NASA's overview of vegetation measurements](https://science.nasa.gov/earth/earth-observatory/global-maps/vegetation/)
explains how satellite imagery tracks greenness. The example uses its own
fictional observation schedule. It reads no NASA data.

Before field use, account for actual satellite revisit times, reporting delays,
irrigation, crop stage and the lag between rainfall and vegetation response.
Compare flags with independent field visits across seasons. Measure missed
cases, unnecessary visits and how frequently incomplete evidence stops a check.
