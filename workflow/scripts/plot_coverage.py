"""Scatter: state kindergarten MMR coverage (2025-26) vs eligible D8 genome count."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import spearmanr

m = pd.read_csv("results/state_coverage_genomes.csv").dropna(subset=["mmr_2025_26"])
have = m[m["n_genomes"] > 0]
none = m[m["n_genomes"] == 0]
rho, p = spearmanr(have["mmr_2025_26"], have["n_genomes"])
print(f"Spearman (states with genomes, n={len(have)}): rho={rho:.2f}, p={p:.2f}")

fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(have["mmr_2025_26"], have["n_genomes"], s=32, color="#1f77b4",
           label=f"States with eligible genomes (n={len(have)})")
ax.scatter(none["mmr_2025_26"], [0.7] * len(none), marker="x", color="#d62728",
           label=f"No eligible genomes (n={len(none)}, shown at bottom)")
ax.set_yscale("log")
ax.set_ylim(0.5, 600)
ax.set_yticks([1, 10, 100])
ax.set_yticklabels(["1", "10", "100"])

for s in ["Utah", "Arizona", "Idaho", "Texas", "Wisconsin", "Minnesota", "South Carolina"]:
    r = m[m["state"] == s]
    if len(r):
        x, y = r["mmr_2025_26"].iloc[0], max(r["n_genomes"].iloc[0], 0.7)
        ax.annotate(s, (x, y), textcoords="offset points", xytext=(5, 5), fontsize=8)

ax.set_xlabel("Kindergarten MMR coverage, 2025-26 (%)")
ax.set_ylabel("Eligible D8 genomes, 2025-2026 (log scale)")
ax.set_title("State MMR coverage vs. available genomes\n"
             f"Spearman rho = {rho:.2f}, p = {p:.2f} (states with genomes)", fontsize=11)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(loc="upper left", fontsize=8, frameon=False)
plt.tight_layout()
plt.savefig("results/coverage_vs_genomes.png", dpi=200)
print("Saved results/coverage_vs_genomes.png")
