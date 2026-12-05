"""Genetic clusters among sampled US genomes and how long each spans in time.

Single-linkage clusters at several thresholds (approximate substitutions, from
IQ-TREE ML distances x alignment length). A cluster whose collection dates span
12+ months is the observable analogue of PAHO's 12-month continuity criterion.
"""
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform

ALN_LEN = 15906
meta = pd.read_csv("data/raw/sample_metadata.tsv", sep="\t", parse_dates=["collection_date"])
d = pd.read_csv("results/measles_full.mldist", sep=r"\s+", skiprows=1, header=None, index_col=0)
d.columns = d.index
ids = [a for a in meta["accession"] if a in d.index]
print(f"{len(ids)} of {len(meta)} sampled US genomes found in the distance matrix")

D = d.loc[ids, ids].to_numpy() * ALN_LEN
D = (D + D.T) / 2
np.fill_diagonal(D, 0)
Z = linkage(squareform(D, checks=False), method="single")
info = meta.set_index("accession").loc[ids].copy()
info["month"] = info["collection_date"].dt.to_period("M")

rows = []
for k in [2, 5, 10, 20]:
    info["cluster"] = fcluster(Z, t=k, criterion="distance")
    info[f"cluster_{k}"] = info["cluster"]
    g = info.groupby("cluster").agg(
        n_genomes=("state", "size"), n_states=("state", "nunique"),
        n_months=("month", "nunique"),
        first=("collection_date", "min"), last=("collection_date", "max"),
        states=("state", lambda s: ", ".join(sorted(set(s)))))
    g["span_days"] = (g["last"] - g["first"]).dt.days
    g["threshold_subs"] = k
    multi = g[g["n_genomes"] >= 2]
    long = multi[multi["span_days"] >= 365].sort_values("span_days", ascending=False)
    big = g.sort_values("n_genomes", ascending=False).iloc[0]
    print(f"\n--- threshold {k} substitutions: {len(g)} clusters "
          f"({int((g['n_genomes'] == 1).sum())} singletons), {len(multi)} with 2+ genomes, "
          f"{len(long)} spanning 12+ months ---")
    print(f"largest cluster: {int(big['n_genomes'])} genomes, {int(big['n_states'])} states, "
          f"span {int(big['span_days'])} days")
    if len(long):
        show = long.head(8)[["n_genomes", "n_states", "n_months", "first", "last",
                             "span_days", "states"]].copy()
        show["first"] = show["first"].dt.strftime("%Y-%m")
        show["last"] = show["last"].dt.strftime("%Y-%m")
        show["states"] = show["states"].str.slice(0, 60)
        print(show.to_string())
    rows.append(g.reset_index())

pd.concat(rows).to_csv("results/persistence_clusters.csv", index=False)
info[[c for c in info.columns if c.startswith("cluster_")] + ["state", "collection_date"]].to_csv("results/persistence_membership.csv")
print("\nSaved results/persistence_clusters.csv")
