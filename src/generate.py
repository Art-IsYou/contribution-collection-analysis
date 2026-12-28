import pandas as pd
import numpy as np 

rng = np.random.default_rng(42)

numEmployers = 300
sector = ["Agriculture", "Manufacturing", "Construction", "Transport", "Services", "Commerce", "Finance"]
regions = ["Centre", "Littoral", "West", "North", "Far-North", "North-West", "South", "South-West", "East", "Adamawa"]
sizes = ["small", "medium", "large"]

employers = pd.DataFrame({
    "employerId" : np.arange(1, numEmployers + 1),
    "sector" : rng.choice(sector, size=numEmployers, p=[0.25, 0.1, 0.05, 0.1, 0.25, 0.2, 0.05]),
    "size" : rng.choice(sizes, size=numEmployers, p=[0.5, 0.35, 0.15]),
    "region" : rng.choice(regions, size=numEmployers, p=[0.25, 0.25, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625])
})

periods = pd.period_range("2025-01", periods=24, freq="M")
typical = dict(small=10, medium=40, large=210)

contributionsList = []

for _, row in employers.iterrows() :
    employerBase = typical[row["size"]] * rng.lognormal(0, 0.3) * 10000

    for period in periods :
        amount = employerBase * rng.lognormal(0, 0.05)
        due = (period + 1).to_timestamp() + pd.Timedelta(days=14)

        contributionsList.append({
            "employerId" : row["employerId"],
            "period" : period,
            "amountDue" : round(amount),
            "dueDate" : due
        })

contributions = pd.DataFrame(contributionsList)

print(contributions.loc[0, "amountDue"])
print(len(contributions))

paymentsList = []
behaviour = ["regular", "late", "partial", "defaulting"]

behaviourMap = pd.DataFrame({
    "employerId": employers["employerId"],
    "behaviour": rng.choice(behaviour, size=len(employers), p=[0.5, 0.2, 0.2, 0.1])
})

behaviour_of = dict(zip(behaviourMap["employerId"], behaviourMap["behaviour"]))

for _, row in contributions.iterrows():

    beh = behaviour_of[row["employerId"]]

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

        # From 14 days before to 89 days after the due date, in time order
        offsets = np.sort(rng.integers(-14, 90, size=n))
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

# inject 0.5% of negative payments
negMask = rng.random(len(payments)) < 0.005
payments.loc[negMask, "amountPaid"] *= -1

# inject 1% of missing dates
missingDateMask = rng.random(len(payments)) < 0.01
payments.loc[missingDateMask, "paymentDate"] = pd.NaT

# inject 1% of duplicates
numDuplicates = int(round(len(payments) * 0.01))
duplicateIndices = rng.choice(payments.index, size=numDuplicates, replace=False)
duplicates = payments.loc[duplicateIndices]

# combine the duplicates and shuffle
payments = pd.concat([payments, duplicates], ignore_index=True)
payments = payments.sample(frac=1, random_state=42).reset_index(drop=True)

print(payments[payments['amountPaid'] < 0])

asOfDate = pd.Timestamp("2026-12-31")
payments["paymentDate"] = pd.to_datetime(payments["paymentDate"])
payments = payments[payments["paymentDate"] <= asOfDate]


payments.to_csv(path_or_buf='./data/payments.csv', sep=',', index=False)
contributions.to_csv(path_or_buf='./data/contributions.csv', sep=',', index=False)
employers.to_csv(path_or_buf='./data/employers.csv', sep=',', index=False)


# try:
    

# except Exception as e:
#    print(f"Error type: {type(e).__name__}")
#    print(f"Error message: {e}")

