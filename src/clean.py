import pandas as pd

asOfDate = pd.Timestamp("2026-12-31")

# Load data
employers = pd.read_csv("./data/employers.csv")
contributions = pd.read_csv("./data/contributions.csv", parse_dates=["dueDate"])
payments = pd.read_csv("./data/payments.csv", parse_dates=["paymentDate"])

initialPaymentRows = len(payments)
initialContributionRows = len(contributions)
initialAmountDue = contributions["amountDue"].sum()

# Remove duplicates
payments = payments.drop_duplicates()
numDuplicateRows = initialPaymentRows - len(payments)

# Invalid amounts go to the problem log
invalidPayments = payments[payments["amountPaid"] <= 0]
payments = payments[payments["amountPaid"] > 0]

# Missing dates are kept: they count in totalPaid but not in paidByDue
missingDates = payments["paymentDate"].isna().sum()

# Aggregate payments to one row per employer and period
payments = payments.merge(
    contributions[["employerId", "period", "dueDate"]],
    on=["employerId", "period"],
    how="left"
)

payments["onTimeAmount"] = payments["amountPaid"].where(
    payments["paymentDate"] <= payments["dueDate"], 0
)

aggPayments = (
    payments.groupby(["employerId", "period"], as_index=False)
    .agg(
        totalPaid=("amountPaid", "sum"),
        paidByDue=("onTimeAmount", "sum"),
        latestPaymentDate=("paymentDate", "max")
    )
)

# Merge (left join keeps defaulters)
contributions = contributions.merge(aggPayments, on=["employerId", "period"], how="left")
contributions = contributions.merge(employers, on="employerId", how="left")
contributions[["totalPaid", "paidByDue"]] = contributions[["totalPaid", "paidByDue"]].fillna(0)

# Flags and balances (row by row)
contributions["isDue"] = contributions["dueDate"] <= asOfDate
contributions["outStanding"] = contributions["amountDue"] - contributions["totalPaid"]
contributions["isPartial"] = (contributions["totalPaid"] > 0) & (contributions["totalPaid"] < contributions["amountDue"])
contributions["isLate"] = contributions["isDue"] & (contributions["paidByDue"] < contributions["amountDue"])

overdue = contributions["isDue"] & (contributions["outStanding"] > 0)
contributions["daysLate"] = (asOfDate - contributions["dueDate"]).dt.days.where(overdue, 0)

# Checks
assert len(contributions) == initialContributionRows, "Merge changed the row count"
assert contributions["amountDue"].sum() == initialAmountDue, "Merge changed total amountDue"

# Save
invalidPayments.to_csv("./data/problem_log.csv", index=False)
contributions.to_csv("./data/clean.csv", index=False)

print("--- Cleaning Log ---")
print(f"Raw payment rows:        {initialPaymentRows}")
print(f"Duplicates removed:      {numDuplicateRows}")
print(f"Invalid amounts dropped: {len(invalidPayments)}")
print(f"Missing dates retained:  {missingDates}")
print(f"Clean payment rows:      {len(payments)}")
print(f"Final contribution rows: {len(contributions)}")
print(f"Partial rows:            {contributions['isPartial'].sum()}")
print(f"Late rows:               {contributions['isLate'].sum()}")
print(f"Overdue rows:            {overdue.sum()}")