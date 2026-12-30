"""Screen the first ten days of a month using only readings known on day ten."""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date
from math import isclose, isfinite
from statistics import median

DAYS = range(1, 11)
IMAGES = (3, 6, 9)
MIN_YEARS = 4


@dataclass(frozen=True)
class Observation:
    day: date
    available: date
    rain_mm: float | None
    ndvi: float | None = None
    gauge_ok: bool = True
    clear_sky: bool = True


def _valid(value: float | None, quality: bool, low: float, high: float) -> bool:
    return quality and value is not None and isfinite(value) and low <= value <= high


def screen(rows: Iterable[Observation], cutoff: date) -> dict:
    """Compare one field to matched calendar days in the five preceding years."""
    if cutoff.day != 10:
        raise ValueError("The review date must be day 10 of the target month")

    years = range(cutoff.year - 5, cutoff.year + 1)
    rain = {year: {} for year in years}
    green = {year: {} for year in years}
    seen = set()
    for row in rows:
        day = row.day
        if day > cutoff or row.available > cutoff:
            continue
        if day.year not in years or day.month != cutoff.month or day.day not in DAYS:
            continue
        if row.available < day or day in seen:
            raise ValueError(f"Check release date or duplicate for {day}")
        seen.add(day)
        if _valid(row.rain_mm, row.gauge_ok, 0, float("inf")):
            rain[day.year][day.day] = row.rain_mm
        if day.day in IMAGES and _valid(row.ndvi, row.clear_sky, -1, 1):
            green[day.year][day.day] = row.ndvi

    current = cutoff.year
    slots = sorted(green[current])
    matched = [
        year for year in years if year < current
        and len(rain[year]) == len(DAYS) and all(d in green[year] for d in slots)
    ]
    report = {
        "cutoff": cutoff.isoformat(),
        "valid_rain_days": len(rain[current]),
        "valid_image_days": slots,
        "reference_years": matched,
    }
    gaps = []
    if len(rain[current]) < len(DAYS):
        gaps.append("Incomplete daily rainfall")
    if len(slots) < 2:
        gaps.append("Fewer than two usable vegetation images")
    if len(matched) < MIN_YEARS:
        gaps.append("Too few comparable years")
    if gaps:
        return dict(report, status="withhold", reasons=gaps)

    rain_total = sum(rain[current].values())
    rain_base = median(sum(rain[y].values()) for y in matched)
    if rain_base == 0:
        return dict(report, status="withhold", reasons=["Zero rainfall reference"])

    def greenness(year: int) -> float:
        return median(green[year][day] for day in slots)

    ndvi_base = median(greenness(y) for y in matched)
    delta = greenness(current) - ndvi_base
    # Illustrative review triggers. Compare before rounding for display.
    low_rain = rain_total < 0.7 * rain_base
    low_green = delta < -0.08 and not isclose(delta, -0.08, abs_tol=1e-12, rel_tol=0)
    if low_rain and low_green:
        status = "field_review"
    elif low_rain or low_green:
        status = "check_disagreement"
    else:
        status = "monitor"
    return dict(
        report, status=status,
        rainfall_mm=round(rain_total, 2), baseline_mm=round(rain_base, 2),
        rainfall_change_pct=round(100 * (rain_total / rain_base - 1), 2),
        ndvi=round(greenness(current), 4), baseline_ndvi=round(ndvi_base, 4),
        ndvi_change=round(delta, 4),
    )


def example() -> list[Observation]:
    """Generate fictional April observations, including genuine rain-free days."""
    rows = []
    for year, total, ndvi in [
        (2020, 40, .58), (2021, 50, .60), (2022, 60, .62),
        (2023, 70, .64), (2024, 80, .66), (2025, 30, .48),
    ]:
        for day in DAYS:
            stamp = date(year, 4, day)
            rows.append(Observation(stamp, stamp, total / 5 if day % 2 else 0,
                                    ndvi if day in IMAGES else None))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gap", action="store_true", help="Remove the last rain reading")
    rows = example()
    if parser.parse_args().gap:
        rows[-1] = replace(rows[-1], rain_mm=None)
    print(json.dumps({"synthetic": True, **screen(rows, date(2025, 4, 10))}, indent=2))
