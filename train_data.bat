@echo off
echo =======================================================
echo  🧠 ISALMU.COM - AI DATA TRAINING TOOL                 
echo =======================================================

set PROJECT_DIR=%cd%
set TRAINING_FOLDER=%PROJECT_DIR%\data data untuk training

cd backend
if not exist venv\Scripts\activate.bat (
    echo ❌ Error: Virtual environment tidak ditemukan di folder backend.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
set PYTHONPATH=%PROJECT_DIR%\backend

echo ⏳ Memulai penyerapan data dari folder: %TRAINING_FOLDER%
python scripts\ingest_data.py "%TRAINING_FOLDER%"

echo =======================================================
echo ✅ Training selesai. RAG siap digunakan!
pause
