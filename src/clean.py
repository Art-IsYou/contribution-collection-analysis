import pandas as pd

# Load 

employers = pd.read_csv(filepath_or_buffer='./data/employers.csv')
contributions = pd.read_csv(filepath_or_buffer='./data/contributions.csv', parse_dates=["dueDate"])
payments = pd.read_csv(filepath_or_buffer='./data/payments.csv', parse_dates=["paymentDate"])

# Remove duplicates

payments = payments.drop_duplicates()
# payments.to_csv(path_or_buf='./data/payments.csv', sep=',', index=False)

# invalid amounts and missing dates
negAmount = payments[payments['amountPaid'] < 0]

paymentList = []

for _, row in payments.iterrows() :
    if row['amountPaid'] > 0 :
        paymentList.append({
            'employerId' : row['employerId'],
            'period' : row['period'],
            'amountPaid' : row['amountPaid'],
            'paymentDate' : row['paymentDate']
        })

payments = pd.DataFrame(paymentList)

# aggregate payments

payments.merge(
    contributions[['employerId', 'period', 'dueDate']],
    on=['employerId', 'period'],
    how='left'
)

payments["onTimeAmount"] = payments["amountPaid"].where(
    payments["paymentDate"] <= payments["dueDate"], 
    0
)

aggPayments = (
    payments.groupby(["employerId", "period"], as_index=False)
    .agg(
        totalPaid=("amountPaid", "sum"),
        paidByDue=("onTimeAmount", "sum"),
        latestPaymentDate=("paymentDate", "max")
    )
)