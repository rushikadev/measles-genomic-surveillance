"""Rank states by kindergarten vaccine-exemption rate (2025-26) and plot the ranking."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd
from measles_utils import ABBR, clean_cdc_exemptions

SRC = (sys.argv[1] if len(sys.argv) > 1 else
       "data/raw/Vaccination_Coverage_and_Exemptions_among_Kindergartners_20261123.csv")
ex = clean_cdc_exemptions(pd.read_csv(SRC))
ex = ex[ex["state"].isin(ABBR.values())]
ex.to_csv("data/raw/cdc_exemptions_state.csv", index=False)

cur = ex[ex["school_year"] == "2025-26"].copy()
prev = ex[ex["school_year"] == "2024-25"].set_index("state")["any_exemption"]
cur["change_pts"] = (cur["any_exemption"] - cur["state"].map(prev)).round(1)
cur["rank"] = cur["any_exemption"].rank(ascending=False, method="min")
cur = cur.sort_values("any_exemption", ascending=False)

gen = pd.read_csv("results/state_coverage_genomes.csv")[["state", "n_genomes"]]
cur = cur.merge(gen, on="state", how="left")
cols = ["rank", "state", "any_exemption", "nonmedical_exemption",
        "medical_exemption", "change_pts", "n_genomes"]
cur[cols].to_csv("results/exemption_ranking_2025_26.csv", index=False)

print("States ranked:", int(cur["any_exemption"].notna().sum()),
      "| missing 2025-26 value:", cur[cur["any_exemption"].isna()]["state"].tolist())
print("\nHighest 12:")
print(cur[cols].head(12).to_string(index=False))
print("\nLowest 5:")
print(cur.dropna(subset=["any_exemption"])[cols].tail(5).to_string(index=False))

plot = cur.dropna(subset=["any_exemption"]).sort_values("any_exemption")
has = plot["n_genomes"].fillna(0) > 0
fig, ax = plt.subplots(figsize=(7, 11))
ax.barh(plot["state"], plot["any_exemption"], color=["#1f77b4" if h else "#bbbbbb" for h in has])
ax.set_xlabel("Kindergartners exempt from at least one vaccine, 2025-26 (%)")
ax.set_title("Kindergarten vaccine-exemption rate by state, 2025-26", fontsize=11)
ax.tick_params(axis="y", labelsize=7)
ax.legend(handles=[Patch(color="#1f77b4", label="Has eligible D8 genomes"),
                   Patch(color="#bbbbbb", label="No eligible D8 genomes")],
          loc="lower right", fontsize=8, frameon=False)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
plt.tight_layout()
plt.savefig("results/exemption_ranking.png", dpi=200)
print("\nSaved results/exemption_ranking.png")
