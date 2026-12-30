# Which maize market pays more after costs?

Suppose a grower has 500 kg of maize to sell in three days. The distant market
quotes KES 52/kg and the nearby one quotes KES 50/kg. At those prices, the
nearby market returns KES 23,625 and the distant market KES 22,920. The
extra KES 2/kg fails to cover the longer trip.

This Kenya illustration uses **entirely synthetic prices and costs**. The
experiment tests a decision rule. No farmer records or market feeds are used.

## Run from the repository root

Python 3.10 or later, standard library only. Both runs print JSON.

```sh
python -B market.py
python -B market.py --kg 800 --horizon 5 --details
python -B -m unittest test_market -v
```

## What the backtest measures

The generator creates two daily price series with seasonal movement, noise
and gaps in the published quotes. A separate ledger keeps the simulated sale
prices for scoring. After 84 days of history, the tool evaluates 180 consecutive
decision dates. Each trial represents an alternative shipping decision.

1. Set the same cutoff for both markets. Use only quotes available by that
   day. Require a current price, a same-weekday anchor from the previous week
   and at least 28 complete training pairs per market. If any check fails,
   withhold the comparison and record the first reason.
2. Compare the current quote with an expanding-window linear regression.
   For each horizon of 1–6 days, estimate the price change from the gap between
   the last week's matching weekday price and today's price. Fit separately
   for each market. Pair dates by calendar day and require the training sale
   date to fall on or before the cutoff. Missing dates never move the labels.
3. Choose the market with higher expected net proceeds. For a tie choose
   the nearby market. Net proceeds equal the sale value after spoilage,
   less handling on shipped weight and the fixed haul cost.
4. Score both methods on the same eligible dates. Regret is the net proceeds
   at the better market on the sale date minus the proceeds at the selected
   market. Price MAE averages absolute forecast errors across both markets.

## Reproducible example

The default run scores 153 of 180 decisions (85% coverage). Thirteen dates
had stale quotes and 14 lacked the previous week's matching price.

| Method | Price MAE, KES/kg | Mean regret, KES/shipment | Best choice or tie |
| --- | ---: | ---: | ---: |
| Last quote | 2.0594 | 697.87 | 39/153 |
| Weekly regression | 1.0617 | 83.79 | 127/153 |

The generator deliberately contains a weekly cycle. These figures describe
one simulation and cannot establish farmer savings. The model assumes sales
clear at one price, ignores the cost of withholding advice and does not
consider storage. A field trial would need time-stamped quotes, actual costs,
out-of-season testing and an alternative for days without reliable prices.
