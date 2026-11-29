"""Join per-state genome availability with CDC kindergarten MMR coverage."""
import pandas as pd
from measles_utils import ABBR, select_pool

df = pd.read_csv("data/raw/all_metadata_clean.tsv", sep="\t", parse_dates=["collection_date"])
pool = select_pool(df)
pool["quarter"] = pool["collection_date"].dt.to_period("Q").astype(str)
genomes = (pool.groupby("state")
           .agg(n_genomes=("accession", "size"), n_quarters=("quarter", "nunique"))
           .reset_index())

cdc = pd.read_csv("data/raw/cdc_mmr_state.csv")
cdc = cdc[cdc["state"].isin(ABBR.values())]
wide = (cdc[cdc["school_year"].isin(["2024-25", "2025-26"])]
        .pivot_table(index="state", columns="school_year", values="mmr_coverage", aggfunc="first")
        .rename(columns={"2024-25": "mmr_2024_25", "2025-26": "mmr_2025_26"})
        .reset_index())

m = wide.merge(genomes, on="state", how="left")
m[["n_genomes", "n_quarters"]] = m[["n_genomes", "n_quarters"]].fillna(0).astype(int)
m.to_csv("results/state_coverage_genomes.csv", index=False)

have = m[m["n_genomes"] > 0]
none = m[m["n_genomes"] == 0].sort_values("mmr_2025_26")
print(f"{len(have)} states with eligible D8 genomes; {len(none)} without")
print("Missing 2025-26 coverage:", m[m["mmr_2025_26"].isna()]["state"].tolist())

print("\nLowest-coverage states with NO eligible genomes:")
print(none.head(8)[["state", "mmr_2024_25", "mmr_2025_26"]].to_string(index=False))

print("\nStates with genomes, lowest 2025-26 coverage first:")
print(have.sort_values("mmr_2025_26").head(12).to_string(index=False))

for col in ["mmr_2024_25", "mmr_2025_26"]:
    ok = have.dropna(subset=[col])
    print(f"\n{col} (n={len(ok)} states)")
    print("  Spearman vs quarters with a genome:", round(ok[col].corr(ok["n_quarters"], method="spearman"), 2))
    print("  Spearman vs number of genomes:     ", round(ok[col].corr(ok["n_genomes"], method="spearman"), 2))
