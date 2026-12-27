# Bonus: do night users order more during the day too?

No clear increase. Delivered day orders per assigned user, 8 weeks before vs 8 weeks after launch:

| Users | Before | After | Change |
|---|---|---|---|
| Ordered at night (8,968) | 3.454 | 3.439 | -0.015 |
| Never ordered at night (33,032) | 3.399 | 3.437 | +0.038 |

Difference in change: -0.053 (95% CI -0.114 to 0.008, p = 0.09). This is not statistically significant.
Limit: night users chose to order at night, so this is not proof of cause.

Code (run after the notebook, which creates `df` and `exp`):

```python
from scipy import stats

day = df[~df.is_night]
u = exp[["customer_id"]].copy()
for name, part in [("before", day[~day.since_launch]), ("after", day[day.since_launch])]:
    u[name] = u.customer_id.map(part.groupby("customer_id").size()).fillna(0)
night_ids = df[df.since_launch & df.is_night].customer_id
u["night_user"] = u.customer_id.isin(night_ids)
u["change"] = u.after - u.before
print(u.night_user.value_counts())
print(u.groupby("night_user")[["before", "after", "change"]].mean())

a, b = u[u.night_user].change, u[~u.night_user].change
diff = a.mean() - b.mean()
se = (a.var()/len(a) + b.var()/len(b)) ** 0.5
print(diff, diff - 1.96*se, diff + 1.96*se)
print(stats.ttest_ind(a, b, equal_var=False).pvalue)
```
