from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

Path('./figures').mkdir(exist_ok=True)

sector = ["Agriculture", "Manufacturing", "Construction", "Transport", "Services", "Commerce", "Finance"]
size = ["small", "medium", "large"]

contributions = pd.read_csv('./data/clean.csv', parse_dates=['dueDate'])
employers = pd.read_csv('./data/employers.csv')
dueContributions = contributions[contributions['isDue']].copy()

# monthly efficiency

monthlyEfficiency = (
    dueContributions.groupby('period', as_index=False)
    .agg(
        totalDue = ('amountDue', 'sum'),
        totalPaid = ('totalPaid', 'sum'),
        collectedOnTime = ('paidByDue', 'sum')
    )
)

monthlyEfficiency['collectionRate'] = (monthlyEfficiency['totalPaid'] / monthlyEfficiency['totalDue']) * 100
monthlyEfficiency['collectionOnTimeRate'] = (monthlyEfficiency['collectedOnTime'] / monthlyEfficiency['totalDue']) * 100


ax = monthlyEfficiency.plot(
    x='period', y=['collectionRate', 'collectionOnTimeRate'], marker='o', figsize=(10, 5)
)
ax.set(title='Monthly collection efficiency', xlabel='Period', ylabel='% of amount due', ylim=(0, 100))
ax.legend(['Gross rate', 'On-time rate'])
plt.tight_layout()
plt.savefig('./figures/monthlyEfficiency.png', dpi=150)
plt.close()

print(monthlyEfficiency.round(1).to_string(index=False))

# sector and size

newColumns = employers.columns.difference(dueContributions.columns).tolist()
industry = dueContributions.merge(employers[['employerId'] + newColumns], on='employerId', how='left')  


for segment in ['sector', 'size']:
    # the mean of a True/False column is a rate
    summary = industry.groupby(segment)[['isLate', 'isPartial']].mean() * 100
    print(f'\n{summary.round(1)}')

    ax = summary.plot.bar(figsize=(9, 5), rot=0)
    ax.set(title=f'Late and partial rates by {segment}', xlabel=segment.title(), ylabel='% of declarations')
    ax.legend(['Late', 'Partial'])
    plt.tight_layout()
    plt.savefig(f'./figures/rates_by_{segment}.png', dpi=150)
    plt.close()

# arrears aging

outStandingContributions = dueContributions[dueContributions['outStanding'] > 0].copy()

outStandingContributions['agingDebt'] = pd.cut(
    outStandingContributions['daysLate'],
    bins=[0, 30, 90, 180, np.inf],
    labels=['0-30 days', '31-90 days', '91-180 days', '180+ days'],
    include_lowest=True,
)

agingDebtSummary = outStandingContributions.groupby('agingDebt', observed=False)['outStanding'].sum()

print(f'\n{agingDebtSummary.round(0)}')

ax = agingDebtSummary.plot.bar(figsize=(8, 5), rot=0)
ax.set(title='Outstanding arrears by age', xlabel='Age of debt', ylabel='Outstanding (FCFA)')
plt.tight_layout()
plt.savefig('./figures/arrears_aging.png', dpi=150)
plt.close()

# priority list

priorityList = (
    outStandingContributions.groupby('employerId', as_index=False)
    .agg(
        totalOutStanding = ('outStanding', 'sum'),
        maxDaysLate = ('daysLate', 'max'),
    )
)

priorityList['score'] = priorityList['totalOutStanding'] * priorityList['maxDaysLate']

top20 = priorityList.sort_values('score', ascending=False).head(20).copy()
# share of ALL arrears, not only of the top 20
top20['cumulativeShare'] = top20['totalOutStanding'].cumsum() / priorityList['totalOutStanding'].sum() * 100
print(f'\n{top20.round(1).to_string(index=False)}')
top20.to_csv('./data/top_20_priority.csv', index=False)

ax = top20.plot.bar(x='employerId', y='totalOutStanding', figsize=(10, 5), legend=False)
ax.set(title='Top 20 employers to contact first (in priority order)', xlabel='Employer', ylabel='Outstanding (FCFA)')
plt.tight_layout()
plt.savefig('./figures/top_20_priority.png', dpi=150)
plt.close()