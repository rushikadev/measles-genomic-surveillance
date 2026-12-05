"""Which states make up each genetic cluster, with each state's exemption rate."""
import sys
import pandas as pd

K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
mem = pd.read_csv("results/persistence_membership.csv", index_col=0, parse_dates=["collection_date"])
ex = pd.read_csv("results/exemption_ranking_2025_26.csv").set_index("state")["any_exemption"]

rows = []
for c, g in mem.groupby(f"cluster_{K}"):
    if len(g) < 3:
        continue
    top = g["state"].value_counts()
    top3 = "; ".join(f"{s} {n}" + (f" ({ex[s]:.1f}%)" if s in ex.index else " (no CDC data)")
                     for s, n in top.head(3).items())
    rows.append({"cluster": c, "n_genomes": len(g), "n_states": g["state"].nunique(),
                 "first": g["collection_date"].min().strftime("%Y-%m"),
                 "last": g["collection_date"].max().strftime("%Y-%m"),
                 "span_days": (g["collection_date"].max() - g["collection_date"].min()).days,
                 "top_states (any-exemption rate)": top3})
out = pd.DataFrame(rows).sort_values("n_genomes", ascending=False)
print(f"Clusters with 3+ genomes at {K} substitutions: {len(out)}")
print(out.to_string(index=False))

out.to_csv(f"results/cluster_composition_{K}.csv", index=False)
