"""Snakemake workflow for the measles genomic surveillance pipeline.

Run from the repo root:   snakemake -c4
Steps that query NCBI need:   export NCBI_EMAIL="you@example.com"
"""

CDC = "data/raw/Vaccination_Coverage_and_Exemptions_among_Kindergartners_20261123.csv"
OUTGROUP = "MT789821.1,MT789830.1,MT789840.1,MT789849.1"
SEED = 26987


rule all:
    input:
        "results/tree_full.png",
        "results/coverage_vs_genomes.png",
        "results/coverage_series_comparison.png",
        "results/exemption_ranking.png",
        "results/cluster_composition_5.csv",
        "results/genome_quality.csv",


# ---- metadata and sampling -------------------------------------------------
rule fetch_metadata:  # network (NCBI)
    output: "data/raw/all_metadata.tsv"
    shell: "python workflow/scripts/fetch_all_metadata.py"

rule clean_metadata:
    input: "data/raw/all_metadata.tsv"
    output: "data/raw/all_metadata_clean.tsv"
    shell: "python workflow/scripts/clean_metadata.py"

rule make_sample:
    input: "data/raw/all_metadata_clean.tsv"
    output: "data/raw/sample_metadata.tsv"
    shell: "python workflow/scripts/make_sample.py"

rule fetch_sample:  # network (NCBI)
    input: "data/raw/sample_metadata.tsv"
    output: "data/raw/sample.fasta"
    shell: "python workflow/scripts/fetch_sample.py"

rule build_alignment_input:  # network (NCBI)
    input: "data/raw/sample.fasta"
    output:
        "data/raw/outgroups.fasta",
        "data/raw/sample_with_outgroups.fasta"
    shell: "python workflow/scripts/build_alignment_input.py"


# ---- alignment, tree, figure -----------------------------------------------
rule align:
    input: "data/raw/sample_with_outgroups.fasta"
    output: "results/aligned_full.fasta"
    threads: 4
    shell: "mafft --auto --thread {threads} {input} > {output}"

rule tree:
    input: "results/aligned_full.fasta"
    output:
        "results/measles_full.treefile",
        "results/measles_full.mldist"
    params: outgroup=OUTGROUP, seed=SEED
    threads: 4
    shell:
        "iqtree -s {input} -m K3Pu+F -B 1000 -nm 2000 -T {threads} "
        "-o {params.outgroup} --prefix results/measles_full --seed {params.seed} --redo"

rule plot_tree:
    input:
        tree="results/measles_full.treefile",
        meta="data/raw/sample_metadata.tsv"
    output: "results/tree_full.png"
    shell: "python workflow/scripts/plot_tree_full.py"


# ---- CDC coverage and exemptions -------------------------------------------
rule clean_cdc:
    input: CDC
    output:
        "data/raw/cdc_mmr_state.csv",
        "data/raw/cdc_pac_state.csv"
    shell: "python workflow/scripts/clean_cdc.py {input}"

rule join_coverage:
    input:
        genomes="data/raw/all_metadata_clean.tsv",
        mmr="data/raw/cdc_mmr_state.csv"
    output: "results/state_coverage_genomes.csv"
    shell: "python workflow/scripts/join_coverage.py"

rule plot_coverage:
    input: "results/state_coverage_genomes.csv"
    output: "results/coverage_vs_genomes.png"
    shell: "python workflow/scripts/plot_coverage.py"

rule compare_series:
    input:
        joined="results/state_coverage_genomes.csv",
        pac="data/raw/cdc_pac_state.csv"
    output:
        "results/state_coverage_genomes_pac.csv",
        "results/coverage_series_comparison.csv",
        "results/coverage_series_comparison.png"
    shell: "python workflow/scripts/compare_series.py"

rule rank_exemptions:
    input:
        cdc=CDC,
        joined="results/state_coverage_genomes.csv"
    output:
        "data/raw/cdc_exemptions_state.csv",
        "results/exemption_ranking_2025_26.csv",
        "results/exemption_ranking.png"
    shell: "python workflow/scripts/rank_exemptions.py {input.cdc}"


# ---- persistence ------------------------------------------------------------
rule persistence_clusters:
    input:
        meta="data/raw/sample_metadata.tsv",
        dist="results/measles_full.mldist"
    output:
        "results/persistence_clusters.csv",
        "results/persistence_membership.csv"
    shell: "python workflow/scripts/persistence_clusters.py"

rule cluster_composition:
    input:
        membership="results/persistence_membership.csv",
        exemptions="results/exemption_ranking_2025_26.csv"
    output: "results/cluster_composition_5.csv"
    shell: "python workflow/scripts/cluster_composition.py 5"


rule quality_check:
    input:
        fasta="data/raw/sample_with_outgroups.fasta",
        membership="results/persistence_membership.csv"
    output: "results/genome_quality.csv"
    shell: "python workflow/scripts/quality_check.py"
