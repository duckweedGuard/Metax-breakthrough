import csv

# Читаем 16S
s16 = {}
with open('filereport_read_run_PRJEB50407.tsv') as f:
    reader = csv.DictReader(f, delimiter='\t')
    for row in reader:
        if row.get('sample_accession'):
            s16[row['sample_accession']] = row

# Читаем WGS
wgs = {}
with open('filereport_read_run_PRJEB87999.tsv') as f:
    reader = csv.DictReader(f, delimiter='\t')
    for row in reader:
        if row.get('sample_accession'):
            wgs[row['sample_accession']] = row

# Находим пересечение
overlap = list(set(s16.keys()) & set(wgs.keys()))
print(f"Найдено парных образцов (16S + WGS): {len(overlap)}")

# Берем первые 5 пар для теста
selected_pairs = overlap[:5]

with open('download_script.sh', 'w') as out:
    for sa in selected_pairs:
        out.write(f"# Sample: {sa}\n")
        # Ссылки на 16S
        for url in s16[sa]['fastq_ftp'].split(';'):
            if url: out.write(f"wget -c http://{url}\n")
        # Ссылки на WGS
        for url in wgs[sa]['fastq_ftp'].split(';'):
            if url: out.write(f"wget -c http://{url}\n")

print("Скрипт download_script.sh успешно создан!")
