#!/bin/bash
echo "======================================================="
echo " 🧠 ISALMU.COM - AI DATA TRAINING TOOL                 "
echo "======================================================="

PROJECT_DIR="/home/tumbustd/Documents/Development/isalmu"
TRAINING_FOLDER="$PROJECT_DIR/data data untuk training"

cd $PROJECT_DIR/backend
if [ ! -d "venv" ]; then
    echo "❌ Error: Virtual environment tidak ditemukan di folder backend."
    exit 1
fi

source venv/bin/activate
export PYTHONPATH="$PROJECT_DIR/backend"

echo "⏳ Memulai penyerapan data dari folder: $TRAINING_FOLDER"
python scripts/ingest_data.py "$TRAINING_FOLDER"

echo "======================================================="
echo "✅ Training selesai. RAG siap digunakan!"
