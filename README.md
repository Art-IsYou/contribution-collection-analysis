# contribution-collection-analysis

## What questions do the project address?
1. Collection efficiency: How much of what is due gets collected—overall and on time?

Gross collection rate = total_paid / total_due
On-time rate = paid_by_due_date / total_due

Spot cash-flow gaps vs. pure timing delays

2. Friction points: Which sectors and company sizes miss deadlines most often?

Late rate = % of declarations paid after due_date (or still unpaid)
Partial rate = % paid < amount_due

Target audits, reminders, or outreach by segment

3. Arrears aging: How old is the unpaid balance, and is it worsening?

Outstanding (amount_due - amount_paid) bucketed as of a fixed date: 0–30, 31–90, 91–180, 180+ days past due

Separate recent oversights from high-risk defaults

4. Prioritization: Whom should collectors contact first to recover the most money fast?

Priority rank: top 20 employers sorted by outstanding × days_late + % of total arrears they represent

Focus collector time where recovery impact is highest