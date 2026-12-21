# Measles in the US: Genomic Surveillance and the Immunity Gap

![tests](https://github.com/rushikadev/measles-genomic-surveillance/actions/workflows/ci.yml/badge.svg)

In November 2026 the US lost its measles elimination status, which PAHO
determines by whether the same genotype and lineage circulated for 12 months
or more. This project builds a reproducible pipeline that pulls public US
measles genomes from NCBI, cleans their metadata, draws a balanced sample,
and infers a rooted maximum-likelihood phylogeny. The longer-term goal is to
ask whether lineages persist where vaccine coverage is lowest.

**Status: work in progress.** The genomic pipeline, coverage and exemption
comparisons, and a first persistence analysis are complete. A time-scaled tree
and transmission modeling are not started (see Roadmap).

## Key findings
- **The sampled genomes are very similar.** Across the 251-sequence alignment
  (246 US genomes plus outgroups), about 93% of positions are identical in every
  sequence, consistent with a single D8 lineage family spreading across the US.
- **No clear state-level link between vaccine coverage and genome availability.**
  Eight correlations (two coverage measures, two outcomes, two school years)
  gave |rho| between 0.15 and 0.26, none distinguishable from chance (p 0.13-0.39,
  36-37 states). Idaho, with the lowest coverage (75.2%), has no usable genome.
- **Exemption rates are highest in Idaho (17.5%), Utah (12.7%), Oregon (11.0%),
  and Arizona (10.6%)**, almost entirely non-medical; 24 states exceed 5%.
- **Whether a lineage "persisted 12+ months" depends on how relatedness is
  defined.** At 2 and 5 substitutions no cluster spans a year; at 10 and 20, one
  cluster holds 82-93% of the genomes and spans 18-21 months. Some smaller
  clusters (Utah, Arizona, Oregon) sit in high-exemption states, while the
  largest tight cluster is led by Texas, New Mexico, and Kansas. These are
  descriptions of 12 clusters, not tests.
- **Missing data does not appear to drive the clustering** (11 of 246 genomes
  have more than 5% ambiguous bases, and they are not disproportionately isolated).
- **Main caveat:** public genome counts reflect who sequenced and uploaded, not
  how many people were sick, and this work makes no causal claims about
  vaccination and outbreaks.

![Tree of 251 US measles D8 genomes](results/tree_full.png)

*Maximum-likelihood phylogeny of 246 US measles D8 genomes (2025-2026) rooted on
four 2019 California genomes; the 2024 Thailand genome is shown as an ordinary
tip. Tips are colored by state for the seven best-sampled states. Sampling was
capped at five genomes per state per quarter, so counts reflect sampling effort,
not case counts. Branch order does not indicate direction of transmission.*

## Methods
1. **Retrieve metadata** for 1,247 full-length US measles records from NCBI
   (Entrez API): state, collection date, genotype.
2. **Clean** state names (abbreviations, country-only labels), genotype, and
   Distinct Sequence ID, with unit tests for each rule.
3. **Sample**: 970 records were eligible (genotype D8, known state, collected
   2025 or later). At most 5 per state per quarter were drawn with a fixed
   seed, giving 246 genomes from 38 states.
4. **Align** with MAFFT, adding four 2019 California D8 genomes as the outgroup
   and one 2024 Thailand D8 genome.
5. **Infer the tree** with IQ-TREE (K3Pu+F, 1,000 ultrafast bootstraps),
   rooted on the California genomes.

## Limitations
- **Sampling is not random.** Public genomes reflect who sequenced and
  uploaded, not how many people were sick. The per-state cap reduces, but does
  not remove, this bias. Do not read sample counts as outbreak size.
- **The tree shows genetic similarity, not transmission.** It cannot show who
  infected whom, and PAHO's decision also rests on epidemiological data.
- **Rooting is an assumption.** The 2019 California genomes form their own
  clade (about 0.006 substitutions/site from the nearest 2025-2026 sample),
  which fits their dates but is not proven by the tree. The Thailand genome
  nests inside the US sequences, so it is not used as an outgroup.
- **D8 only.** About 155 records with a blank genotype field were excluded
  rather than guessed.
- **Full-length means at least 15,700 bp.** GenBank labels many slightly short
  genomes "partial," so the filter uses length, not the label. The cutoff is a
  judgment call.
- **No sequence-quality filter.** Of the 246 sampled genomes, 41 have more than 1%
  ambiguous bases and 11 have more than 5% (maximum 12.9%); the median is 0%. The
  11 high-missing genomes are not disproportionately isolated (1 of 11 is a
  singleton at the 5-substitution threshold, versus 19 of the other 235), so
  missing data does not appear to drive the clustering, but no genomes were
  removed. One of them (PZ830745.1, Virginia, 7.7% ambiguous) is the US genome
  closest to the 2019 California outgroup, and a divergent lineage cannot be told
  apart from a missing-data artifact here. See `results/genome_quality.csv`.
- **Substitution model** was chosen by ModelFinder on an earlier 36-genome
  prototype and reused here without re-selection.
- 2026 Q4 is a partial quarter.

## Coverage comparison (exploratory)
State kindergarten MMR coverage (CDC SchoolVaxView) was compared with how many
eligible D8 genomes each state has, using all 970 eligible records rather than
the capped 246-genome tree sample. Two series from the CDC file were used:

- **MMR**: share of kindergartners up to date on MMR.
- **MMR (PAC)**: potentially achievable MMR coverage, as defined by CDC: students
  up to date on all MMR doses required for school entry, plus students not up to
  date who have no documented vaccine exemption (CDC SchoolVaxView data notes;
  definition confirmed by CDC staff). In 2025-26, PAC plus each state's
  any-exemption rate summed to 100.0-101.6, so PAC is in effect 100 minus the
  exemption rate.

![MMR vs. MMR (PAC) coverage and eligible genomes by state, 2025-26](results/coverage_series_comparison.png)

Spearman correlations across states with at least one eligible genome
("quarters" = number of calendar quarters with at least one eligible genome):

| School year | Series | Genomes: rho (p) | Quarters: rho (p) | States |
|---|---|---|---|---|
| 2024-25 | MMR | -0.15 (0.39) | -0.24 (0.16) | 37 |
| 2024-25 | MMR (PAC) | -0.17 (0.30) | -0.19 (0.26) | 37 |
| 2025-26 | MMR | -0.23 (0.18) | -0.26 (0.13) | 36 |
| 2025-26 | MMR (PAC) | -0.21 (0.22) | -0.19 (0.27) | 36 |

- **No clear relationship with either definition.** All eight correlations are
  weakly negative (rho -0.15 to -0.26) and none is distinguishable from chance
  (p 0.13 to 0.39). Using PAC, which tracks exemption rates, does not change the
  picture. All eight are reported, and the two series are strongly related, so
  they are not independent tests.
- **Genome counts mostly reflect sequencing effort.** A state with a large
  outbreak and an active sequencing lab produces many genomes, so this cannot
  separate more transmission from more sequencing.
- **Montana is excluded from the coverage and exemption comparisons.** The CDC
  file has no Montana kindergarten data after 2021-22 (13 eligible Montana
  genomes are left out). Reporting indicates Montana stopped providing
  aggregated school vaccination data to the CDC in 2021 after a change in state
  law [ADD LINK TO THE ARTICLE]. Its coverage is unknown, so the absence may
  not be random.
- **State averages hide local clusters.** Texas had a major 2025 outbreak without
  being among the lowest-coverage states.
- **Idaho, the lowest-coverage state (75.2% MMR), has no usable genome.** It has
  one record in the NCBI pull, with a blank genotype, so it was excluded. 13
  states in total have no eligible D8 genomes.
- **Kansas is missing** from the 2025-26 comparison because its value is blank in
  the CDC file for both series.
- **The CDC data mixes full censuses with samples**, and states differ in which
  doses they require for school entry, so state estimates are not all equally
  comparable.
- This compares genome availability, not lineage persistence. Testing
  persistence needs the tree and a time-scaled analysis.

## Exemption ranking (2025-26)
States ranked by the share of kindergartners exempt from at least one required
vaccine (CDC SchoolVaxView). These rates are for exemption from at least one
vaccine, not MMR specifically. 49 states and D.C. are included.

![Kindergarten vaccine-exemption rate by state, 2025-26](results/exemption_ranking.png)

- **Highest:** Idaho 17.5%, Utah 12.7%, Oregon 11.0%, Arizona 10.6%. Non-medical
  exemptions account for nearly all of it (medical exemptions are 0.1-0.4% in
  these states).
- **24 states exceed 5%**, and the rate rose in 42 jurisdictions, 4 were
  unchanged, and 3 fell (West Virginia has no prior-year value). These counts
  agree with figures reported in news coverage of the CDC release.
- **Maine, New York, California, and West Virginia** have no reported non-medical
  rate; their any-exemption rate equals the medical rate.
- Because PAC works out to about 100 minus the exemption rate, this ranking
  carries the same information as the MMR (PAC) comparison above, so no
  separate correlation test was run.
- Idaho (rank 1) and Wyoming (rank 11) have no eligible D8 genomes, so the
  highest-exemption states are not all represented in the sequence data.
- Full ranking: `results/exemption_ranking_2025_26.csv`.

## Persistence of genetic clusters (exploratory)
PAHO's elimination criterion asks whether the same lineage circulated for 12
months or more. The closest public-data analogue here: do closely related
genomes appear 12+ months apart? The 246 sampled US genomes were grouped by
single-linkage clustering on IQ-TREE maximum-likelihood distances (scaled to
substitutions across the 15,906-column alignment), at four thresholds. A
cluster's span is its first to last collection date.

| Threshold (substitutions) | Clusters (2+ genomes) | Largest cluster | Clusters spanning 12+ months |
|---|---|---|---|
| 2 | 30 | 31 genomes, 10 states, 242 days | 0 |
| 5 | 13 | 111 genomes, 25 states, 339 days | 0 |
| 10 | 4 | 201 genomes, 34 states, 551 days | 1 |
| 20 | 3 | 228 genomes, 35 states, 627 days | 1 |

- **The answer depends on the threshold.** Tight definitions show no 12-month
  chain; looser ones show one dominant lineage covering 82-93% of the sample
  and lasting about 18-21 months, with genomes in 19-21 distinct months.
- **Single linkage chains**: a genome joins a cluster if it is close to any one
  member, so the large clusters are connected, not tight.
- **At 5 substitutions the clusters differ in composition.** The largest
  (111 genomes, Feb 2025 - Jan 2026) is led by Texas, New Mexico, and Kansas
  (any-exemption rates 2.2-5.2%). Clusters 7 (Utah, Oregon, Arizona) and 6
  (Arizona, Utah) consist of states in the top four for exemption rate, and
  cluster 16 is mostly Arizona and Utah. Table:
  `results/cluster_composition_5.csv`.
- **No test was run.** With 12 clusters, any comparison with exemption rates
  would be descriptive only.
- The clusters appear one after another in time (Texas-era, then Arizona/Utah,
  then Virginia/Maryland/Iowa), but sampling was balanced by quarter, which
  shapes that pattern.

Limits: the sample starts in January 2025, so older lineages look younger than
they are; cluster sizes reflect the sampling caps, not outbreak size; and
closely related genomes a year apart fit either continuous spread or separate
importations of a related virus. PAHO's determination also used case
investigations. A time-scaled tree is the better test and is on the roadmap.

## Reproduce
```bash
conda env create -f environment.yml
conda activate measles-genomics
export NCBI_EMAIL="you@example.com"   # needed by the NCBI download steps
snakemake -c4                          # runs the whole workflow (see Snakefile)
pytest                                 # unit tests
```
- `snakemake -n -c4` previews what would run without running anything.
- The committed outputs came from earlier step-by-step runs, so Snakemake was
  told they are current (`snakemake --touch`). Re-running the CDC, clustering,
  and plotting steps reproduced the committed results exactly. A clean rebuild
  also re-downloads from NCBI, whose contents grow over time, and IQ-TREE's tree
  search is stochastic, so a fresh run can differ slightly from the committed
  tree (the workflow fixes the seed to reduce this), and the persistence
  results could shift with it.
- The CDC SchoolVaxView export is committed in `data/raw/`.

## Repository layout
- `Snakefile` workflow definition (`snakemake -c4`)
- `workflow/scripts/` pipeline scripts; `measles_utils.py` holds the tested logic
- `tests/` pytest suite (run automatically by GitHub Actions)
- `data/raw/` metadata snapshot and sample table
- `results/` alignment-derived tree files and figure
- `fetch_sequences.py`, `build_metadata.py`, `plot_tree.py` are the original
  36-genome prototype scripts

## Roadmap
- [x] CDC kindergarten MMR coverage joined by state (exploratory: genome availability, not lineage persistence)
- [x] Exemption ranking by state (2025-26)
- [x] Genetic-cluster persistence, stage 1 (single linkage; exploratory)
- [ ] Lineage persistence by state from a time-scaled tree, compared with coverage
- [ ] SEIR scenario modeling of outbreak size under different coverage levels
- [ ] Sequence-quality filter and time-scaled tree
- [x] Snakemake workflow

## Coverage comparison (exploratory)
State kindergarten MMR coverage for 2025-26 (CDC SchoolVaxView, plain "MMR"
series) was compared with how many eligible D8 genomes each state has, using
all 970 eligible records rather than the capped 246-genome tree sample.

![MMR coverage vs. eligible genomes by state](results/coverage_vs_genomes.png)

- **No clear relationship:** Spearman rho = -0.23, p = 0.18 across 36 states
  with eligible genomes. The direction (lower coverage, more genomes) is
  weak and not distinguishable from chance with this sample.
- **Genome counts mostly reflect sequencing effort.** A state with a large
  outbreak and an active sequencing lab produces many genomes, so this cannot
  separate more transmission from more sequencing.
- **State averages hide local clusters.** Texas had a major 2025 outbreak
  without being among the lowest-coverage states.
- **Idaho, the lowest-coverage state (75.2%), has no usable genome.** It has one
  record in the NCBI pull, with a blank genotype, so it was excluded. 13 states
  in total have no eligible D8 genomes.
- **Kansas is missing** from the 2025-26 comparison because its coverage
  value is blank in the CDC file.
- **The "MMR (PAC)" series in the CDC file is not used** until its definition
  is confirmed with the CDC. The CDC data also mixes full censuses with
  samples, so some state estimates are less certain than others.
- This compares genome availability, not lineage persistence. Testing
  persistence needs the tree and a time-scaled analysis.
