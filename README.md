# Richard Kabiru
**Applied AI and data science in Kenya**

I’m interested in the decisions people make with imperfect information. Which market leaves a farmer with more money after transport? Can a missing rainfall reading change a field visit? Does a citation actually support an answer?

## Selected projects, newest first

The dates refer to when I developed the underlying projects. These compact Python examples are new, AI-assisted implementations using fictional data. They run offline with Python 3.10 or later and use only the standard library.

| Original work | Question | Try it |
| --- | --- | --- |
| **December 2026** · [PressureML Verify](https://datasds.org/pressureml/) | Can an apparently correct percentage use the wrong market as its source? | [Check the evidence](https://github.com/Ric-Royal/Ric-Royal/blob/master/verify.py) |
| **October 2025** · CivilBot | Which approved notice was in effect on the day someone asked? | [Rank and cite notices](https://github.com/Ric-Royal/Ric-Royal/blob/master/civic.py) |
| **October 2025** · Corridor Africa | If rail service stops, which shipments have to wait? | [Simulate a closure](https://github.com/Ric-Royal/Ric-Royal/blob/master/corridors.py) |
| **December 2024** · Agri-Insights | Does a higher wholesale price cover transport, handling and spoilage? | [Compare maize markets](https://github.com/Ric-Royal/Ric-Royal/blob/master/MARKETS.md) |
| **September 2024** · Rainfall and vegetation | What changes when a zero reading becomes a missing observation? | [Screen a field](https://github.com/Ric-Royal/Ric-Royal/blob/master/CLIMATE.md) |

### Start with a disputed number

Imagine a market bulletin reports that maize prices rose **10%**. The price at the same market went from KES 40 to 48 per kilogram. That is a **20%** rise. A neighbouring market quotes KES 44. Switching markets would reproduce the 10% claim while breaking the comparison.

[The small verification example](https://github.com/Ric-Royal/Ric-Royal/blob/master/verify.py) returns a calculation, source references and one of three outcomes. A match requires compatible observations. A discrepancy goes to review. Missing comparability puts the calculation on hold. The [public SDS checker](https://github.com/Ric-Royal/sds/blob/master/src/app/pressureml/checks.ts) and its [tests](https://github.com/Ric-Royal/sds/blob/master/tests/pressureml.test.mjs) show related work on document totals, currencies and percentages.

### Reproduce the examples

```bash
git clone https://github.com/Ric-Royal/Ric-Royal.git
cd Ric-Royal
python -B -m unittest discover -v
python -B verify.py
python -B civic.py --as-of 2024-04-14
python -B civic.py --as-of 2024-04-15
python -B corridors.py --close trunk-rail
python -B market.py --horizon 3 --kg 500
python -B climate.py --gap
```

| Example | Expected result on the included fixtures | Limit |
| --- | --- | --- |
| Verification | Review the 10% claim, accept 20%, hold the comparison across markets. | The arithmetic cannot establish that the original observations are true. |
| Civic search | A weekday closing time moves from 16:00 to 18:00 on the effective date. Drafts stay out. | Each fictional notice replaces the entire previous notice in its series. A lexical match returns an excerpt, not legal advice. |
| Transport | Closing the rail link cuts deliveries from 11 to 8 crates. Three wait for capacity. | Orders have priority in arrival order. The simulation does not find a system-wide optimum. |
| Market choice | Score 153 of 180 decisions. Withhold 27 because a quote is stale or a comparison is missing. | The simulation contains a weekly price cycle by design. Field performance remains unmeasured. |
| Climate | The complete series flags a field visit. Removing the final gauge reading withholds the decision. | Thresholds illustrate triage and would need local validation. |

## Earlier work

I first explored [Kenyan legislative search](https://github.com/Ric-Royal/Public-Participation) in October 2024. The later CivilBot example focuses on version control and citations. The [original agricultural service](https://github.com/Ric-Royal/saas/tree/main/services/agri-insights) explored price modelling. The new example explicitly pairs the observation date with its future sale date and keeps scoring data separate from the forecast.

I also work on [time-series forecasting](https://github.com/Ric-Royal/forecast) and [product recommendations with Spark](https://github.com/Ric-Royal/Customer-Product-Recommendation).
