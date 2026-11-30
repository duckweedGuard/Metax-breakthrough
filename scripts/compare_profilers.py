import pandas as pd
import glob
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ==========================================
# 1. Обработка Kraken2 (группируем до видов)
# ==========================================
print("Загружаем Kraken2...")
kraken_df = pd.read_csv("results/kraken_species_matrix.csv", index_col=0)

# Функция для получения названия вида (первые два слова)
def get_species_name(full_name):
    parts = str(full_name).split()
    if len(parts) >= 2:
        return f"{parts[0]} {parts[1]}"
    return full_name

# Группируем колонки с одинаковыми названиями видов и суммируем проценты
kraken_species_df = kraken_df.T.groupby(get_species_name).sum().T

# ==========================================
# 2. Обработка MetaX
# ==========================================
print("Загружаем MetaX...")
metax_data = {}
metax_dir = "results/metax_custom"

for filepath in glob.glob(os.path.join(metax_dir, "*profile.txt")):
    sample_name = os.path.basename(filepath).split('.')[0]

    # Читаем файл (разделитель - табуляция или пробелы)
    # В MetaX 6-й столбец (индекс 5) - это процент
    try:
        df = pd.read_csv(filepath, sep='\t', header=None)
        if df.shape[1] < 6:
            df = pd.read_csv(filepath, sep='\s+', header=None)
    except:
        df = pd.read_csv(filepath, sep='\s+', header=None)

    # Берем название вида (первый столбец) и процент (шестой столбец)
    # Название может состоять из двух слов, поэтому используем get_species_name
    species = [get_species_name(x) for x in df[0]]
    percentages = df[5]

    # Сохраняем в словарь
    metax_data[sample_name] = dict(zip(species, percentages))

metax_df = pd.DataFrame.from_dict(metax_data, orient='index').fillna(0)

# ==========================================
# 3. Функция предсказания CST
# ==========================================
def predict_cst(row):
    # Ищем ключевые бактерии
    crispatus = sum([row.get(c, 0) for c in row.index if "Lactobacillus crispatus" in c])
    iners = sum([row.get(c, 0) for c in row.index if "Lactobacillus iners" in c])
    gasseri = sum([row.get(c, 0) for c in row.index if "Lactobacillus gasseri" in c])
    jensenii = sum([row.get(c, 0) for c in row.index if "Lactobacillus jensenii" in c])

    max_val = max(crispatus, iners, gasseri, jensenii)
    if max_val < 10.0:
        return "CST IV"
    elif max_val == crispatus: return "CST I"
    elif max_val == gasseri: return "CST II"
    elif max_val == iners: return "CST III"
    elif max_val == jensenii: return "CST V"
    return "Unknown"

print("\n--- Сравнение предсказаний CST ---")
comparison = []
for sample in metax_df.index:
    kraken_cst = predict_cst(kraken_species_df.loc[sample]) if sample in kraken_species_df.index else "N/A"
    metax_cst = predict_cst(metax_df.loc[sample])
    comparison.append({"Sample": sample, "Kraken2_CST": kraken_cst, "MetaX_CST": metax_cst})
    print(f"Образец: {sample} | Kraken2: {kraken_cst} | MetaX: {metax_cst}")

pd.DataFrame(comparison).to_csv("results/cst_comparison.csv", index=False)

# ==========================================
# 4. Построение графиков (сравнение L. crispatus)
# ==========================================
print("\nСтроим графики...")
plt.figure(figsize=(10, 6))

# Берем только Lactobacillus crispatus
kraken_crisp = kraken_species_df[[c for c in kraken_species_df.columns if c == "Lactobacillus crispatus"]].sum(axis=1)
metax_crisp = metax_df[[c for c in metax_df.columns if c == "Lactobacillus crispatus"]].sum(axis=1)

# Объединяем в один датафрейм для графика
plot_df = pd.DataFrame({
    'Sample': kraken_crisp.index,
    'Kraken2 (L. crispatus %)': kraken_crisp.values,
    'MetaX (L. crispatus %)': metax_crisp.values
}).set_index('Sample')

plot_df.plot(kind='bar', figsize=(10, 6), color=['#4C72B0', '#DD8452'])
plt.title('Доля Lactobacillus crispatus: Kraken2 vs Custom MetaX')
plt.ylabel('Относительная численность (%)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("results/comparison_crispatus.png", format="png", dpi=300, bbox_inches="tight")
plt.close()
print("График сохранен в results/comparison_crispatus.png")

# Выводим таблицы для отчета
print("\nТаблица MetaX (первые 5 видов):")
print(metax_df.iloc[:, :5].head())
