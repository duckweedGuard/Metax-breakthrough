#!/bin/bash
source $(conda info --base)/etc/profile.d/conda.sh
conda activate kraken2

DB_PATH=~/ITMO/omics/project2/databases/kraken2_db
INPUT_DIR=~/ITMO/omics/project2/raw_fastq
OUT_DIR=~/ITMO/omics/project2/results/kraken
mkdir -p $OUT_DIR

for R1 in $INPUT_DIR/ERR148*_1.fastq.gz; do
    SAMPLE=$(basename $R1 _1.fastq.gz)
    R2=$INPUT_DIR/${SAMPLE}_2.fastq.gz

    echo "Обработка $SAMPLE..."
    kraken2 --db $DB_PATH \
            --threads 4 \
            --memory-mapping \
            --paired $R1 $R2 \
            --report $OUT_DIR/${SAMPLE}.kreport \
            --output /dev/null
done
echo "Kraken2 завершен!"
