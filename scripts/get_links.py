import pandas as pd
import urllib.request
import urllib.parse
import time

# Читаем таблицу
df = pd.read_csv('LebeerLab-isala_pairs-ac59c56/data/metadata.csv')

# Берем первые 5 семей для теста
families = df['family_number'].unique()[:5]
subset = df[df['family_number'].isin(families)]

print(f"Собираем данные для семей: {list(families)}")

with open('download_script.sh', 'w') as f:
    for _, row in subset.iterrows():
        code = row['code']
        sample_id = row['bioSampleId']

        # Формируем запрос к ENA API
        query = urllib.parse.quote(f'sample_alias="{sample_id}" OR sample_title="{sample_id}"')
        url = f'https://www.ebi.ac.uk/ena/portal/api/search?result=read_run&query={query}&fields=study_accession,run_accession,library_strategy,fastq_ftp&format=tsv'

        try:
            response = urllib.request.urlopen(url).read().decode('utf-8').strip()
            lines = response.split('\n')

            if len(lines) > 1:
                for line in lines[1:]:
                    parts = line.split('\t')
                    if len(parts) >= 4:
                        study, run, strategy, ftp = parts[0], parts[1], parts[2], parts[3]
                        print(f"{code} | {sample_id} | {study} | {strategy} | {run}")

                        if ftp and ftp != 'None':
                            for link in ftp.split(';'):
                                if link:
                                    f.write(f"wget -c http://{link}\n")
            else:
                print(f"❌ Не найдено данных для {code} ({sample_id})")
        except Exception as e:
            print(f"Ошибка для {sample_id}: {e}")

        time.sleep(0.5) # Пауза, чтобы не перегружать сервер ENA

print("\n✅ Готово! Файл download_script.sh создан.")
