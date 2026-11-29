import pandas as pd
import os

# Загружаем таблицу, которую сделал Kraken2
matrix_file = "results/kraken_species_matrix.csv"
if not os.path.exists(matrix_file):
    print("Ошибка: Сначала запустите parse_kraken.py!")
    exit()

df = pd.read_csv(matrix_file, index_col=0)

# Словарь с ключевыми бактериями для CST (ищем по частичному совпадению названий)
key_species = {
    'L. crispatus': 'Lactobacillus crispatus',
    'L. iners': 'Lactobacillus iners',
    'L. gasseri': 'Lactobacillus gasseri',
    'L. jensenii': 'Lactobacillus jensenii',
    'Gardnerella': 'Gardnerella vaginalis',
    'Atopobium': 'Atopobium vaginae'
}

def predict_cst(row):
    # Находим проценты для каждой ключевой бактерии
    abundances = {}
    for cst_name, full_name in key_species.items():
        # Ищем столбец, в названии которого есть нужная бактерия
        matching_cols = [col for col in row.index if full_name in str(col)]
        if matching_cols:
            # Если нашли, берем максимальное значение (суммируем, если их несколько)
            abundances[cst_name] = row[matching_cols].sum()
        else:
            abundances[cst_name] = 0.0

    # Логика определения CST по доминирующей бактерии
    max_bacteria = max(abundances, key=abundances.get)
    max_val = abundances[max_bacteria]

    if max_val < 10.0: # Если ни одна не доминирует (>10%)
        return "CST IV (Diverse)", abundances
    elif max_bacteria == 'L. crispatus':
        return "CST I", abundances
    elif max_bacteria == 'L. gasseri':
        return "CST II", abundances
    elif max_bacteria == 'L. iners':
        return "CST III", abundances
    elif max_bacteria == 'L. jensenii':
        return "CST V", abundances
    else:
        return "CST IV (Diverse)", abundances

print("--- Предсказание CST на основе WGS (Kraken2) ---")
results = []
for sample in df.index:
    cst, abund = predict_cst(df.loc[sample])
    results.append({'Sample': sample, 'Predicted_CST': cst, 'Dominant_Species': max(abund, key=abund.get)})
    print(f"\nОбразец: {sample}")
    print(f"  Предсказанный CST: {cst}")
    print(f"  Доминирующая бактерия: {max(abund, key=abund.get)} ({abund[max(abund, key=abund.get)]:.2f}%)")

# Сохраняем результат для отчета
pd.DataFrame(results).to_csv("results/cst_predictions.csv", index=False)
print("\nРезультаты сохранены в results/cst_predictions.csv")
