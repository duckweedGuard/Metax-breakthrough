from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE = Path("results/comparison")
INPUT = BASE / "common_species_by_sample.tsv"
OUT = BASE / "final_analysis"
OUT.mkdir(parents=True, exist_ok=True)

EPSILON = 0.01

df = pd.read_csv(INPUT, sep="\t")

method_cols = {
    "Kraken2": "Kraken2_raw",
    "Custom_Metax": "Custom_raw",
    "VMGC_Metax": "VMGC_raw",
}

pairs = [
    ("Kraken2", "Custom_Metax"),
    ("Kraken2", "VMGC_Metax"),
    ("Custom_Metax", "VMGC_Metax"),
]

# -------------------------
# 1. Separate L. crispatus
# -------------------------

lcr = df[df["taxid"].astype(str) == "47770"].copy()
non = df[df["taxid"].astype(str) != "47770"].copy()

lcr.to_csv(OUT / "Lcrispatus_raw.tsv", sep="\t", index=False)
non.to_csv(OUT / "common_non_dominant_species.tsv", sep="\t", index=False)

# -------------------------
# 2. Metrics helper
# -------------------------

def calculate_metrics(x, y, epsilon=EPSILON):
    x = pd.Series(x, dtype=float)
    y = pd.Series(y, dtype=float)

    diff = x - y

    log_x = np.log10(x + epsilon)
    log_y = np.log10(y + epsilon)

    spearman = (
        x.rank().corr(y.rank())
        if len(x) >= 3 and x.nunique() > 1 and y.nunique() > 1
        else np.nan
    )

    return {
        "n": len(x),
        "MAE": diff.abs().mean(),
        "median_absolute_difference": diff.abs().median(),
        "mean_signed_difference": diff.mean(),
        "max_absolute_difference": diff.abs().max(),
        "Spearman": spearman,
        "log10_MAE": (log_x - log_y).abs().mean(),
        "log10_median_absolute_difference": (
            (log_x - log_y).abs().median()
        ),
    }

# -------------------------
# 3. L. crispatus metrics
# -------------------------

lcr_results = []

for a, b in pairs:
    result = calculate_metrics(
        lcr[method_cols[a]],
        lcr[method_cols[b]]
    )

    result["method_pair"] = f"{a} vs {b}"
    result["analysis"] = "L_crispatus"

    lcr_results.append(result)

lcr_metrics = pd.DataFrame(lcr_results)

lcr_metrics.to_csv(
    OUT / "Lcrispatus_pairwise_metrics.tsv",
    sep="\t",
    index=False
)

# -------------------------
# 4. Plot L. crispatus
# -------------------------

plot_lcr = lcr.set_index("sample_id")[
    list(method_cols.values())
].copy()

plot_lcr.columns = list(method_cols.keys())

ax = plot_lcr.plot(
    kind="bar",
    figsize=(10, 5)
)

ax.set_ylabel("Relative abundance (%)")
ax.set_xlabel("Sample")
ax.set_title("Lactobacillus crispatus: method comparison")
ax.legend(title="Method")

plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    OUT / "Lcrispatus_comparison.png",
    dpi=300
)
plt.close()

# -------------------------
# 5. Pooled non-dominant metrics
# -------------------------

pooled_results = []

for a, b in pairs:
    result = calculate_metrics(
        non[method_cols[a]],
        non[method_cols[b]]
    )

    result["method_pair"] = f"{a} vs {b}"
    result["analysis"] = "Non_dominant_pooled"

    pooled_results.append(result)

pooled_metrics = pd.DataFrame(pooled_results)

pooled_metrics.to_csv(
    OUT / "non_dominant_agreement_metrics.tsv",
    sep="\t",
    index=False
)

# -------------------------
# 6. Per-sample metrics
# -------------------------

sample_results = []

for sample, sub in non.groupby("sample_id"):

    for a, b in pairs:

        result = calculate_metrics(
            sub[method_cols[a]],
            sub[method_cols[b]]
        )

        result["sample_id"] = sample
        result["method_pair"] = f"{a} vs {b}"

        sample_results.append(result)

