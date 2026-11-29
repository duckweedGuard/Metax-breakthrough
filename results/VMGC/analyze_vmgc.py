from pathlib import Path
import pandas as pd

base = Path("results/VMGC")
files = sorted(base.glob("VMGC_ERR148716*.profile.txt"))

profiles = []

for file in files:
    sample = file.name.replace("VMGC_", "").replace(".profile.txt", "")

    df = pd.read_csv(file, sep="\t", comment="#", header=None)

    # Read column names from the second line of the profile
    with open(file) as f:
        lines = f.readlines()

    header = lines[1].strip().lstrip("#").split("\t")
    df.columns = header

    df["sample"] = sample
    profiles.append(df)

all_data = pd.concat(profiles, ignore_index=True)

# Species-level rows only
species = all_data[all_data["rank"] == "species"].copy()

# Full species abundance matrix
abundance_matrix = species.pivot_table(
    index="name",
    columns="sample",
    values="abundance",
    aggfunc="first",
    fill_value=0
)

abundance_matrix.to_csv(base / "VMGC_species_abundance.tsv", sep="\t")

# Selected species relevant to vaginal microbiome interpretation
cst_species = [
    "Lactobacillus crispatus",
    "Lactobacillus jensenii",
    "Lactobacillus gasseri",
    "Lactobacillus iners",
    "Gardnerella vaginalis",
    "Fannyhessea vaginae",
    "Atopobium vaginae",
    "Prevotella bivia",
    "Prevotella disiens",
    "Megasphaera elsdenii",
    "Sneathia amnii",
    "Sneathia sanguinegens",
    "Mobiluncus mulieris",
    "Mobiluncus curtisii",
]

selected = species[species["name"].isin(cst_species)]

selected_matrix = selected.pivot_table(
    index="name",
    columns="sample",
    values="abundance",
    aggfunc="first",
    fill_value=0
)

selected_matrix.to_csv(base / "VMGC_CST_species.tsv", sep="\t")

# L. crispatus-focused summary
focus = species[species["name"] == "Lactobacillus crispatus"].copy()

summary_columns = [
    "sample", "name", "taxid", "reads", "depth", "abundance",
    "breadth", "expected_breadth", "evidence_depth",
    "best_fit_genome", "mean_identity", "estimated_ani"
]

focus = focus[summary_columns].sort_values("sample")
focus.to_csv(base / "VMGC_Lcrispatus_summary.tsv", sep="\t", index=False)

# Complete species-level table
species.to_csv(base / "VMGC_all_species.tsv", sep="\t", index=False)

print("Samples:", len(files))
print("Species-level rows:", len(species))
print("\nL. crispatus summary:")
print(focus[["sample", "abundance", "breadth", "depth", "mean_identity", "estimated_ani"]].to_string(index=False))
print("\nFiles saved:")
print("VMGC_species_abundance.tsv")
print("VMGC_CST_species.tsv")
print("VMGC_Lcrispatus_summary.tsv")
print("VMGC_all_species.tsv")
