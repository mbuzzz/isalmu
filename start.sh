#!/bin/bash

# Folder Path
PROJECT_DIR="/home/tumbustd/Documents/Development/isalmu"

echo "=================================================="
echo "🚀 Memulai isalmu.com (Backend API & Frontend UI)"
echo "=================================================="

# 1. Bersihkan proses lama
echo "Membersihkan port 8000 dan 1118..."
fuser -k 8000/tcp 2>/dev/null || true
fuser -k 1118/tcp 2>/dev/null || true
sleep 1

# 2. Jalankan Backend (FastAPI)
echo "Menjalankan Backend (Port 8000)..."
cd $PROJECT_DIR/backend
source venv/bin/activate
nohup uvicorn main:app --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend berjalan dengan PID: $BACKEND_PID"

# Tunggu backend siap
sleep 3

# 3. Jalankan Frontend (Vite React)
echo "Menjalankan Frontend (Port 1118)..."
cd $PROJECT_DIR/frontend
nohup npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ Frontend berjalan dengan PID: $FRONTEND_PID"

echo "=================================================="
echo "🌟 Aplikasi siap diakses!"
echo "➡️  Buka browser: http://localhost:1118"
echo "➡️  API Docs    : http://localhost:8000/docs"
echo "=================================================="
echo "Untuk mematikan aplikasi, jalankan: ./stop.sh"
