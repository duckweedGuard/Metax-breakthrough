import os
import glob
import json

# 1. Загружаем таксономические ID из names.dmp
name2taxid = {}
dmp_path = "databases/names.dmp"   # путь к файлу, который вы распаковали
if os.path.exists(dmp_path):
    with open(dmp_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split("\t|\t")
            if len(parts) >= 2:
                taxid = parts[0].strip()
                name = parts[1].strip()
                name2taxid[name] = taxid
    print(f"Загружено {len(name2taxid)} названий из names.dmp")
else:
    print("ВНИМАНИЕ: databases/names.dmp не найден. ID из dmp использоваться не будут.")

out_fasta = "metax_custom_db/custom_db.fasta"
total_seqs = 0
skipped_genomes = []

with open(out_fasta, "w") as out:
    for folder in glob.glob("metax_custom_db/genomes/*/"):
        species_clean = os.path.basename(os.path.normpath(folder))
        species_name = species_clean.replace("_", " ")

        # --- Пытаемся получить TaxID ---
        txid = None
        # 1) Из JSON-отчёта NCBI
        json_reports = glob.glob(os.path.join(folder, "ncbi_dataset", "data", "*", "assembly_data_report.jsonl"))
        if json_reports:
            with open(json_reports[0], "r", encoding="utf-8") as jf:
                for line in jf:
                    data = json.loads(line)
                    if "organism" in data and "taxId" in data["organism"]:
                        txid = str(data["organism"]["taxId"])
                        break
        # 2) Если не нашли — ищем по названию в names.dmp
        if not txid or txid == "0":
            txid = name2taxid.get(species_name)

        # 3) Если ID всё ещё нет — пропускаем этот геном
        if not txid or txid == "0":
            skipped_genomes.append(species_name)
            print(f"⚠️ Пропущен геном (не найден TaxID): {species_name}")
            continue

        # --- Ищем последовательности и пишем в FASTA ---
        fna_files = glob.glob(os.path.join(folder, "ncbi_dataset", "data", "*", "*.fna"))
        for fna in fna_files:
            with open(fna, "r", encoding="utf-8") as f_in:
                seq_counter = 0
                for line in f_in:
                    if line.startswith(">"):
                        seq_counter += 1
                        total_seqs += 1
                        genome_id = f"{species_clean}_g{seq_counter}"
                        # Формат Metax: >genome_id|txid|species_txid|sequence_id|genome_size
                        # В качестве genome_size можно указать любое число или убрать поле; оставляем 0.
                        out.write(f">{genome_id}|{txid}|{txid}|seq{seq_counter}|0\n")
                    else:
                        out.write(line)

print(f"\nГотово! Создан {out_fasta} с {total_seqs} последовательностями.")
if skipped_genomes:
    print(f"Пропущено геномов из-за отсутствия TaxID: {len(skipped_genomes)}")
    for s in skipped_genomes:
        print(f"  - {s}")