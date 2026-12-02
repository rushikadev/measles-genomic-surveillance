"""Clean the CDC SchoolVaxView kindergarten export to a state-level MMR table."""
import sys
import pandas as pd
from measles_utils import ABBR, clean_cdc_mmr

SRC = (sys.argv[1] if len(sys.argv) > 1 else
       "data/raw/Vaccination_Coverage_and_Exemptions_among_Kindergartners_20261123.csv")
out = clean_cdc_mmr(pd.read_csv(SRC))
out.to_csv("data/raw/cdc_mmr_state.csv", index=False)

cur = out[out["school_year"] == "2025-26"]
print(len(out), "rows,", out["school_year"].nunique(), "school years")
print("2025-26 geographies not in the 50 states + DC:",
      sorted(set(cur["state"]) - set(ABBR.values())))
print("2025-26 missing coverage:", int(cur["mmr_coverage"].isna().sum()))
print("2025-26 not a full census:", int((~cur["full_census"]).sum()))
print("\nLowest 5 states, 2025-26:")
print(cur.nsmallest(5, "mmr_coverage")[["state", "mmr_coverage", "percent_surveyed"]].to_string(index=False))

# Second series: "MMR (PAC)" = potentially achievable MMR coverage (confirmed by
# CDC SchoolVaxView staff). The column is still named mmr_coverage.
pac = clean_cdc_mmr(pd.read_csv(SRC), series="MMR (PAC)")
pac.to_csv("data/raw/cdc_pac_state.csv", index=False)
print("\nPAC rows:", len(pac), "| 2025-26 missing:",
      int(pac[pac["school_year"] == "2025-26"]["mmr_coverage"].isna().sum()))
