# Richard Kabiru

**Applied machine learning, scientific computing and software engineering**

Nairobi, Kenya · [Writing on Medium](https://medium.com/@Ric_Royal) · [Start Data Solutions](https://datasds.org) · [PressureML Verify](https://datasds.org/pressureml/)

I am an industrial mathematician and data scientist. I build models and test the evidence behind their predictions. Sometimes the problem is a model that fails on a later group of customers. Sometimes it is a market price quoted for the wrong day.

My agricultural background shapes the questions I ask. If a buyer offers a higher maize price, how much will the farmer actually take home after transport, handling and spoilage?

## PressureML and recent research

My latest work, **PressureML**, began with an experiment in getting four neural networks to disagree. It grew into a series of studies on optimisation, model selection, compression and the reliability of AI answers.

- **Ensembles.** In my experiments, encouraging different predictions reduced the ensemble’s log loss on 13 of 16 datasets compared with four independently trained AdamW models. The individual models got slightly worse on average.
- **Generalisation.** My checkpoint selection rule won on 20 of 26 initial tasks and only one of five new tasks. That change is why I report results from fresh tasks separately.
- **Numerical reasoning.** I ran 3B, 7B and 14B language models locally. Given records for 20 questions, the 7B model answered eight correctly. Recomputing the answers from those records gave 20 correct results. This test covered arithmetic with supplied evidence.

Read the [PressureML I–IX research account](https://medium.com/@Ric_Royal/how-i-ended-up-arguing-with-an-ai-about-the-price-of-onions-in-kenya-15fed3b5d952) or inspect the [TypeScript checker](https://github.com/Ric-Royal/sds/blob/master/src/app/pressureml/checks.ts) and its [tests for rounding, mixed currencies, missing values and conflicting figures](https://github.com/Ric-Royal/sds/blob/master/tests/pressureml.test.mjs).

## Technical skills and project evidence

| Area | What I have built or tested | Public work |
| --- | --- | --- |
| **Python and mathematical modelling** | Calculated stiffness matrices for composite materials in NumPy. Built a Tkinter interface with Matplotlib plots showing how fibre angles affect stiffness. | [Laminate analysis](https://medium.com/@Ric_Royal/building-a-composite-laminate-analysis-app-in-python-7104443e86c9) |
| **Statistics and machine learning** | Used classification, survival analysis and sequence models to study customer churn. Tuned a PySpark recommender with three-fold cross-validation. | [Spark recommender](https://github.com/Ric-Royal/Customer-Product-Recommendation/blob/master/financial_product_recommendations.ipynb) and [R coursework](https://github.com/Ric-Royal/Module-III) |
| **Forecasting and quantitative research** | Built a Streamlit app for Prophet forecasts and seasonal plots. In separate simulations, used particle filtering and walk-forward tests to compare decisions after costs. | [Forecasting app](https://github.com/Ric-Royal/forecast/blob/master/forecast1.py) |
| **Graph analytics and text retrieval** | Indexed Kenyan legislation in Neo4j from PostgreSQL. A later civic search prototype combines keyword and Qdrant vector search, reranking and cited excerpts from parliamentary debates. | [Legislative search](https://github.com/Ric-Royal/Public-Participation/blob/main/modules/knowledge_graph.py) and [network analysis](https://github.com/Ric-Royal/Fraud-Network-Analysis) |
| **AI agents and workflow automation** | Connected six Model Context Protocol tools to a REST API for project intake, status checks, messaging and approval. Tested duplicate requests, client isolation and review before release. | [MCP tools](https://github.com/Ric-Royal/sds/blob/master/services/agents/src/mcp.mjs) and [workflow tests](https://github.com/Ric-Royal/sds/blob/master/services/agents/test/worker.test.mjs) |
| **Data engineering and reporting** | Built SQL validation checks and data profiles for missing values, mixed field types and duplicate rows. I use Power BI and Excel to explain findings to people making decisions. | [Profiling code](https://github.com/Ric-Royal/sds/blob/master/services/agents/src/catalogue.mjs) and [sample report](https://github.com/Ric-Royal/sds/blob/master/public/samples/data-quality/report.md) |
| **Backend services and testing** | Built hospital payment routes with access controls, scheduled SMS reminders and recorded failed delivery attempts. Used GitHub Actions to run tests and build checks. | [MediMesh](https://github.com/Ric-Royal/MediMesh---Update/blob/improvements/services/patient-api/src/routes/payments.js), [TaskTracker](https://github.com/Ric-Royal/tasktracker/blob/master/services/taskScheduler.js) and [CI workflow](https://github.com/Ric-Royal/sds/blob/master/.github/workflows/agent-checks.yml) |
| **Agriculture and climate** | Worked on commodity price histories, market choice and rainfall gaps. I also explore how feed demand changes as a flock of sheep and goats grows. | [Agri-Insights](https://github.com/Ric-Royal/saas/blob/main/services/agri-insights/app/api/api_v1/endpoints/market_data.py) and [vegetation screening](https://github.com/Ric-Royal/Ric-Royal/blob/master/CLIMATE.md) |
| **Simulation and operations research** | Modelled road and rail capacity, freight demand, costs and dispatch in TypeScript and C# prototypes. I also work on inventory and ownership tracking. | [Rail closure simulation](https://github.com/Ric-Royal/Ric-Royal/blob/master/corridors.py) |

## Other questions I work on

**Customer retention.** For my MSc dissertation I tested a churn model on a later group of customers. Its precision–recall score dropped. I recommended monitoring changes in the customer population and recalibrating the model.

**Collective forecasting.** When people assign different probabilities to the same event, how can we compare their judgement after the outcome is known? I have prototyped a way to compare evidence and forecasts using virtual points.

**Mathematics and computing.** I keep a separate [theoretical computer science archive](https://github.com/Ric-Royal/pvsnp). My earlier projects include [customer segmentation in R](https://github.com/Ric-Royal/moringa-school-projects-R-Language) and [analysis of trade, population and churn data](https://github.com/Ric-Royal/FCC-projects).

## Selected writing

- [AI Can Be Precise, Consistent and Completely Wrong](https://medium.com/@Ric_Royal/how-i-ended-up-arguing-with-an-ai-about-the-price-of-onions-in-kenya-15fed3b5d952) — how a question about onion prices in Kenya led me to check the calculation and the source separately.
- [Building a Composite Laminate Analysis App in Python](https://medium.com/@Ric_Royal/building-a-composite-laminate-analysis-app-in-python-7104443e86c9) — how I turned a set of equations into an interactive engineering tool.
- [More writing on Medium](https://medium.com/@Ric_Royal)

## Five examples you can run

The dates below refer to development of the original projects. These smaller, AI-assisted Python examples use fictional data. The 30 tests run offline with Python 3.10 or later and the standard library.

| Project milestone | Question | Try it |
| --- | --- | --- |
| **December 2026** · [PressureML Verify](https://datasds.org/pressureml/) | Can an apparently correct percentage use the wrong market as its source? | [Check the evidence](https://github.com/Ric-Royal/Ric-Royal/blob/master/verify.py) |
| **October 2025** · CivilBot | Which approved notice was in effect on the day someone asked? | [Rank and cite notices](https://github.com/Ric-Royal/Ric-Royal/blob/master/civic.py) |
| **October 2025** · Corridor Africa | If rail service stops, which shipments have to wait? | [Simulate a closure](https://github.com/Ric-Royal/Ric-Royal/blob/master/corridors.py) |
| **December 2024** · Agri-Insights | Does a higher wholesale price cover transport, handling and spoilage? | [Compare maize markets](https://github.com/Ric-Royal/Ric-Royal/blob/master/MARKETS.md) |
| **September 2024** · Rainfall and vegetation | What changes when a zero reading becomes a missing observation? | [Screen a field](https://github.com/Ric-Royal/Ric-Royal/blob/master/CLIMATE.md) |

<details>
<summary>Run the examples and check the expected results</summary>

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
| Civic search | A weekday closing time moves from 16:00 to 18:00 on the effective date. Drafts stay out. | Each fictional notice replaces the entire previous notice in its series. The lexical search only returns an excerpt. |
| Transport | Closing the rail link cuts deliveries from 11 to 8 crates. Three wait for capacity. | Orders have priority in arrival order. The simulation does not find a system-wide optimum. |
| Market choice | Score 153 of 180 decisions. Withhold 27 because a quote is stale or a comparison is missing. | The simulation contains a weekly price cycle by design. Field performance remains unmeasured. |
| Climate | The complete series flags a field visit. Removing the final gauge reading withholds the decision. | Thresholds illustrate triage and would need local validation. |

</details>
