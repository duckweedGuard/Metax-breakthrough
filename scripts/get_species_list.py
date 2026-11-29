import pandas as pd

# Загружаем матрицу, которую сделал Kraken2
df = pd.read_csv("results/kraken_species_matrix.csv", index_col=0)

# Собираем все виды, которые встречаются хотя бы в одном образце с ненулевой abund
# Названия в таблице Kraken2 могут быть в формате "Lactobacillus crispatus"
# Нам нужны научные названия
all_species = set()
for col in df.columns:
    # В Kraken2 названия видов обычно не содержат лишних префиксов
    # Но могут быть подвиды (штаммы), их можно отбросить или оставить
    if df[col].sum() > 0:
        # Берём только первые два слова (род + вид)
        parts = col.strip().split()
        if len(parts) >= 2:
            species_name = f"{parts[0]} {parts[1]}"
            all_species.add(species_name)

# Сохраняем список в файл
with open("results/selected_species.txt", "w") as f:
    for species in sorted(all_species):
        f.write(f"{species}\n")

print(f"Найдено уникальных видов: {len(all_species)}")
print("Список сохранён в results/selected_species.txt")
