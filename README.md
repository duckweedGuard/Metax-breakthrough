# Metax-breakthrough
# Metagenomic Profiling Kraken2, Custom MetaX and VMGC MetaX

## Project overview

This project compares species-level metagenomic profiling across six paired whole-genome sequencing (WGS) samples from the ISALA dataset using three approaches:

- **Kraken2** — taxonomic classification using a standard Kraken2 workflow.
- **Custom MetaX** — MetaX profiling using a custom genome collection.
- **VMGC MetaX** — MetaX profiling using the VMGC genome collection.

The analysis focuses on the overlap between profiling methods, differences in reported species abundances, and the behavior of the methods for *Lactobacillus crispatus* and non-dominant taxa. Scripts and selected result tables/figures are included to document the analysis. Raw sequencing data, genome collections, databases, logs and large intermediate files are intentionally excluded.

## Work performed

1. Prepared and organized the analysis inputs and genome-related files for the profiling workflows.
2. Ran species-level profiling using Kraken2 and MetaX-based approaches, including a custom genome collection and VMGC-based collection.
3. Consolidated profiling outputs into comparable sample–taxon tables and checked their structure and consistency.
4. Compared taxonomic overlap among methods and summarized taxa detected exclusively by or shared between methods.
5. Compared species abundance estimates using raw and normalized tables and agreement metrics.
6. Examined *L. crispatus* separately and generated pairwise comparison figures and summary statistics.
7. Produced scripts, selected result tables and visualizations for reproducibility and interpretation.

## Dataset and analysis scope

- **Samples:** six paired-WGS samples.
- **Comparison methods:** Kraken2, Custom MetaX, VMGC MetaX.
- **Taxonomic resolution:** species-level output for the comparison tables.
- **Main comparisons:** taxonomic overlap, abundance agreement, non-dominant species, and *L. crispatus*.

The comparison dataset passed table-level QC: the consolidated dataset contained 4,605 sample–method–taxon records, three profiling methods, six samples and 2,491 TaxIDs; duplicate sample–method–TaxID records and missing TaxIDs were not detected. A separate normalized comparison matrix contains 4,523 rows.

## Summary of results

### Species overlap

The union of detected species across samples/methods included 2,488 Kraken2-associated taxa, 27 Custom MetaX-associated taxa and 16 VMGC MetaX-associated taxa in the overlap summary. Thirteen taxa were represented across all three methods in that summary. The overlap tables are provided in `results/comparison/`.

> Overlap summaries should be interpreted in the context of each method's database and reporting behavior. The comparison includes rows with abundance values rounded to zero, where applicable.

### *Lactobacillus crispatus*

*L. crispatus* was the dominant species in all six samples. Mean reported abundance across samples was:

| Method | Mean abundance |
|---|---:|
| Kraken2 | 82.91% |
| Custom MetaX | 93.41% |
| VMGC MetaX | 91.35% |

The dedicated *L. crispatus* tables and figures are included in the repository. VMGC best-fit genome assignments were SGB036 in five samples and SGB006 in one sample; this pattern alone should not be interpreted as evidence of biological strain differences.

### Non-dominant species abundance agreement

Pooled mean absolute error (MAE) between methods for non-dominant taxa:

| Comparison | MAE | log10 MAE |
|---|---:|---:|
| Kraken2 vs Custom MetaX | 0.921 | 0.381 |
| Kraken2 vs VMGC MetaX | 0.236 | 0.180 |
| Custom MetaX vs VMGC MetaX | 0.702 | 0.306 |

These metrics describe agreement between profiling outputs, not the accuracy of either method against a ground-truth abundance measurement.

### CST analysis

CST-related prediction/comparison outputs are included in `results/cst_comparison.csv`, `results/cst_predictions.csv`, and the VMGC-related CST table. The initial comparison of Custom MetaX and Kraken2 CST I assignments showed 100% concordance. Detailed interpretation should be based on the corresponding tables and the full analysis report.

## Figures

### *L. crispatus* comparison

![L. crispatus comparison](results/comparison_crispatus.png)

### Pairwise abundance comparisons

The `results/comparison/final_analysis/` directory contains pairwise scatter plots and log-difference histograms for the three method pairs.

#### Scatter plots

**Kraken2 vs Custom MetaX**

![Kraken2 vs Custom MetaX scatter](results/comparison/final_analysis/log_scatter_Kraken2_vs_Custom_Metax.png)

**Kraken2 vs VMGC MetaX**

![Kraken2 vs VMGC MetaX scatter](results/comparison/final_analysis/log_scatter_Kraken2_vs_VMGC_Metax.png)

**Custom MetaX vs VMGC MetaX**

![Custom MetaX vs VMGC MetaX scatter](results/comparison/final_analysis/log_scatter_Custom_Metax_vs_VMGC_Metax.png)

#### Log-difference histograms

**Kraken2 vs Custom MetaX**

![Kraken2 vs Custom MetaX histogram](results/comparison/final_analysis/log_difference_hist_Kraken2_vs_Custom_Metax.png)

**Kraken2 vs VMGC MetaX**

![Kraken2 vs VMGC MetaX histogram](results/comparison/final_analysis/log_difference_hist_Kraken2_vs_VMGC_Metax.png)

**Custom MetaX vs VMGC MetaX**

![Custom MetaX vs VMGC MetaX histogram](results/comparison/final_analysis/log_difference_hist_Custom_Metax_vs_VMGC_Metax.png)

The same directory also contains a dedicated *L. crispatus* comparison figure and supporting metric tables.

## Repository structure

```text
.
├── scripts/                       # Workflow and utility scripts
├── results/
│   ├── VMGC/                      # Selected VMGC tables and analysis script
│   ├── comparison/                 # Method-comparison tables and scripts
│   │   └── final_analysis/          # Figures and detailed summary tables
│   ├── comparison_crispatus.png     # Additional comparison figure
│   ├── cst_comparison.csv          # CST comparison output
│   ├── cst_predictions.csv         # CST prediction output
│   └── kraken_species_matrix.csv   # Kraken2 species matrix
└── .gitignore
```

## Scripts

The `scripts/` directory contains utilities for sample/pair handling, download and preparation steps, FASTA formatting, Kraken2 and MetaX execution, species-table cleaning, parsing, and CST analysis. The `results/comparison/` directory also contains scripts used to consolidate and compare profiling outputs.

## Reproducibility and limitations

- The repository contains scripts and selected results, but **does not contain raw reads, genome databases or complete intermediate profiling files**.
- Re-running the workflows requires access to the relevant input data, reference collections, software and configuration details.
- Differences in database composition, taxonomic representation and method-specific reporting can influence observed overlap and abundance estimates.
- Agreement metrics quantify similarity between methods and should not be treated as validation against ground truth.

## Outputs

Selected output tables, comparison metrics, QC tables and figures are organized under `results/`. Workflow scripts are organized under `scripts/`.