sample_metrics = pd.DataFrame(sample_results)

sample_metrics.to_csv(
    OUT / "non_dominant_agreement_per_sample.tsv",
    sep="\t",
    index=False
)

# -------------------------
# 7. Log-scale table
# -------------------------

log_table = non[
    ["sample_id", "taxid", "taxon_name"]
].copy()

for method, col in method_cols.items():
    log_table[method + "_raw"] = non[col].values
    log_table[method + "_log10"] = np.log10(
        non[col].values + EPSILON
    )

log_table.to_csv(
    OUT / "non_dominant_log_table.tsv",
    sep="\t",
    index=False
)

# -------------------------
# 8. Pairwise species comparison table
# -------------------------

pairwise_records = []

for _, row in non.iterrows():

    for a, b in pairs:

        x = row[method_cols[a]]
        y = row[method_cols[b]]

        pairwise_records.append({
            "sample_id": row["sample_id"],
            "taxid": row["taxid"],
            "taxon_name": row["taxon_name"],
            "method_pair": f"{a} vs {b}",
            "abundance_a": x,
            "abundance_b": y,
            "difference_a_minus_b": x - y,
            "absolute_difference": abs(x - y),
            "log10_a": np.log10(x + EPSILON),
            "log10_b": np.log10(y + EPSILON),
            "absolute_log_difference": abs(
                np.log10(x + EPSILON)
                - np.log10(y + EPSILON)
            ),
        })

pairwise_df = pd.DataFrame(pairwise_records)

pairwise_df.to_csv(
    OUT / "non_dominant_pairwise_records.tsv",
    sep="\t",
    index=False
)

# -------------------------
# 9. Log abundance scatterplots
# -------------------------

for a, b in pairs:

    x = non[method_cols[a]]
    y = non[method_cols[b]]

    x_log = np.log10(x + EPSILON)
    y_log = np.log10(y + EPSILON)

    fig, ax = plt.subplots(figsize=(6, 6))

    ax.scatter(x_log, y_log)

    low = min(x_log.min(), y_log.min())
    high = max(x_log.max(), y_log.max())

    ax.plot([low, high], [low, high])

    ax.set_xlabel(f"{a}: log10(abundance + {EPSILON})")
    ax.set_ylabel(f"{b}: log10(abundance + {EPSILON})")

    ax.set_title(f"Non-dominant species: {a} vs {b}")

    plt.tight_layout()

    filename = f"log_scatter_{a}_vs_{b}.png"

    plt.savefig(OUT / filename, dpi=300)
    plt.close()

# -------------------------
# 10. Absolute difference plots
# -------------------------

for a, b in pairs:

    sub = pairwise_df[
        pairwise_df["method_pair"] == f"{a} vs {b}"
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.hist(sub["absolute_log_difference"])

    ax.set_xlabel("Absolute log10 abundance difference")
    ax.set_ylabel("Number of species-sample records")

    ax.set_title(f"Log-scale discrepancy: {a} vs {b}")

    plt.tight_layout()

    plt.savefig(
        OUT / f"log_difference_hist_{a}_vs_{b}.png",
        dpi=300
    )

    plt.close()

# -------------------------
# 11. Summary
# -------------------------

summary = pd.DataFrame([{
    "n_samples": df["sample_id"].nunique(),
    "n_common_species_sample_records_total": len(df),
    "n_Lcrispatus_records": len(lcr),
    "n_non_dominant_records": len(non),
    "n_unique_non_dominant_taxa": non["taxid"].nunique(),
    "epsilon_log_transform": EPSILON,
}])

summary.to_csv(
    OUT / "analysis_summary.tsv",
    sep="\t",
    index=False
)

print("\n=== SUMMARY ===")
print(summary.to_string(index=False))

print("\n=== L. CRISPATUS ===")
print(lcr_metrics.to_string(index=False))

print("\n=== POOLED NON-DOMINANT ===")
print(pooled_metrics.to_string(index=False))

print("\n=== PER SAMPLE NON-DOMINANT ===")
print(sample_metrics.to_string(index=False))

print("\nResults saved to:", OUT)
