"""Missing data per sampled genome, and where high-missing genomes fall in the clusters."""
import pandas as pd
from Bio import SeqIO

mem = pd.read_csv("results/persistence_membership.csv", index_col=0)
rows = []
for r in SeqIO.parse("data/raw/sample_with_outgroups.fasta", "fasta"):
    if r.id in mem.index:
        s = str(r.seq).upper()
        bad = sum(1 for c in s if c not in "ACGT")
        rows.append({"accession": r.id, "length": len(s),
                     "pct_ambiguous": round(100 * bad / len(s), 2)})
q = pd.DataFrame(rows).set_index("accession").join(mem[["state", "cluster_5", "cluster_10"]])

size5 = q["cluster_5"].map(q["cluster_5"].value_counts())
q["singleton_5"] = size5 == 1
q["high_missing"] = q["pct_ambiguous"] > 5
q.to_csv("results/genome_quality.csv")

print(f"{len(q)} genomes")
print(q["pct_ambiguous"].describe().round(2).to_string())
print("\nAmbiguous bases >1%:", int((q["pct_ambiguous"] > 1).sum()),
      "| >5%:", int(q["high_missing"].sum()),
      "| >10%:", int((q["pct_ambiguous"] > 10).sum()))
print("\nSingleton at 5 substitutions, by high-missing status:")
print(pd.crosstab(q["high_missing"], q["singleton_5"]).to_string())
print("\nHigh-missing genomes:")
print(q[q["high_missing"]].sort_values("pct_ambiguous", ascending=False)
      [["length", "pct_ambiguous", "state", "cluster_5", "singleton_5"]].to_string())
