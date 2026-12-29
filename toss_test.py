"""Does the toss decision matter in the IPL? Two hypothesis tests.

    python toss_test.py path/to/matches.csv
"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "matches.csv")
df = df[df["winner"].notna()]                       # leave out no-result matches
won = df["toss_winner"] == df["winner"]

# Test 1. H0: the toss winner wins half of all matches.
t1 = binomtest(int(won.sum()), len(won), 0.5)
ci = t1.proportion_ci(0.95, method="wilson")
print(f"Toss winner won {won.sum()} of {len(won)} ({won.mean():.1%}), "
      f"95% CI {ci.low:.1%} to {ci.high:.1%}, p = {t1.pvalue:.3f}")

# Test 2. H0: the toss winner's win rate is the same for fielding and batting first.
table = pd.crosstab(df["toss_decision"], won)
chi2, p, _, _ = chi2_contingency(table)
rate, n = won.groupby(df["toss_decision"]).mean(), df["toss_decision"].value_counts()
diff = rate["field"] - rate["bat"]
se = np.sqrt(sum(rate[k] * (1 - rate[k]) / n[k] for k in ("field", "bat")))
print(f"Field first {rate['field']:.1%} (n={n['field']}), bat first {rate['bat']:.1%} (n={n['bat']})")
print(f"Difference {100 * diff:.1f} points, 95% CI {100 * (diff - 1.96 * se):.1f} to "
      f"{100 * (diff + 1.96 * se):.1f}, chi-square = {chi2:.2f}, p = {p:.4f}")

# Is the gap just a change of era? Compare within each season (Mantel-Haenszel).
num = den = 0
for _, g in df.assign(won=won, year=df["date"].str[:4]).groupby("year"):
    f, b = g[g["toss_decision"] == "field"]["won"], g[g["toss_decision"] == "bat"]["won"]
    num += f.sum() * (~b).sum() / len(g)
    den += (~f).sum() * b.sum() / len(g)
print(f"Season-adjusted odds ratio (field vs bat) = {num / den:.2f}")
