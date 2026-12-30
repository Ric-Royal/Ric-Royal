"""Compare two maize markets on strictly dated synthetic quotes. Python 3.10+."""

import argparse
import json
import math
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from random import Random
from statistics import fmean

DAY = timedelta(days=1)
WEEK = 7 * DAY
START = date(2025, 1, 1)
WARMUP = 84
TRIALS = 180
Series = dict[date, float]


@dataclass(frozen=True)
class Route:
    name: str
    haul_kes: float
    handling_kes_per_kg: float
    spoilage: float

    def net(self, price: float, kg: float) -> float:
        """Charge handling on shipped weight and sell only the surviving weight."""
        return kg * ((1 - self.spoilage) * price - self.handling_kes_per_kg) - self.haul_kes


ROUTES = (Route("near", 750, 0.75, 0.01), Route("far", 1750, 1.10, 0.03))


def generate() -> tuple[dict[str, Series], dict[str, Series]]:
    """Return a partial quote feed and a separate, complete synthetic scoring ledger."""
    rng = Random(71)
    feed = {route.name: {} for route in ROUTES}
    ledger = {route.name: {} for route in ROUTES}
    for i in range(WARMUP + TRIALS + 6):
        day = START + i * DAY
        base = 48 + 3 * math.sin(i / 24) + 0.012 * i
        for j, route in enumerate(ROUTES):
            cycle = 1.6 * math.sin(2 * math.pi * i / 7 + j * 2)
            local = 1.1 * math.sin(i / 12 + j)
            price = round(base + 3.4 * j + cycle + local + rng.uniform(-1.4, 1.4), 2)
            ledger[route.name][day] = price
            # Simulate different reporting gaps. Never fill gaps from the ledger.
            if i % (31 + 6 * j) != 9 and not (j and 147 <= i <= 149):
                feed[route.name][day] = price
    return feed, ledger


def valid(value: float | None) -> bool:
    return value is not None and math.isfinite(value) and value > 0


def training_pairs(series: Series, cutoff: date, horizon: int):
    """Each response must have arrived by the cutoff, including on irregular series."""
    for origin in sorted(series):
        target = origin + horizon * DAY
        if target > cutoff:
            break
        current = series[origin]
        seasonal = series.get(target - WEEK)
        actual = series.get(target)
        if all(map(valid, (current, seasonal, actual))):
            yield seasonal - current, actual - current


def predict(series: Series, cutoff: date, horizon: int) -> tuple[float, float] | str:
    """Fit a direct regression of price movement on the previous week's price gap."""
    if not 1 <= horizon <= 6:
        raise ValueError("horizon must be 1 to 6 days")
    if cutoff not in series:
        return "stale_quote" if any(d < cutoff for d in series) else "missing_market"
    current = series[cutoff]
    seasonal = series.get(cutoff + horizon * DAY - WEEK)
    if not valid(current):
        return "invalid_quote"
    if not valid(seasonal):
        return "missing_weekly_anchor"
    pairs = list(training_pairs(series, cutoff, horizon))
    if len(pairs) < 28:
        return "short_history"
    x, y = zip(*pairs)
    mx, my = fmean(x), fmean(y)
    variance = sum((v - mx) ** 2 for v in x)
    covariance = sum((a - mx) * (b - my) for a, b in pairs)
    slope = covariance / variance if variance else 0.0
    forecast = current + my + slope * (seasonal - current - mx)
    return (current, forecast) if valid(forecast) else "invalid_forecast"


def decide(feed: dict[str, Series], cutoff: date, horizon: int, kg: float) -> dict:
    """The scoring ledger is deliberately absent from the decision interface."""
    if not math.isfinite(kg) or kg <= 0:
        raise ValueError("kg must be positive and finite")
    row = {"cutoff": cutoff.isoformat(), "sale": (cutoff + horizon * DAY).isoformat()}
    prices = {}
    for route in ROUTES:
        result = predict(feed.get(route.name, {}), cutoff, horizon)
        if isinstance(result, str):
            return {**row, "hold": result, "market": route.name}
        prices[route.name] = result
    for index, method in enumerate(("last_quote", "weekly_fit")):
        quotes = {name: pair[index] for name, pair in prices.items()}
        net = {r.name: round(r.net(quotes[r.name], kg), 2) for r in ROUTES}
        row[method] = {
            "market": max(net, key=net.get),
            "kes_per_kg": {n: round(v, 4) for n, v in quotes.items()},
            "expected_net_kes": net,
        }
    return row


def backtest(horizon: int = 3, kg: float = 500, details: bool = False) -> dict:
    feed, ledger = generate()
    rows = []
    methods = ("last_quote", "weekly_fit")
    for i in range(WARMUP, WARMUP + TRIALS):
        cutoff = START + i * DAY
        row = decide(feed, cutoff, horizon, kg)
        rows.append(row)
        if "hold" in row:
            continue
        sale = cutoff + horizon * DAY
        truth = {name: quotes[sale] for name, quotes in ledger.items()}
        net = {r.name: round(r.net(truth[r.name], kg), 2) for r in ROUTES}
        row["actual_net_kes"] = net
        for method in methods:
            result = row[method]
            chosen = result["market"]
            result["regret_kes"] = round(max(net.values()) - net[chosen], 2)
            result["mae_kes_per_kg"] = fmean(
                abs(price - truth[name]) for name, price in result["kes_per_kg"].items()
            )

    scored = [row for row in rows if "hold" not in row]
    summary = {}
    for method in methods:
        results = [row[method] for row in scored]
        regrets = [r["regret_kes"] for r in results]
        summary[method] = {
            "price_mae_kes_per_kg": round(fmean(r["mae_kes_per_kg"] for r in results), 4),
            "mean_regret_kes": round(fmean(regrets), 2),
            "best_market_or_tie": regrets.count(0),
        }
    report = {
        "data": "synthetic maize prices and costs",
        "routes": [asdict(route) for route in ROUTES],
        "shipment_kg": kg,
        "horizon_days": horizon,
        "cutoffs": len(rows),
        "scored": len(scored),
        "coverage_pct": round(100 * len(scored) / len(rows), 2),
        "holds": dict(Counter(row["hold"] for row in rows if "hold" in row)),
        "methods": summary,
    }
    if details:
        report["decisions"] = rows
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=3, choices=range(1, 7))
    parser.add_argument("--kg", type=float, default=500)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if not math.isfinite(args.kg) or args.kg <= 0:
        parser.error("--kg must be positive and finite")
    print(json.dumps(backtest(args.horizon, args.kg, args.details), indent=2, allow_nan=False))
