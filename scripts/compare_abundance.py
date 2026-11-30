from pathlib import Path
import pandas as pd
import numpy as np

OUT = Path("results/comparison")

df = pd.read_csv(
    OUT / "common_species_by_sample.tsv",
    sep="\t"
)

pairs = [
    ("Kraken2", "Custom"),
    ("Kraken2", "VMGC"),
    ("Custom", "VMGC"),
]

metrics = []

for sample, group in df.groupby("sample_id"):

    for method_a, method_b in pairs:

        col_a_raw = f"{method_a}_raw"
        col_b_raw = f"{method_b}_raw"

        col_a_norm = f"{method_a}_normalized"
        col_b_norm = f"{method_b}_normalized"

        a_raw = group[col_a_raw]
        b_raw = group[col_b_raw]

        a_norm = group[col_a_norm]
        b_norm = group[col_b_norm]

        metrics.append({
            "sample_id": sample,
            "method_a": method_a,
            "method_b": method_b,
            "n_common_species": len(group),

            "spearman_raw": a_raw.corr(b_raw, method="spearman"),
            "pearson_raw": a_raw.corr(b_raw, method="pearson"),
            "MAE_raw": np.mean(np.abs(a_raw - b_raw)),

            "spearman_normalized": a_norm.corr(
                b_norm, method="spearman"
            ),
            "pearson_normalized": a_norm.corr(
                b_norm, method="pearson"
            ),
            "MAE_normalized": np.mean(
                np.abs(a_norm - b_norm)
            ),
        })

result = pd.DataFrame(metrics)

result.to_csv(
    OUT / "abundance_agreement.tsv",
    sep="\t",
    index=False
)

print(result.to_string(index=False))

