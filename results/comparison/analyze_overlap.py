from pathlib import Path
import pandas as pd

OUT = Path("results/comparison")

df = pd.read_csv(
    OUT / "comparison_species_long.tsv",
    sep="\t"
)

methods = ["Kraken2", "Custom_Metax", "VMGC_Metax"]
samples = sorted(df["sample_id"].unique())

# Set of detected TaxIDs for each sample and method
sets = {}

for sample in samples:
    for method in methods:
        subset = df[
            (df["sample_id"] == sample) &
            (df["method"] == method)
        ]

        sets[(sample, method)] = set(subset["taxid"])


# ---------- PER SAMPLE OVERLAP ----------
overlap_records = []

for sample in samples:
    k = sets[(sample, "Kraken2")]
    c = sets[(sample, "Custom_Metax")]
    v = sets[(sample, "VMGC_Metax")]

    overlap_records.append({
        "sample_id": sample,
        "Kraken2": len(k),
        "Custom_Metax": len(c),
        "VMGC_Metax": len(v),
        "Kraken2_Custom": len(k & c),
        "Kraken2_VMGC": len(k & v),
        "Custom_VMGC": len(c & v),
        "all_three": len(k & c & v),
        "Kraken2_only": len(k - c - v),
        "Custom_only": len(c - k - v),
        "VMGC_only": len(v - k - c),
    })

overlap = pd.DataFrame(overlap_records)

overlap.to_csv(
    OUT / "species_overlap_per_sample.tsv",
    sep="\t",
    index=False
)


# ---------- AGGREGATED OVERLAP ----------
# Union of TaxIDs across all six samples for each method

method_union = {}

for method in methods:
    method_union[method] = set(
        df.loc[df["method"] == method, "taxid"]
    )

k = method_union["Kraken2"]
c = method_union["Custom_Metax"]
v = method_union["VMGC_Metax"]

summary = pd.DataFrame([{
    "Kraken2_union": len(k),
    "Custom_Metax_union": len(c),
    "VMGC_Metax_union": len(v),
    "Kraken2_Custom": len(k & c),
    "Kraken2_VMGC": len(k & v),
    "Custom_VMGC": len(c & v),
    "all_three": len(k & c & v),
    "Kraken2_only": len(k - c - v),
    "Custom_only": len(c - k - v),
    "VMGC_only": len(v - k - c),
}])

summary.to_csv(
    OUT / "species_overlap_union.tsv",
    sep="\t",
    index=False
)


# ---------- TAXON LISTS ----------
categories = {
    "all_three": k & c & v,
    "Kraken2_Custom": (k & c) - v,
    "Kraken2_VMGC": (k & v) - c,
    "Custom_VMGC": (c & v) - k,
    "Kraken2_only": k - c - v,
    "Custom_only": c - k - v,
    "VMGC_only": v - k - c,
}

# TaxID -> taxon name lookup
name_lookup = (
    df[["taxid", "taxon_name"]]
    .drop_duplicates("taxid")
    .set_index("taxid")["taxon_name"]
    .to_dict()
)

for category, taxids in categories.items():
    records = [
        {"taxid": taxid, "taxon_name": name_lookup.get(taxid, "")}
        for taxid in sorted(taxids)
    ]

    pd.DataFrame(records).to_csv(
        OUT / f"{category}_taxa.tsv",
        sep="\t",
        index=False
    )


print("Per-sample overlap:")
print(overlap.to_string(index=False))

print("\nUnion overlap:")
print(summary.to_string(index=False))

print("\nFiles saved in:", OUT)
