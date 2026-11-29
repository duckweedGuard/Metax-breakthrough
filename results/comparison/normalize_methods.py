#!/usr/bin/env python3

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(".")
OUT = ROOT / "results" / "comparison"
OUT.mkdir(parents=True, exist_ok=True)

SAMPLES = [
    "ERR14871600",
    "ERR14871601",
    "ERR14871614",
    "ERR14871615",
    "ERR14871625",
    "ERR14871626",
]

METHODS = ["Kraken2", "Custom_Metax", "VMGC_Metax"]

records = []

# ---------- KRAKEN2 ----------
for sample in SAMPLES:
    path = ROOT / "results" / "kraken" / f"{sample}.kreport"

    if not path.exists():
        print(f"MISSING: {path}")
        continue

    with path.open() as fh:
        for line in fh:
            fields = line.rstrip("\n").split("\t")

            if len(fields) < 6:
                fields = line.rstrip("\n").split()

            if len(fields) < 6:
                continue

            rank_code = fields[3]
            taxid = fields[4]
            name = fields[5].strip()

            # Species only for the initial comparison
            if rank_code != "S":
                continue

            try:
                abundance = float(fields[0])
                taxid = int(taxid)
            except ValueError:
                continue

            records.append({
                "sample_id": sample,
                "method": "Kraken2",
                "taxid": taxid,
                "taxon_name": name,
                "rank": "species",
                "abundance_raw": abundance,
                "abundance_unit": "percent",
                "source_file": str(path),
            })


# ---------- CUSTOM METAX ----------
custom_files = {
    "ERR14871600": "ERR14871600.metax.profile.txt",
    "ERR14871601": "ERR14871601.metax.profile.txt",
    "ERR14871614": "ERR14871614.metax.profile.txt",
    "ERR14871615": "ERR14871615.profile.txt",
    "ERR14871625": "ERR14871625.profile.txt",
    "ERR14871626": "ERR14871626.profile.txt",
}

for sample, filename in custom_files.items():
    path = ROOT / "results" / "metax_custom" / filename

    if not path.exists():
        print(f"MISSING: {path}")
        continue

    with path.open() as fh:
        for line in fh:
            fields = line.strip().split()

            if len(fields) < 6:
                continue

            # Locate taxid and rank after potentially multiword taxon name
            rank_idx = None

            for i in range(len(fields)):
                if fields[i] in {
                    "species", "genus", "family", "order",
                    "class", "phylum", "kingdom", "domain"
                }:
                    rank_idx = i
                    break

            if rank_idx is None or rank_idx < 2:
                continue

            try:
                taxid = int(fields[rank_idx - 1])
                abundance = float(fields[rank_idx + 3])
            except (ValueError, IndexError):
                continue

            name = " ".join(fields[:rank_idx - 1])
            rank = fields[rank_idx]

            if rank != "species":
                continue

            records.append({
                "sample_id": sample,
                "method": "Custom_Metax",
                "taxid": taxid,
                "taxon_name": name,
                "rank": rank,
                "abundance_raw": abundance,
                "abundance_unit": "percent",
                "source_file": str(path),
            })


# ---------- VMGC METAX ----------
# ---------- VMGC METAX ----------
for sample in SAMPLES:
    path = ROOT / "results" / "VMGC" / f"VMGC_{sample}.profile.txt"

    if not path.exists():
        print(f"MISSING: {path}")
        continue

    with path.open() as fh:
        header_line = fh.readline().strip()
        column_line = fh.readline().strip()

    # Profiles may have metadata before the actual table header
    if column_line.startswith("#"):
        column_line = column_line.lstrip("#")

    columns = column_line.split("\t")

    df = pd.read_csv(
        path,
        sep="\t",
        skiprows=1,
        names=columns
    )

    if "rank" not in df.columns or "abundance" not in df.columns:
        print(f"Unexpected profile format: {path}")
        print("Columns detected:", df.columns.tolist())
        continue

    df = df[df["rank"] == "species"]

    for _, row in df.iterrows():
        records.append({
            "sample_id": sample,
            "method": "VMGC_Metax",
            "taxid": int(row["taxid"]),
            "taxon_name": row["name"],
            "rank": "species",
            "abundance_raw": float(row["abundance"]),
            "abundance_unit": "percent",
            "source_file": str(path),
        })


# ---------- COMBINE ----------
data = pd.DataFrame(records)

if data.empty:
    raise RuntimeError("No data extracted!")

# Check duplicated sample-method-taxid records
duplicates = data.duplicated(
    ["sample_id", "method", "taxid"], keep=False
)

if duplicates.any():
    print("WARNING: duplicate records found:")
    print(data[duplicates].to_string(index=False))

# Save extracted data before normalization
data.to_csv(
    OUT / "comparison_species_long_raw.tsv",
    sep="\t",
    index=False
)

# Normalize within each sample-method over detected species
data["abundance_normalized"] = (
    data.groupby(["sample_id", "method"])["abundance_raw"]
        .transform(lambda x: x / x.sum() * 100)
)

# Save normalized long format
data.to_csv(
    OUT / "comparison_species_long.tsv",
    sep="\t",
    index=False
)

# ---------- WIDE MATRICES ----------
for abundance_col, filename in [
    ("abundance_raw", "comparison_species_raw_matrix.tsv"),
    ("abundance_normalized", "comparison_species_normalized_matrix.tsv"),
]:
    matrix = data.pivot_table(
        index=["sample_id", "taxid", "taxon_name"],
        columns="method",
        values=abundance_col,
        aggfunc="sum",
        fill_value=0,
    ).reset_index()

    matrix.to_csv(OUT / filename, sep="\t", index=False)


# ---------- QC ----------
qc = (
    data.groupby(["sample_id", "method"])
    .agg(
        n_species=("taxid", "nunique"),
        sum_raw_abundance=("abundance_raw", "sum"),
        sum_normalized=("abundance_normalized", "sum"),
    )
    .reset_index()
)

qc.to_csv(OUT / "comparison_species_qc.tsv", sep="\t", index=False)

print("\nExtraction complete.")
print(f"Records: {len(data)}")
print(f"Output directory: {OUT}")

print("\nQC:")
print(qc.to_string(index=False))
