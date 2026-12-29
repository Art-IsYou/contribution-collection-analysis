import pandas as pd
import numpy as np

rng = np.random.default_rng(42)

# Settings
numEmployers = 300
sector = ["Agriculture", "Manufacturing", "Construction", "Transport", "Services", "Commerce", "Finance"]
regions = ["Centre", "Littoral", "West", "North", "Far-North", "North-West", "South", "South-West", "East", "Adamawa"]
sizes = ["small", "medium", "large"]
asOfDate = pd.Timestamp("2026-12-31")

# Employers
employers = pd.DataFrame({
    "employerId": np.arange(1, numEmployers + 1),
    "sector": rng.choice(sector, size=numEmployers, p=[0.25, 0.1, 0.05, 0.1, 0.25, 0.2, 0.05]),
    "size": rng.choice(sizes, size=numEmployers, p=[0.5, 0.35, 0.15]),
    "region": rng.choice(regions, size=numEmployers, p=[0.25, 0.25, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625])
})

# Contributions
periods = pd.period_range("2025-01", periods=24, freq="M")
typical = dict(small=10, medium=40, large=210)

contributionsList = []

for _, row in employers.iterrows():
    # 10,000 FCFA multiplier is made up
    employerBase = typical[row["size"]] * rng.lognormal(0, 0.3) * 10000

    for period in periods:
        amount = employerBase * rng.lognormal(0, 0.05)
        due = (period + 1).to_timestamp() + pd.Timedelta(days=14)  # 15th of next month

        contributionsList.append({
            "employerId": row["employerId"],
            "period": period,
            "amountDue": round(amount),
            "dueDate": due
        })

contributions = pd.DataFrame(contributionsList)

# Payment behaviour (not saved: a real institution would not know it)
behaviour = ["regular", "late", "partial", "defaulting"]
behaviourOf = dict(zip(
    employers["employerId"],
    rng.choice(behaviour, size=len(employers), p=[0.5, 0.2, 0.2, 0.1])
))

paymentsList = []

for _, row in contributions.iterrows():
    beh = behaviourOf[row["employerId"]]

    if beh == "defaulting":
        continue  # pays nothing, so no payment rows

    if beh == "regular":
        date = row["dueDate"] - pd.Timedelta(days=int(rng.integers(1, 15)))
        installments = [(row["amountDue"], date)]

    elif beh == "late":
        date = row["dueDate"] + pd.Timedelta(days=int(rng.integers(1, 180)))
        installments = [(row["amountDue"], date)]

    else:  # partial
        total = int(round(row["amountDue"] * rng.uniform(0.3, 0.9)))
        n = int(rng.integers(1, 4))

        share = total // n
        amounts = [share] * (n - 1) + [total - share * (n - 1)]  # last one takes the remainder

        # Distinct days, from 14 before to 89 after the due date, in time order
        offsets = np.sort(rng.choice(np.arange(-14, 90), size=n, replace=False))
        dates = [row["dueDate"] + pd.Timedelta(days=int(d)) for d in offsets]

        installments = list(zip(amounts, dates))

    for amount, date in installments:
        paymentsList.append({
            "employerId": row["employerId"],
            "period": row["period"],
            "amountPaid": amount,
            "paymentDate": date
        })

payments = pd.DataFrame(paymentsList)

# Remove future payments BEFORE adding errors
payments = payments[payments["paymentDate"] <= asOfDate].reset_index(drop=True)

# Errors: 1% missing dates, 0.5% negative amounts (on different rows)
numMissing = int(round(len(payments) * 0.01))
numNegative = int(round(len(payments) * 0.005))
errorRows = rng.choice(payments.index, size=numMissing + numNegative, replace=False)

payments.loc[errorRows[:numMissing], "paymentDate"] = pd.NaT
payments.loc[errorRows[numMissing:], "amountPaid"] *= -1

# 1% duplicates, then shuffle
numDuplicates = int(round(len(payments) * 0.01))
duplicates = payments.sample(n=numDuplicates, random_state=rng)
payments = pd.concat([payments, duplicates], ignore_index=True)
payments = payments.sample(frac=1, random_state=rng).reset_index(drop=True)

# Save
employers.to_csv("./data/employers.csv", index=False)
contributions.to_csv("./data/contributions.csv", index=False)
payments.to_csv("./data/payments.csv", index=False)

print(f"Employers:         {len(employers)}")
print(f"Contributions:     {len(contributions)}")
print(f"Payments:          {len(payments)}")
print(f"Missing injected:  {numMissing}")
print(f"Negative injected: {numNegative}")
print(f"Duplicates added:  {numDuplicates}")