#!/bin/bash
source $(conda info --base)/etc/profile.d/conda.sh
conda activate metax

DB_PATH=~/ITMO/omics/project2/databases/metax_db
DMP_DIR=~/ITMO/omics/project2/databases
INPUT_DIR=~/ITMO/omics/project2/raw_fastq
OUT_DIR=~/ITMO/omics/project2/results/metax
mkdir -p $OUT_DIR

for R1 in $INPUT_DIR/ERR148*_1.fastq.gz; do
    SAMPLE=$(basename $R1 _1.fastq.gz)
    R2=$INPUT_DIR/${SAMPLE}_2.fastq.gz

    echo "Обработка $SAMPLE..."
    metax profile --db $DB_PATH/metax_db.json \
                  --dmp-dir $DMP_DIR \
                  -t 4 \
                  -i "$R1,$R2" \
                  -p \
                  -o $OUT_DIR/${SAMPLE}.metax
done
echo "Metax завершен!"
