# Roadmap: Contribution Collection Analysis

**Goal:** analyse how well employers pay social security contributions, and where collection effort should go first.
**Time:** 7 days, 3–4 h/day. **Stack:** Python, pandas, NumPy, Matplotlib, Git.
**Rule:** all data is simulated. No real CNPS records, names or internal documents.

---

## Phase 0: Setup (Day 1, 30 min)
**Why:** a clean repo from the start shows recruiters how you work.
**What:** an empty, structured project on `github.com/untitled-frequency`.
**How:**
```
contribution-collection-analysis/
├── data/            # generated CSV files
├── src/             # generate.py, clean.py, analyse.py
├── figures/
├── README.md
├── requirements.txt
└── .gitignore       # .venv/, __pycache__/
```
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install pandas numpy matplotlib
pip freeze > requirements.txt
```
- [ ] Repo created and first commit pushed

## Phase 1: Frame the questions (Day 1)
**Why:** questions decide which data you need. Without them you just make charts.
**What:** four questions and their metrics, written in the README.
**How:**

| Question | Metric |
|---|---|
| How much is collected? | Collection rate = paid / due |
|    | Late payment rate by sector and size |
| How old is the unpaid money? | Arrears aged 0–30, 31–90, 91–180, 180+ days |
| Whom to contact first? | Ranking by amount owed and age |

- [ ] Questions and metric definitions written

## Phase 2: Generate the data (Day 2)
**Why:** real records are confidential. Simulation also lets you state your assumptions openly.
**What:** about 300 employers and 24 months of declarations.

| File | Columns |
|---|---|
| `employers.csv` | employer_id, sector, size, region |
| `contributions.csv` | employer_id, period, amount_due, due_date |
| `payments.csv` | employer_id, period, amount_paid, payment_date |

**How:**
- Fix a seed: `rng = np.random.default_rng(42)`.
- Draw amounts from a log-normal distribution, scaled by company size.
- Give each employer a payment behaviour: regular, late, partial or defaulting.
- Add a few deliberate errors: duplicates, missing dates, negative amounts.
- Set due dates with a rule you choose, and label it as an assumption.
- Fix an "as of" date for measuring arrears.

- [ ] `generate.py` produces the same files on every run

## Phase 3: Clean and check (Day 3)
**Why:** reconciliation is the link with your internship, and bad data gives wrong conclusions.
**What:** one clean table, one row per employer and month, plus a log of problems found.
**How:**
- Remove exact duplicates and flag invalid amounts.
- Sum partial payments **before** merging, so amounts due aren't counted twice.
- Left-join contributions to payments on `employer_id` and `period`.
- Compute `outstanding` and `days_late`.
- Decide how to treat a missing payment date, and write it down.
- Check: total due is the same before and after the merge.

- [ ] `clean.py` runs and prints how many rows were fixed or removed

## Phase 4: Analyse (Days 4–5)
**Why:** this is where you show financial reasoning, not just code.
**What:** an answer to each of the four questions, with 4 charts.
**How:**
1. Monthly collection rate: line chart.
2. Late payment rate by sector and size: bar chart.
3. Arrears by age band: stacked bar. Use `pd.cut`.
4. Priority list: top 20 employers by outstanding amount and age.

Under each chart, write two sentences: **what it shows** and **what you would do**.
Your findings reflect the behaviour you simulated, so present them as a demonstration of the method, not facts about employers.

- [ ] Figures saved in `figures/`
- [ ] Two totals verified by hand

## Phase 5: Document (Day 6)
**Why:** most recruiters read the README, not the code.
**What:** a one-page README.
**How:** include, in order:
1. The problem, in three lines
2. A statement that the data is simulated
3. The questions and metrics
4. Two or three charts with findings
5. Assumptions and limits
6. How to run it

- [ ] Someone else can understand it in two minutes

## Phase 6: Review and publish (Day 7)
**Why:** a project that fails to run hurts more than no project.
**What:** a tested, public repo, linked on your CV.
**How:**
- Clone into a new folder and run everything from zero.
- Check that there's no secret or personal data in the files or commit history.
- Pin the repo on your GitHub profile.
- Add one CV entry and, if you like, a LinkedIn post about what you learned.

```bash
python src/generate.py && python src/clean.py && python src/analyse.py
```
- [ ] Published and linked

---

## If you fall behind
Keep questions 1 and 3. A small finished project beats a large unfinished one.

## Later, not this week
Dashboard, late payment prediction, automated tests.

## Interview check
Can you explain why you chose each metric, what your assumptions were, and what you would change with real data?