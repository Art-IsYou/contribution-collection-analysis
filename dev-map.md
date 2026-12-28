# Roadmap: Contribution Collection Analysis (detailed)

**Target:** analyse how well employers pay social security contributions, and where collection effort should go first.  
**Time:** 7 days, 3–4 h/day. **Stack:** Python, pandas, NumPy, Matplotlib, Git.  
**Rule:** all data is simulated. No real CNPS records, names or internal documents.

**How to use this:** do one step, run the script, pass its check, commit. Then move on.  
**Names used:** `employerId`, `amountDue`, `dueDate`, `amountPaid`, `paymentDate`.

---

## Phase 0: Setup (Day 1)

```text
contribution-collection-analysis/
├── data/            # CSV files
├── src/             # generate.py, clean.py, analyse.py
├── figures/
├── README.md
├── requirements.txt
└── .gitignore       # .venv/, __pycache__/
```

- [x] Repo created and first commit pushed

## Phase 1: Frame the questions (Day 1) 

|Question|Metric|Decision it drives|
|---|---|---|
|1. How much of what is due gets collected?|Gross rate = total paid / total due. On-time rate = paid by due date / total due|Separate timing delays from real gaps|
|2. Which sectors and sizes struggle?|Late rate = share of declarations not fully paid by the due date. Partial rate = share paid more than 0 but less than due|Where to send reminders and audits|
|3. How old are the arrears?|Outstanding by age: 0–30, 31–90, 91–180, 180+ days|Recent oversights vs. high risk|
|4. Whom to contact first?|Top 20 by outstanding × days late, and their share of all arrears|Where collectors spend time|

- [x] Questions, formulas and "as of" rule written in the README

---

## Phase 2: Generate the data (Day 2) — `src/generate.py`

### 2.1 Imports, seed and settings 

- **What:** imports, one random generator, and fixed values (number of employers, sectors, regions, sizes).
- **How:** `np.random.default_rng(42)`. Use `rng` for **every** random draw.
- **Why:** the same seed gives the same data on every run, so your results can be reproduced.

### 2.2 Employers table 

- **What:** 300 rows: `employerId`, `sector`, `size`, `region`.
- **How:** `rng.choice` with `p=` probabilities that add up to 1.
- **Why:** these are the segments you compare in question 2.
- **Check:** `employers["size"].value_counts()` shows mostly small employers.

### 2.3 Contributions table 

- **What:** one row per employer per month: 7,200 rows.
- **How:** each employer gets a base amount from its size, varied with a log-normal draw, then varied slightly each month. Due date = 15th of the following month.
- **Why:** log-normal values are always positive, with a few much larger ones, which suits money amounts.
- **Assumptions to comment:** the due-date rule, and the 10,000 FCFA multiplier (made up).
- **Check:** `len(contributions)` is 7200.

### 2.4 Payment behaviour

- **What:** each employer is `regular`, `late`, `partial` or `defaulting` (50 / 20 / 20 / 10%).
- **How:** a dictionary from `employerId` to behaviour. For each contribution:

|Behaviour|Payment rows|Amount|Date|
|---|---|---|---|
|regular|1|full|1–14 days before due|
|late|1|full|1–179 days after due|
|partial|1 to 3|30–90% in total|14 days before to 89 after|
|defaulting|0|none|none|

- **Why:** this creates the patterns your analysis should find.
- **Fix to make in the partial branch:** give each installment a different day, using `rng.choice(np.arange(-14, 90), size=n, replace=False)`, then sort. Otherwise two real installments can be identical and later be removed as "duplicates".
- **Do not** save the behaviour in `employers.csv`. A real institution would not know this label in advance.
- **Check:** pick one partial employer and month. Payments add up to less than `amountDue`.
- [x] Done

### 2.5 "As of" date

- **What:** remove payments that happen after 31 December 2026.
- **How:** create `as_of_date` with `pd.Timestamp`, then filter `payments` with a boolean condition.
- **Why:** on your analysis date, future payments do not exist yet.
- **Check:** the latest `paymentDate` is on or before `as_of_date`.
- [x] Done

### 2.6 Add deliberate errors (after the filter)

- **What:** about 1% duplicated payment rows, 1% missing payment dates, 0.5% negative amounts.
- **How, in this order:**
    1. Pick row labels with `rng.choice(payments.index, size=..., replace=False)`.
    2. Set those dates to `pd.NaT` using `.loc`.
    3. Pick other rows and make `amountPaid` negative.
    4. Sample some rows (`.sample(..., random_state=rng)`) and append them with `pd.concat(..., ignore_index=True)`.
- **Why:** this gives `clean.py` real problems to solve. It goes after the filter because a missing date would otherwise be filtered out.
- **Check:** print the number of missing dates, negative amounts and duplicates.
- [ ] Done

### 2.7 Save the files

