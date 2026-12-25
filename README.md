# A/B testing and experiment analysis | Online checkout

**Sreenath Suman | Independent study | Synthetic data**

Python, SQLite, SciPy, statsmodels, Power BI and DAX. All amounts are NZD. No employer records or actual business outcomes.

## Does a shorter checkout increase orders?

**Hold the rollout.** More visitors bought something, but the test could not rule out too many extra support contacts. Investigate where people need help before expanding.

Variant B changed conversion by +2.39 percentage points. The upper confidence limit for extra support contacts is 1.01 points. Compare this with the 1 point safety limit.

| Checkout | Assigned | Converted | Conversion | Contacted help |
|---|---|---|---|---|
| A | 7001 | 1210 | 17.28% | 3.59% |
| B | 6999 | 1377 | 19.67% | 3.96% |

Intervals use the Newcombe method. The primary population is all assigned visitors, not just those who placed an order.

## Power BI dashboard

[![Power BI: checkout conversion, support contacts and visitor counts for variants A and B on desktop and mobile](screenshots/Checkout_Experiment.png)](screenshots/Checkout_Experiment.png?raw=true)

## Explore

![A/B testing and experiment analysis | Online checkout dashboard](Preview.png)

Open **Dashboard.html** locally in a browser. No login, connection or Python installation is needed to use it. Compare the overall result with each device. A conversion increase is not the only release criterion. Inspect the upper confidence bound for support demand.

## How the analysis works

1. A is the original form. B removes optional checkout fields. One simulated assignment per visitor, 50:50 allocation and a fixed 14,000 visitor sample. All users have a full 24 hour observation window.
2. At 18% planning conversion, 7,000 per arm detects about 1.82 points at 80% power by normal approximation. The allocation chi square test gave p = 0.987.
3. SQL deduplicates actions within each visitor, excludes late orders and retains nonconverters. A pooled two sided z test assesses conversion. The contact guardrail uses a separate Newcombe interval.
4. Require positive lift, p below 0.05, an allocation test p of at least 0.01 and an upper 95% limit below +1 percentage point for support. Decide once on all visitors. Device differences are exploratory and effects are simulated.

## Reproduce and check

Use Python 3.12 in a fresh environment in this directory. The seeded generator in [build.py](build.py) creates inputs in memory. [analysis.sql](analysis.sql) runs in SQLite. Assertions stop the build on failed checks.

~~~sh
python -m pip install -r requirements.txt
python build.py
~~~

Result tables: [inference](results/inference.csv), [summary](results/summary.csv). Summary grain: one row per variant and device. Rates in CSV files are proportions, not percentages. The HTML, Power BI source and this overview are generated. Edit the sources before rebuilding.

## Power BI

[Open the standalone Power BI report](PowerBI/Checkout_Experiment.pbix). The PBIX contains the refreshed synthetic snapshot and the revised Desktop layout. Rebuilding the source does not update this snapshot.

Open PowerBI/Study.pbip with its Report and SemanticModel folders intact. Refresh the embedded summary and compare the table with [the SQL and Python output](results/summary.csv). [Measures.dax](PowerBI/Measures.dax) is a grouped query. Where alternative scenarios, stages or cohort ages repeat the same population, measures suppress misleading totals. For a live CSV connection set the text parameter SourcePath to the absolute path of summary.csv and use [the optional query](PowerBI/Refresh-from-CSV.pq).

The Power BI report shows the core summary, not every diagnostic in the HTML.
