# Читаем исходный список
with open("results/selected_species.txt", "r") as f:
    species_list = [line.strip() for line in f if line.strip()]

clean_list = []
for sp in species_list:
    # Пропускаем человека, вирусы и обобщенные названия
    if "Homo sapiens" in sp: continue
    if " sp." in sp: continue
    if "bacterium" in sp.lower(): continue
    if "virus" in sp.lower(): continue

    # Берем только те, где есть Род и Вид (минимум 2 слова)
    parts = sp.split()
    if len(parts) >= 2:
        clean_list.append(sp)

# Сохраняем обратно
with open("results/selected_species.txt", "w") as f:
    for sp in clean_list:
        f.write(f"{sp}\n")

print(f"Осталось видов после очистки: {len(clean_list)}")
