#!/bin/bash
source $(conda info --base)/etc/profile.d/conda.sh
conda activate metax

headers=(
  "genome1|38303|38303|seq1|1000000"
  "genome1|taxid:38303|species:38303|seq1|1000000"
  "genome1|ncbi:38303|ncbi:38303|seq1|1000000"
  "genome1|38303:species|38303:species|seq1|1000000"
  "genome1|seq1|taxid:38303"
  "genome1|seq1|ncbi:38303"
  "genome1|seq1|38303"
  "genome1|seq1|38303:species"
)

for h in "${headers[@]}"; do
  echo ">>> Пробуем заголовок: >$h"
  echo ">$h" > test_header.fasta
  tail -n +2 test.fasta >> test_header.fasta

  rm -rf test_db_out
  if metax index test_header.fasta -o test_db_out > /dev/null 2>&1; then
    echo "✅ РАБОТАЕТ: >$h"
    break
  else
    echo "❌ Не работает"
  fi
done
