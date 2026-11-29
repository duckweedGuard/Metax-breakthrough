#!/bin/bash
mkdir -p metax_custom_db/genomes
cd metax_custom_db/genomes

while IFS= read -r species; do
    if [ -z "$species" ]; then continue; fi

    clean_name=$(echo "$species" | tr ' ' '_')

    # Если папка уже существует, пропускаем
    if [ -d "${clean_name}" ]; then
        echo "Уже скачано: $species"
        continue
    fi

    echo "Скачивание: $species"
    # Добавляем || true, чтобы скрипт не останавливался, если геном не найдется
    datasets download genome taxon "$species" --reference --filename "${clean_name}.zip" || true

    if [ -f "${clean_name}.zip" ]; then
        unzip -q "${clean_name}.zip" -d "${clean_name}"
        rm "${clean_name}.zip"
    else
        echo "Пропущено (нет референса в NCBI): $species"
    fi
    sleep 1
done < ../../results/selected_species.txt

echo "Все возможные геномы скачаны!"
