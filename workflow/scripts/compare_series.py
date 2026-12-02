"""Compare MMR vs MMR (PAC) coverage against genome availability, by state."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import spearmanr

base = pd.read_csv("results/state_coverage_genomes.csv")
pac = pd.read_csv("data/raw/cdc_pac_state.csv")
pac_w = (pac[pac["school_year"].isin(["2024-25", "2025-26"])]
         .pivot_table(index="state", columns="school_year", values="mmr_coverage", aggfunc="first")
         .rename(columns={"2024-25": "pac_2024_25", "2025-26": "pac_2025_26"})
         .reset_index())
m = base.merge(pac_w, on="state", how="left")
m.to_csv("results/state_coverage_genomes_pac.csv", index=False)
print("Missing PAC 2025-26:", m[m["pac_2025_26"].isna()]["state"].tolist())

have = m[m["n_genomes"] > 0]
rows = []
for yr in ["2024_25", "2025_26"]:
    for series, col in [("MMR", f"mmr_{yr}"), ("MMR (PAC)", f"pac_{yr}")]:
        ok = have.dropna(subset=[col])
        for outcome in ["n_genomes", "n_quarters"]:
            rho, p = spearmanr(ok[col], ok[outcome])
            rows.append({"school_year": yr.replace("_", "-"), "series": series,
                         "outcome": outcome, "n_states": len(ok),
                         "rho": round(rho, 2), "p": round(p, 3)})
res = pd.DataFrame(rows)
res.to_csv("results/coverage_series_comparison.csv", index=False)
print(res.to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
for ax, (label, col) in zip(axes, [("MMR", "mmr_2025_26"), ("MMR (PAC)", "pac_2025_26")]):
    d = m.dropna(subset=[col])
    h, n = d[d["n_genomes"] > 0], d[d["n_genomes"] == 0]
    rho, p = spearmanr(h[col], h["n_genomes"])
    ax.scatter(h[col], h["n_genomes"], s=28, color="#1f77b4", label=f"With genomes (n={len(h)})")
    ax.scatter(n[col], [0.7] * len(n), marker="x", color="#d62728", label=f"No genomes (n={len(n)})")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 600)
    ax.set_yticks([1, 10, 100])
    ax.set_yticklabels(["1", "10", "100"])
    for s in ["Utah", "Arizona", "Idaho", "Texas", "South Carolina"]:
        r = d[d["state"] == s]
        if len(r):
            ax.annotate(s, (r[col].iloc[0], max(r["n_genomes"].iloc[0], 0.7)),
                        textcoords="offset points", xytext=(4, 4), fontsize=8)
    ax.set_title(f"{label}, 2025-26\nSpearman rho = {rho:.2f}, p = {p:.2f}", fontsize=10)
    ax.set_xlabel("Kindergarten coverage (%)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
axes[0].set_ylabel("Eligible D8 genomes (log scale)")
plt.tight_layout()
plt.savefig("results/coverage_series_comparison.png", dpi=200)
print("Saved results/coverage_series_comparison.png")
