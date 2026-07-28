#!/bin/bash
echo "🛑 Mematikan isalmu.com..."
fuser -k 8000/tcp 2>/dev/null || true
fuser -k 1118/tcp 2>/dev/null || true
echo "✅ Aplikasi berhasil dimatikan."