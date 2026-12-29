# Contribution Collection Analysis

Social security institutions depend on employers paying contributions in full and on time.
This project measures how much is collected, who pays late, and how old the arrears are.
It then ranks the employers a collection team should contact first.

> **All data is simulated.** It contains no real CNPS records, names or internal documents. The results demonstrate a method and say nothing about real employers.

## Questions and metrics

| Question | Metric |
|---|---|
| How much of what is due gets collected? | Gross rate = total paid / total due. On-time rate = paid by due date / total due |
| Which sectors and sizes struggle? | Late rate = share of declarations not fully paid by the due date. Partial rate = share paid more than 0 but less than due |
| How old are the arrears? | Outstanding amount aged 0–30, 31–90, 91–180 and 180+ days |
| Whom to contact first? | Top 20 employers by outstanding amount × days late of the oldest unpaid item, and their share of all arrears |

**As-of date:** 31 December 2026. Only contributions due by then are analysed, and later payments are ignored.

## Findings

### Collection over time
![Monthly collection efficiency](figures/monthlyEfficiency.png)

**Shows:** For periods up to May 2026, 80–86% of the amount due was eventually collected, but only 46–49% of it by the due date. Across all due months the rates are 79% and 47%.

**Action:** Send reminders before the due date, and track on-time and gross collection separately.

The fall to 54% by November 2026 mostly reflects recent months having had less time to be paid, since the on-time rate stayed stable.

### Age of arrears
![Outstanding arrears by age](figures/arrears_aging.png)

**Shows:** About 724 million FCFA is outstanding, and 60% of it (432 million) is more than 180 days old.

**Action:** Escalate debts over 180 days to audit or formal recovery, and use reminders for newer ones before they age.

### Where to start
![Top 20 employers to contact first](figures/top_20_priority.png)

**Shows:** 20 of the 300 employers hold 63% of all arrears.

**Action:** Assign these accounts to collectors first, starting with employer 277, which alone holds 7%.

## Assumptions and limits

- 300 employers with monthly contributions (7,200 rows), generated with a fixed random seed (42).
- Amounts are made up: a base by employer size with log-normal variation, scaled by 10,000 FCFA.
- Contributions are due on the 15th of the following month.
- Payment behaviour was chosen by me: 50% regular, 20% late, 20% partial, 10% defaulting. The patterns found reflect these choices.
- Errors were added on purpose (duplicates, missing payment dates, negative amounts). Duplicates and negative amounts are removed.
- A payment with no date counts as paid, but not as paid on time.
- The priority score uses the oldest unpaid item and does not estimate the chance of recovery. Here 19 of the top 20 share the same maximum age (684 days), so the amount largely decides their order.
- Payment behaviour was not linked to sector or size, so differences between those groups are due to chance.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/generate.py && python src/clean.py && python src/analyse.py
```

Charts are saved in `figures/` and the priority list in `data/top_20_priority.csv`.