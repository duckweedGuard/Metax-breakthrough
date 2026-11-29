import os
import pandas as pd

# Путь к файлам Kraken2
input_dir = "results/kraken"
output_file = "results/kraken_species_matrix.csv"

data = {}

for filename in os.listdir(input_dir):
    if filename.endswith(".kreport"):
        sample_name = filename.replace(".kreport", "")
        filepath = os.path.join(input_dir, filename)

        # Читаем файл Kraken2
        # Формат: Percentage, Reads, Taxon_Reads, Rank, TaxID, Name
        df = pd.read_csv(filepath, sep='\t', header=None,
                         names=['pct', 'reads', 'taxon_reads', 'rank', 'taxid', 'name'])

        # Оставляем только виды (Species) и штаммы (Strains, если есть)
        # В Kraken2 виды имеют ранг 'S', штаммы 'S1', 'S2' и т.д.
        species_df = df[df['rank'].astype(str).str.startswith('S')]

        # Очищаем названия от лишних пробелов
        species_df['name'] = species_df['name'].str.strip()

        # Сохраняем процентное содержание в словарь (Название бактерии: процент)
        data[sample_name] = dict(zip(species_df['name'], species_df['pct']))

# Создаем итоговую таблицу (строки - образцы, столбцы - бактерии)
matrix = pd.DataFrame.from_dict(data, orient='index')
matrix = matrix.fillna(0) # Заполняем пропуски нулями
matrix.index.name = "Sample"

# Сохраняем в CSV
os.makedirs("results", exist_ok=True)
matrix.to_csv(output_file)
print(f"Таблица сохранена в {output_file}")
print(f"Размер таблицы: {matrix.shape[0]} образцов, {matrix.shape[1]} видов бактерий")