- **What:** `employers.csv`, `contributions.csv`, `payments.csv` in `data/`.
- **How:** `.to_csv(..., index=False)`. Run the script from the project root.
- **Why:** the next script reads these files and does not depend on this one's memory.
- **Check:** run twice. The files must be identical (commit after the first run, then `git diff` should show nothing).
- [ ] Done

---

## Phase 3: Clean and check (Day 3) — `src/clean.py`

### 3.1 Load

- **How:** `pd.read_csv`, with `parse_dates=` for `dueDate` and `paymentDate`.
- **Why:** CSV stores dates as text, and you need real dates to compare them.
- **Check:** `.dtypes` shows datetime columns.

### 3.2 Remove duplicates

- **How:** `drop_duplicates()` on payments. Record the row count before and after.
- **Why:** a payment counted twice inflates collection.

### 3.3 Handle invalid amounts and missing dates

- **How:** move negative payments to a separate table (your problem log), then drop them. Keep rows with missing dates.
- **Rule to document:** a payment without a date counts toward `totalPaid` but not `paidByDue`.
- **Why:** the money exists, but you cannot prove it was on time.

### 3.4 Aggregate payments

- **What:** one row per `employerId` and `period`.
- **How:** first create a column holding `amountPaid` only when `paymentDate <= dueDate`, else 0 (you need to merge `dueDate` in from contributions, or use `.map`). Then `groupby` and `agg`: `totalPaid`, `paidByDue`, `latestPaymentDate`.
- **Why:** merging installments directly would repeat `amountDue` and double-count it.

### 3.5 Merge

- **How:** left-join contributions with the aggregate on both keys. Fill missing `totalPaid` and `paidByDue` with 0.
- **Why:** a left join keeps defaulters, who have no payments.
- **Check:** still 7,200 rows and the same total `amountDue`.

### 3.6 Flags and balances

- `isDue`: `dueDate <= as_of_date`
- `outstanding`: `amountDue - totalPaid`
- `isPartial`: paid more than 0 and less than due
- `isLate`: due, and `paidByDue < amountDue`
- `daysLate`: days from `dueDate` to `as_of_date` where due and `outstanding > 0`, otherwise 0

**Why:** every chart is built from these columns.

### 3.7 Save and report

- **How:** save `data/clean.csv` and print how many rows each rule changed.
- [ ] `clean.py` runs and prints its log

---

## Phase 4: Analyse (Days 4–5) — `src/analyse.py`

**Start:** load `clean.csv` and keep only `isDue` rows, so December 2026 does not distort results. Do each chart as: build a small table, print it, then plot it.

### 4.1 Monthly efficiency

- **How:** `groupby("period")`, sum the amounts, **then** divide. Line chart with two lines.
- **Why:** dividing sums weights large contributions properly. Averaging percentages does not.
- **Note:** recent months have had less time to be paid, so expect a lower gross rate.

### 4.2 Sector and size

- **How:** merge `employers.csv`, group, take the mean of `isLate` and `isPartial`. Grouped bar charts.
- **Why:** the mean of a True/False column is a rate.

### 4.3 Arrears aging

- **How:** rows with `outstanding > 0`, then `pd.cut(daysLate, bins=[0, 30, 90, 180, np.inf])`. Sum `outstanding` per band.
- **Why:** older debt is usually harder to recover.

### 4.4 Priority list

- **How:** per employer, sum `outstanding` and take the maximum `daysLate`. Score = the product. Sort, take 20, then cumulative sum divided by **all** arrears.
- **Why:** it combines size and age of the debt. Using the oldest item is your assumption.

### 4.5 Interpret

- **How:** save each figure with `plt.savefig` in `figures/`. Write two sentences under each: what it shows, what you would do.
- **Why:** this shows financial reasoning. Present findings as a demonstration on simulated data.
- [ ] Figures and `top_20_priority.csv` saved
- [ ] One month's gross rate and one employer's `outstanding` verified by hand

---

## Phase 5: Document (Day 6) — `README.md`

**Why:** many recruiters read only this. Keep it to one page, in this order:

1. The problem, in three lines
2. A statement that the data is simulated
3. Questions, metrics and "as of" date
4. Two or three charts with findings
5. Assumptions and limits (made-up amounts, behaviour you chose, missing dates, partial payments)
6. How to run it

- [ ] Someone else understands it in two minutes

## Phase 6: Review and publish (Day 7)

1. `pip freeze > requirements.txt`
2. Clone into a new folder, create a new `.venv`, `pip install -r requirements.txt`.
3. Run `python src/generate.py && python src/clean.py && python src/analyse.py`.
4. Check files and commit history for secrets or personal data.
5. Make the repo public, pin it, add one CV entry.

- [ ] Published and linked

---

## If you fall behind

Keep questions 1 and 3. A small finished project beats a large unfinished one.

## Later, not this week

Dashboard, late payment prediction, automated tests.

## Interview check

Why separate gross and on-time collection? How did you avoid double-counting installments? How would you change the priority score with real data?