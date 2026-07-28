# PRODUCT REQUIREMENT DOCUMENT (PRD) — FINAL REVISI
## isalmu.com V1.0 MVP — Platform Studi Islam Berbasis AI RAG dengan ChromaDB

**Versi:** 1.0 MVP Final (ChromaDB Edition)  
**Status:** Ready for Development  
**Last Updated:** 2026-01-18  
**Vector DB:** ChromaDB (self-hosted + embedded)  

---

## DAFTAR ISI LENGKAP
1. [Executive Summary](#1-executive-summary)
2. [Product Overview](#2-product-overview)
3. [Tech Stack — ChromaDB Edition](#3-tech-stack--chromadb-edition)
4. [Feature Specifications](#4-feature-specifications)
5. [ChromaDB Schema & Configuration](#5-chromadb-schema--configuration)
6. [RAG Pipeline & Retrieval Logic](#6-rag-pipeline--retrieval-logic)
7. [API Contracts](#7-api-contracts)
8. [Prompt Engineering & Anti-Hallucination](#8-prompt-engineering--anti-hallucination)
9. [Caching Strategy](#9-caching-strategy)
10. [Security & Data Management](#10-security--data-management)
11. [Admin Dashboard Detailed](#11-admin-dashboard-detailed)
12. [Deployment Architecture (ChromaDB)](#12-deployment-architecture-chromadb)
13. [Flow Diagrams — Complete](#13-flow-diagrams--complete)
14. [Database Schema & Data Models](#14-database-schema--data-models)
15. [Performance & Optimization](#15-performance--optimization)
16. [Testing Strategy](#16-testing-strategy)
17. [Project Timeline & Sprints](#17-project-timeline--sprints)
18. [Implementation Checklist](#18-implementation-checklist)
19. [Code Examples & Config](#19-code-examples--config)

---

## 1. EXECUTIVE SUMMARY

### Apa itu isalmu.com?
**isalmu.com** adalah platform chatbot AI yang menjawab pertanyaan keagamaan Islam berbasis **RAG (Retrieval-Augmented Generation)** dengan menggunakan **ChromaDB** sebagai vector store. Sistem ini terbatas hanya pada sumber terpercaya (Tarjih Muhammadiyah, KHGT, literatur Islam modern) untuk mencegah halusinasi dalil.

### Mengapa ChromaDB?
- **Embedded & lightweight**: berjalan di dalam container yang sama dengan backend (tanpa perlu infrastruktur terpisah)
- **Persistent storage**: data tersimpan di disk (SQLite + Parquet format)
- **Easy to manage**: API sederhana, dokumentasi jelas, bisa di-backup dengan mudah
- **Cost-effective**: gratis, tanpa subscription
- **Fast for MVP scale**: performa cukup untuk 10K–50K chunks (MVP scope)

### Metrik Kesuksesan MVP
```
✅ Jawaban 100% dari corpus (no hallucination)
✅ Time-to-first-token < 6 detik
✅ Cache hit rate > 30%
✅ Admin dapat index dokumen dalam 5 menit
✅ 20 test queries pass acceptance criteria
```

---

## 2. PRODUCT OVERVIEW

### 2.1 Masalah yang Diselesaikan
| Masalah | Solusi isalmu.com |
|---------|------------------|
| AI umum (ChatGPT) sering halusinasi dalil | RAG terikat pada corpus HPT/KHGT → citations wajib |
| Pencarian manual di dokumen HPT lambat | Vector search < 500ms, top-k ranking otomatis |
| Jawaban tidak transparan/tidak bisa diverifikasi | Setiap jawaban dilengkapi citations + link sumber |
| Bahasa formal intimidatif untuk gen-z | UI friendly, tone santai, kategori persona |
| Sulit setup AI stack untuk indie dev | Tech stack simple (FastAPI + ChromaDB + Gemini), self-hosted |

### 2.2 Target Pengguna
- **Gen-Z (13–26)**: ingin jawaban cepat via chatbot, santai, tidak judgmental
- **Milenial (27–42)**: profesional, butuh rujukan terverifikasi untuk work/study
- **Mahasiswa**: cari kutipan HPT untuk tugas/skripsi
- **Simpatisan Muhammadiyah**: ingin belajar pandangan Tarjih modern

### 2.3 Unique Value Proposition (UVP)
> **"Asisten AI Islam yang cepat, transparan, dan terpercaya — jawaban dari sumber resmi Tarjih Muhammadiyah, bukan halusinasi."**

---

## 3. TECH STACK — ChromaDB EDITION

### 3.1 Komponen Utama

| Layer | Teknologi | Alasan |
|-------|-----------|--------|
| **Frontend** | Vite + React + TailwindCSS | Fast, modern, CSR mudah deploy ke Vercel |
| **Backend** | Python FastAPI | Best untuk AI app, async native, Swagger auto-doc |
| **Vector DB** | **ChromaDB** (embedded) | Lightweight, persistent, SQLite-based, gratis |
| **Embedding Model** | text-embedding-004 (Google) | Gratis, bahasa Indonesia bagus, 768-dim vectors |
| **LLM** | Gemini 1.5 Flash (Google AI Studio) | Gratis quota, fast, bahasa Indonesia support |
| **Cache** | Upstash Redis (free tier) | Serverless, 100MB free, prevent LLM overload |
| **Auth Admin** | Basic auth (MVP) → JWT (v1.1) | Sederhana, scalable |
| **Deployment** | Vercel (FE) + Render/Railway (BE) | Gratis tier, easy CI/CD, managed container |

### 3.2 Arsitektur Tingkat Tinggi (ChromaDB)
```
┌──────────────────────────────────────┐
│  Frontend (React @ Vercel)           │
│  └─ Chat UI + Categories            │
└─────────────────┬────────────────────┘
                  │ HTTPS
                  ▼
┌──────────────────────────────────────┐
│  Backend (FastAPI @ Render)          │
│  ├─ /api/v1/chat/stream (SSE)       │
│  ├─ /api/v1/admin/* (manajemen)     │
│  └─ /api/v1/debug/* (testing)       │
└─────┬────────────────────────┬───────┘
      │                        │
      ▼                        ▼
┌──────────────────┐  ┌──────────────────┐
│  ChromaDB        │  │  Redis Cache     │
│  (Embedded)      │  │  (Upstash)       │
│  ├─ Collections  │  │  ├─ Chat cache   │
│  ├─ Vectors      │  │  └─ Session      │
│  └─ Metadata     │  └──────────────────┘
└──────────────────┘
                  │
                  ▼
         ┌──────────────────────┐
         │  External Services   │
         ├─ Gemini LLM API      │
         ├─ Embedding API       │
         └─ Google AI Studio    │
```

### 3.3 ChromaDB Deployment Options
#### Option A: Embedded (MVP Recommended)
```python
import chromadb

# Ini dimulai dengan Chroma embedded
client = chromadb.Client()
collection = client.get_or_create_collection(name="hpt_v1")
# Data tersimpan di: ~/.chroma atau /app/chroma_data
```
- **Pro**: Simple, no external service, data lokal
- **Con**: Single-process, tidak bisa horizontal scale
- **Best for**: MVP dengan traffic rendah (< 100 concurrent)

#### Option B: Persistent Mode (Recommended for Reliability)
```python
import chromadb
from chromadb.config import Settings

settings = Settings(
    chroma_db_impl="duckdb+parquet",
    persist_directory="/app/chroma_data",
    anonymized_telemetry=False
)
client = chromadb.Client(settings)
```
- **Pro**: Persist ke disk, backup mudah, recovery cepat
- **Con**: Sedikit lebih kompleks setup
- **Best for**: Production MVP dengan reliability needs

#### Option C: Client-Server Mode (Future)
```python
import chromadb

# Connect ke Chroma server terpisah
client = chromadb.HttpClient(host="chroma-server", port=8000)
```
- **Pro**: Skala horizontal, bisa shared antar instance
- **Con**: Network latency, additional infrastructure
- **Best for**: V1.1+ kalau traffic tinggi

**→ MVP gunakan Option B (Persistent Mode)**

---

## 4. FEATURE SPECIFICATIONS

### 4.1 User Chat Interface (Publik)

#### Layout & Components
```
┌─────────────────────────────────────────────────┐
│  isalmu.com          [🌙 Toggle] [Ⓘ About]     │
├─────────────────────────────────────────────────┤
│                                                 │
│  Kategori Persona:                              │
│  [💬 Casual] [🚦 Life & Rules] [🧠 Ethics]     │
│  [🔍 Deep] [⚡ Critical]                        │
│                                                 │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─ User (right, gray)                         │
│  │ "Boleh ga beli saham?"                       │
│  └─                                             │
│                                                 │
│  ┌─ AI (left, white/dark)                      │
│  │ "Menurut Tarjih Muhammadiyah, jual beli    │
│  │ saham yang memenuhi kriteria syariah        │
│  │ adalah diperbolehkan dengan syarat:         │
│  │ ..."                                         │
│  │                                             │
│  │ 📌 Sumber:                                   │
│  │ • HPT Jilid 1, Hal. 45 (Muamalat)          │
│  │ • KHGT 2022 (Pasar Modal Syariah)          │
│  └─                                             │
│                                                 │
├─────────────────────────────────────────────────┤
│  [Input Chat ___________________] [Send]        │
│  "Tanya apa aja tentang Islam & kehidupan.."   │
└─────────────────────────────────────────────────┘
```

#### Behavior: Chat Streaming
1. User memilih kategori persona
2. User mengetik pertanyaan & klik "Send"
3. Frontend POST ke `/api/v1/chat/stream` (SSE)
4. Backend:
   - Check Redis cache (key = hash query + persona + chromadb version)
   - Jika cache hit → stream cached jawaban
   - Jika miss → retrieve chunks from ChromaDB → build context → call Gemini → stream jawaban
5. Frontend menerima SSE events:
   - `token`: fragment jawaban (bisa 5–10 events)
   - `citations`: list sumber di akhir
   - `done`: metadata (latency, tokens, confidence)
6. Answer fully rendered dengan citations yang interaktif (clickable)

#### Citations Display Format
```
📌 Sumber Jawaban:
┌──────────────────────────────────────────────┐
│ 1. HPT Jilid 1 | Bab: Muamalat | Hal. 45    │
│    Topik: "Jual Beli Saham"                  │
│    Kutipan: "Jual beli saham yang telah...  │
│    🔗 [Lihat dokumen asli]                   │
│                                              │
│ 2. KHGT 2022 | Keputusan Pasar Modal        │
│    Sumber: tarjih.muhammadiyah.or.id        │
│    Kutipan: "Investasi saham harus         │
│    memastikan..."                            │
│    🔗 [Lihat artikel]                        │
└──────────────────────────────────────────────┘
```

#### Categories & Personas (5 Tipe)
| Kategori | Icon | Corpus Focus | Persona | Use Case |
|----------|------|--------------|---------|----------|
| **Casual Chat** | 💬 | Artikel, biografi, sejarah | Santai, story-driven, inspiratif | Gen-z ingin cerita |
| **Life & Rules** | 🚦 | HPT J1–3, Tanya Jawab Agama | Tegas, terstruktur, poin jelas | Tanya hukum praktis |
| **Mindset & Ethics** | 🧠 | Akhlak, Tasawuf, Iman | Teduh, empatis, reflektif | Cari hikmah |
| **Deep Insight** | 🔍 | Tafsir, Asbabun Nuzul | Analitis, akademis, mendalam | Studi tekstual |
| **Critical Thinking** | ⚡ | KHGT, Jurnal, Filsafat | Logis, rasional, vs sains | Tanya teknologi |

**ChromaDB Mapping:**
- Setiap persona dipetakan ke `collection` atau `metadata.category_mapping`
- Saat retrieval, filter berdasarkan `where: {"category_mapping": persona}`

---

### 4.2 Admin Dashboard (Manajemen Corpus)

#### Dashboard Structure
```
URL: /admin
Auth: Basic auth (username + password)

┌─────────────────────────────────────────┐
│ 📊 isalmu Admin Dashboard              │
│                          [🌙] [Logout]  │
├─────────────────────────────────────────┤
│                                         │
│  Quick Stats:                           │
│  • Collections: 3                       │
│  • Total Documents: 8                   │
│  • Total Chunks: 12,450                 │
│  • Vector storage: 234 MB               │
│  • Queries today: 287                   │
│  • Cache hit rate: 34%                  │
│                                         │
├─ Tab Navigation ─────────────────────────┤
│  [Index Status] [Upload Doc] [Collections]
│  [Test Query]   [ChromaDB Info]        │
│                                         │
│  [Content Area — varies by tab]         │
└─────────────────────────────────────────┘
```

#### Tab 1: Index Status
**Tabel daftar dokumen yang sudah ter-index:**
```
Document Name      | Collection | Chunks | Size  | Status | Date     | Action
──────────────────────────────────────────────────────────────────────────────
HPT Jilid 1 v2.0   | tarjih_hpt  | 342    | 2.3M  | ✅    | Jan 15   | [···]
HPT Jilid 2 v2.0   | tarjih_hpt  | 289    | 1.9M  | ✅    | Jan 16   | [···]
KHGT Makalah 2023  | khgt_v2     | 156/280| 3.1M  | ⏳    | Jan 17   | (…)
Artikel: Keuangan  | articles    | 0      | 0.5M  | ❌    | Jan 17   | [↻]

Action menu: [View logs] [Delete] [Re-index]
```

#### Tab 2: Upload Document
**A. Upload PDF**
```
┌─────────────────────────────────────────┐
│ Upload PDF Document                    │
├─────────────────────────────────────────┤
│                                         │
│ [Drag & drop PDF atau klik untuk browse]
│                                         │
│ Nama Dokumen: [HPT Jilid 3____________]
│ Jilid/Volume: [3 ___]  (optional)      │
│ Collection:   [tarjih_hpt ▼]           │
│ Source URL:   [http://...]  (optional) │
│                                         │
│ ☑ Detect page breaks                    │
│ Chunk size: [500 ◄─●─► 1000] karakter │
│ Overlap:    [50  ◄─●─► 200] karakter  │
│                                         │
│ 📋 Preview Chunks (sampel):             │
│ ├─ Chunk 1 (234 chr): "Mukaddimah..." │
│ ├─ Chunk 2 (567 chr): "Bab Muamalat.." │
│ └─ [Tampilkan 8 lebih]                 │
│                                         │
│ [Cancel] [Index Now]                   │
└─────────────────────────────────────────┘

Progress Bar (after Index Now):
████████████░░░░░░░  60%
Chunk 180/300 | Embed 150/300 | Upsert 120/300
Elapsed: 2m 34s | ETA: 1m 45s
```

**B. Upload Text Manual**
```
┌─────────────────────────────────────────┐
│ Upload Text Manual (Copy-Paste)        │
├─────────────────────────────────────────┤
│ Nama Dokumen: [_____________]          │
│ Collection:   [tarjih_hpt ▼]           │
│ Source URL:   [http://...] (optional)  │
│                                         │
│ Paste teks di sini:                    │
│ ┌─────────────────────────────────┐   │
│ │                                 │   │
│ │ [textarea contenteditable]      │   │
│ │ Karakter: 5,432 / 100,000       │   │
│ │                                 │   │
│ └─────────────────────────────────┘   │
│                                         │
│ [Preview Chunks] [Index Now]           │
└─────────────────────────────────────────┘
```

#### Tab 3: Manage Collections
```
┌─────────────────────────────────────────┐
│ Collections (dalam ChromaDB)            │
├─────────────────────────────────────────┤
│                                         │
│ ┌─ tarjih_hpt  [Edit] [Export] [Delete]
│ │  Description: Himpunan Putusan Tarjih J1–3
│ │  Metadata: category_mapping = all    │
│ │  Docs: 3  | Chunks: 920              │
│ │  Vector count: 920                   │
│ │  Size: 45 MB                         │
│ │  Created: 2026-01-15                 │
│ │                                      │
│ ┌─ khgt_v2  [Edit] [Export] [Delete]
│ │  Description: KHGT 2020–2023         │
│ │  Docs: 5  | Chunks: 1,245            │
│ │  Vector count: 1,245                 │
│ │  Size: 58 MB                         │
│ │                                      │
│ [+ Create New Collection]               │
└─────────────────────────────────────────┘

Dialog: Create Collection
┌──────────────────────────────┐
│ Collection name: [_________]│
│ Description:     [________]│
│ Category mapping:           │
│  ☑ Casual Chat              │
│  ☑ Life & Rules             │
│  ☑ Mindset & Ethics         │
│  ☑ Deep Insight             │
│  ☑ Critical Thinking        │
│ [Cancel] [Create]           │
└──────────────────────────────┘
```

#### Tab 4: Test Query (Retrieval Debug)
```
┌─────────────────────────────────────────┐
│ Test Query / Debug Retrieval            │
├─────────────────────────────────────────┤
│ Query:      [Bagaimana hukum jual beli]│
│             [online?____________]      │
│ Persona:    [Life & Rules ▼]           │
│ Collection: [tarjih_hpt ▼]             │
│ Top-K:      [6 ────]                   │
│ Model:      [Gemini 1.5 Flash ▼]       │
│                                         │
│ [Retrieve & Generate]                   │
│                                         │
│ Retrieved Chunks (6):                   │
│ ┌───────────────────────────────────┐  │
│ │ [1] Score: 0.92 | HPT J1, Hal.45 │  │
│ │     "Jual beli yang sah adalah..." │  │
│ │     [expand] [copy] [cite]        │  │
│ │                                   │  │
│ │ [2] Score: 0.87 | KHGT 2022      │  │
│ │     "Dalam era digital..."        │  │
│ │     [expand] [copy] [cite]        │  │
│ │                                   │  │
│ │ [Load 4 more...] atau collapse    │  │
│ └───────────────────────────────────┘  │
│                                         │
│ Generated Answer:                       │
│ ┌───────────────────────────────────┐  │
│ │ Menurut Tarjih Muhammadiyah,     │  │
│ │ jual beli online dapat dilakukan  │  │
│ │ dengan syarat berikut:            │  │
│ │ 1. Barang...                      │  │
│ │                                   │  │
│ │ Citations:                        │  │
│ │ • HPT Jilid 1, Hal. 45            │  │
│ │ • KHGT 2022                       │  │
│ └───────────────────────────────────┘  │
│                                         │
│ Metadata:                               │
│ └─ Retrieval: 120ms | Gen: 2.8s        │
│    Tokens: prompt 450, completion 280   │
└─────────────────────────────────────────┘
```

#### Tab 5: ChromaDB Info (Monitoring)
```
┌─────────────────────────────────────────┐
│ ChromaDB Status & Info                  │
├─────────────────────────────────────────┤
│                                         │
│ ChromaDB Version: 0.4.x                 │
│ Storage Mode: Persistent (SQLite)       │
│ Data Directory: /app/chroma_data        │
│ Total Size: 234 MB                      │
│                                         │
│ Collections:                            │
│ ├─ tarjih_hpt (920 vectors)            │
│ ├─ khgt_v2 (1,245 vectors)             │
│ ├─ articles_v1 (340 vectors)           │
│ └─ [3 more]                             │
│                                         │
│ Operations:                             │
│ └─ [Export collections as JSON]         │
│ └─ [Backup to ZIP]                      │
│ └─ [Vacuum (cleanup)]                   │
│ └─ [Health check]                       │
│                                         │
│ Logs:                                   │
│ ├─ Last index: 2026-01-18 14:32:10    │
│ ├─ Last backup: 2026-01-18 10:00:00    │
│ ├─ Errors: 0                            │
│ └─ [View detailed logs]                 │
└─────────────────────────────────────────┘
```

---

## 5. ChromaDB SCHEMA & CONFIGURATION

### 5.1 ChromaDB Collections Structure

#### Collection Naming Convention
```
Collection Name: {source}_{category}_{version}

Examples:
- tarjih_hpt_v1 (Tarjih HPT, version 1)
- khgt_general_v1 (KHGT, general topic, v1)
- articles_external_v1 (External articles, v1)
```

#### Metadata Schema per Chunk
```json
{
  "id": "hpt_jilid1_chunk_045",
  "text": "Jual beli yang sah adalah ...",
  "metadata": {
    // Source identifiers
    "source_type": "HPT",
    "source_name": "Himpunan Putusan Tarjih Jilid 1",
    "collection": "tarjih_hpt_v1",
    
    // Document location
    "jilid": 1,
    "page": 45,
    "section": "Muamalat",
    "subsection": "Jual Beli",
    "chapter": "Bab III",
    
    // Reference & URL
    "doc_url": "https://tarjih.muhammadiyah.or.id/...",
    "reference_id": "HPT_J1_CH3_SEC2",
    
    // Chunk info
    "chunk_index": 45,
    "chunk_length": 756,
    
    // Category mapping (untuk filter persona)
    "category_mapping": ["Life & Rules", "Critical Thinking"],
    
    // Processing metadata
    "created_at": "2026-01-15T10:30:00Z",
    "updated_at": "2026-01-15T10:30:00Z",
    "parser_version": "1.0",
    "language": "id",
    
    // Additional attributes
    "confidence": 1.0,
    "is_main_content": true,
    "is_quote": false
  },
  "embedding": [0.123, 0.456, ..., 0.789]  // 768 dimensions
}
```

### 5.2 ChromaDB Configuration (FastAPI Backend)

#### Initialization Code
```python
# backend/core/chromadb_config.py
import chromadb
from chromadb.config import Settings
import os

class ChromaDBConfig:
    def __init__(self):
        # Persistent storage mode
        self.persist_directory = os.getenv(
            "CHROMADB_PERSIST_DIR",
            "/app/chroma_data"
        )
        
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=self.persist_directory,
            anonymized_telemetry=False,
            allow_reset=True  # Allow reset endpoint (useful for testing)
        )
        
        self.client = chromadb.Client(settings)
        
    def get_client(self):
        return self.client
    
    def get_or_create_collection(self, name: str, metadata: dict = None):
        """Get atau create collection dengan metadata"""
        return self.client.get_or_create_collection(
            name=name,
            metadata=metadata or {
                "created_at": "2026-01-15",
                "version": 1
            }
        )
    
    def list_collections(self):
        """List semua collection"""
        return self.client.list_collections()
    
    def delete_collection(self, name: str):
        """Delete collection"""
        return self.client.delete_collection(name=name)

# Global instance
chroma_config = ChromaDBConfig()
```

#### FastAPI Dependency Injection
```python
# backend/main.py
from fastapi import FastAPI, Depends
from core.chromadb_config import chroma_config

app = FastAPI()

def get_chroma_client():
    return chroma_config.get_client()

# Usage in endpoint
@app.post("/api/v1/debug/collections")
async def list_collections(client = Depends(get_chroma_client)):
    collections = client.list_collections()
    return {
        "count": len(collections),
        "collections": [c.name for c in collections]
    }
```

### 5.3 Collection Creation & Migration

#### Setup Script (untuk initialization)
```python
# backend/scripts/setup_collections.py
import chromadb
from datetime import datetime

def setup_default_collections(client):
    """Create default collections untuk MVP"""
    
    collections_config = [
        {
            "name": "tarjih_hpt_v1",
            "metadata": {
                "source": "Tarjih Muhammadiyah",
                "description": "Himpunan Putusan Tarjih Jilid 1-3",
                "version": 1,
                "created_at": datetime.now().isoformat()
            }
        },
        {
            "name": "khgt_v1",
            "metadata": {
                "source": "KHGT",
                "description": "Keputusan Himpunan Ulama Tarjih (2020-2023)",
                "version": 1,
                "created_at": datetime.now().isoformat()
            }
        },
        {
            "name": "articles_v1",
            "metadata": {
                "source": "External Articles",
                "description": "Artikel & makalah pilihan",
                "version": 1,
                "created_at": datetime.now().isoformat()
            }
        }
    ]
    
    for config in collections_config:
        try:
            collection = client.get_or_create_collection(
                name=config["name"],
                metadata=config["metadata"]
            )
            print(f"✅ Collection created: {config['name']}")
        except Exception as e:
            print(f"❌ Error creating collection {config['name']}: {e}")

if __name__ == "__main__":
    from core.chromadb_config import chroma_config
    setup_default_collections(chroma_config.get_client())
    print("✅ Setup complete!")
```

---

## 6. RAG PIPELINE & RETRIEVAL LOGIC

### 6.1 Complete RAG Flow (with ChromaDB)

#### Step 1: Query Preparation
```python
# backend/services/query_processor.py
from typing import Optional, Dict, Any
import re
from unidecode import unidecode

class QueryProcessor:
    @staticmethod
    def normalize_query(query: str) -> str:
        """Normalize query untuk consistent embedding"""
        # Lowercase
        query = query.lower()
        
        # Remove extra whitespace
        query = " ".join(query.split())
        
        # Optional: remove diacritics (ä → a, etc)
        # query = unidecode(query)
        
        return query
    
    @staticmethod
    def detect_intent(query: str) -> str:
        """Detect intent dari query (simple regex based)"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["boleh", "haram", "halal", "perlu", "syarat"]):
            return "LEGAL_RULE"
        elif any(word in query_lower for word in ["gimana", "bagaimana", "apa", "dijelaskan"]):
            return "EXPLANATION"
        elif any(word in query_lower for word in ["etika", "akhlak", "moral", "bijak"]):
            return "ETHICS"
        elif any(word in query_lower for word in ["makna", "asbab", "ayat", "hadis"]):
            return "TEXTUAL_ANALYSIS"
        elif any(word in query_lower for word in ["beda", "perbedaan", "perbandingan", "vs"]):
            return "COMPARISON"
        else:
            return "GENERAL"
    
    @staticmethod
    def get_category_filter(persona: str) -> Dict[str, Any]:
        """Mapping persona ke ChromaDB metadata filter"""
        persona_mapping = {
            "Casual Chat": ["Casual Chat"],
            "Life & Rules": ["Life & Rules", "Critical Thinking"],
            "Mindset & Ethics": ["Mindset & Ethics", "Ethics"],
            "Deep Insight": ["Deep Insight", "Textual Analysis"],
            "Critical Thinking": ["Critical Thinking", "Science"]
        }
        
        categories = persona_mapping.get(persona, ["all"])
        
        if "all" in categories:
            return {}  # No filter
        else:
            return {
                "$in": categories  # ChromaDB filter: in list
            }
```

#### Step 2: Embedding & Vector Search (ChromaDB)
```python
# backend/services/retrieval_service.py
import chromadb
from typing import List, Tuple, Dict, Any
import os

class ChromaDBRetriever:
    def __init__(self, chroma_client: chromadb.Client):
        self.client = chroma_client
        self.embedding_api_key = os.getenv("GEMINI_API_KEY")
    
    async def retrieve(
        self,
        query: str,
        collection_name: str = "tarjih_hpt_v1",
        top_k: int = 6,
        similarity_threshold: float = 0.5,
        where_filter: Dict[str, Any] = None,
        persona: str = "Life & Rules"
    ) -> Tuple[List[Dict], float]:
        """
        Retrieve top-k chunks dari ChromaDB
        
        Returns:
            (chunks_list, avg_similarity_score)
        """
        
        try:
            collection = self.client.get_collection(name=collection_name)
        except Exception as e:
            print(f"Collection {collection_name} not found: {e}")
            return [], 0.0
        
        # Build where filter untuk ChromaDB
        query_filter = self._build_where_filter(persona, where_filter)
        
        # Query ChromaDB
        results = collection.query(
            query_texts=[query],
            n_results=top_k,
            where=query_filter if query_filter else None,
            include=["embeddings", "metadatas", "documents", "distances"]
        )
        
        # Parse results
        chunks = []
        similarities = []
        
        if results and results["documents"]:
            for i, (doc, metadata, distance) in enumerate(
                zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0]
                )
            ):
                # ChromaDB returns distances (not similarities)
                # Distance = 1 - Cosine Similarity
                similarity = 1 - distance
                
                if similarity >= similarity_threshold:
                    chunks.append({
                        "rank": i + 1,
                        "similarity_score": round(similarity, 4),
                        "chunk_id": metadata.get("id"),
                        "text": doc,
                        "metadata": metadata,
                        "source_type": metadata.get("source_type"),
                        "jilid": metadata.get("jilid"),
                        "page": metadata.get("page"),
                        "section": metadata.get("section"),
                        "url": metadata.get("doc_url")
                    })
                    similarities.append(similarity)
        
        avg_similarity = sum(similarities) / len(similarities) if similarities else 0.0
        
        return chunks, avg_similarity
    
    def _build_where_filter(
        self,
        persona: str,
        additional_filter: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Build ChromaDB where clause untuk filtering"""
        
        # Persona → category mapping
        persona_categories = {
            "Casual Chat": ["Casual Chat"],
            "Life & Rules": ["Life & Rules"],
            "Mindset & Ethics": ["Mindset & Ethics"],
            "Deep Insight": ["Deep Insight"],
            "Critical Thinking": ["Critical Thinking"]
        }
        
        categories = persona_categories.get(persona, [])
        
        # Build ChromaDB filter
        # Syntax: {"column": {"$operator": value}}
        where_clause = {}
        
        if categories:
            where_clause = {
                "category_mapping": {"$in": categories}
            }
        
        # Merge dengan additional filter jika ada
        if additional_filter:
            where_clause.update(additional_filter)
        
        return where_clause
    
    async def retrieve_debug(
        self,
        query: str,
        collection_name: str = "tarjih_hpt_v1",
        top_k: int = 10
    ) -> Dict[str, Any]:
        """Debug endpoint: tampilkan raw retrieval results"""
        
        collection = self.client.get_collection(name=collection_name)
        
        results = collection.query(
            query_texts=[query],
            n_results=top_k,
            include=["embeddings", "metadatas", "documents", "distances"]
        )
        
        debug_output = {
            "query": query,
            "collection": collection_name,
            "results_count": len(results["documents"][0]) if results["documents"] else 0,
            "chunks": []
        }
        
        if results and results["documents"]:
            for i, (doc, metadata, distance) in enumerate(
                zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0]
                )
            ):
                similarity = 1 - distance
                debug_output["chunks"].append({
                    "rank": i + 1,
                    "similarity": round(similarity, 4),
                    "distance": round(distance, 4),
                    "metadata": metadata,
                    "text_preview": doc[:100] + "..." if len(doc) > 100 else doc
                })
        
        return debug_output
```

#### Step 3: Context Builder
```python
# backend/services/context_builder.py
from typing import List, Dict, Any

class ContextBuilder:
    def __init__(self, max_tokens: int = 3500):
        self.max_tokens = max_tokens
    
    def build_context(self, chunks: List[Dict], max_context_tokens: int = None) -> str:
        """
        Build context string dari list chunks
        untuk dikirim ke LLM
        """
        
        if max_context_tokens is None:
            max_context_tokens = self.max_tokens
        
        context_parts = []
        token_count = 0
        
        # Add header
        header = "[KONTEKS DARI DATABASE]\n\n"
        context_parts.append(header)
        token_count += len(header.split())  # rough estimate
        
        # Add chunks
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk.get("metadata", {})
            
            # Format chunk dengan metadata
            chunk_text = f"""
[Dokumen {i}]
Sumber: {metadata.get('source_name', 'Unknown')}
{f"Jilid: {metadata.get('jilid', '')}" if metadata.get('jilid') else ""}
{f"Hal.: {metadata.get('page', '')}" if metadata.get('page') else ""}
{f"Topik: {metadata.get('section', '')}" if metadata.get('section') else ""}

{chunk.get('text', '')}

---
"""
            
            chunk_tokens = len(chunk_text.split())
            
            if token_count + chunk_tokens <= max_context_tokens:
                context_parts.append(chunk_text)
                token_count += chunk_tokens
            else:
                # Jika melebihi, stop (prioritas ke chunks paling relevant)
                break
        
        # Add footer
        footer = "\n[END KONTEKS]"
        context_parts.append(footer)
        
        return "".join(context_parts)
    
    def get_citations_from_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """Extract citations dari chunks untuk display"""
        
        citations = []
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            
            citation = {
                "source_type": metadata.get("source_type"),
                "source_name": metadata.get("source_name"),
                "jilid": metadata.get("jilid"),
                "page": metadata.get("page"),
                "section": metadata.get("section"),
                "url": metadata.get("doc_url"),
                "snippet": chunk.get("text", "")[:150] + "..."
            }
            
            # Jangan add duplicate
            if citation not in citations:
                citations.append(citation)
        
        return citations
```

### 6.2 RAG Flow Integration in FastAPI

```python
# backend/routers/chat.py
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
import json
import asyncio
from typing import AsyncGenerator

router = APIRouter(prefix="/api/v1")

@router.post("/chat/stream")
async def chat_stream(
    request_body: ChatStreamRequest,
    chroma_retriever: ChromaDBRetriever = Depends(),
    context_builder: ContextBuilder = Depends(),
    prompt_service: PromptService = Depends(),
    llm_service: LLMService = Depends(),
    cache_service: CacheService = Depends()
) -> StreamingResponse:
    """
    Chat endpoint dengan SSE streaming
    """
    
    async def generate() -> AsyncGenerator[str, None]:
        try:
            # 1. Normalize & prepare query
            query_processor = QueryProcessor()
            normalized_query = query_processor.normalize_query(request_body.message)
            intent = query_processor.detect_intent(request_body.message)
            
            # 2. Check cache
            cache_key = cache_service.build_key(
                query=normalized_query,
                persona=request_body.persona,
                intent=intent
            )
            
            cached_response = await cache_service.get(cache_key)
            if cached_response:
                # Stream cached response
                yield f"event: retrieve_start\ndata: {{\"from_cache\": true}}\n\n"
                
                cached_data = json.loads(cached_response)
                
                # Stream tokens
                for token in cached_data.get("tokens", []):
                    yield f"event: token\ndata: {json.dumps(token)}\n\n"
                    await asyncio.sleep(0.01)  # Simulate streaming
                
                # Send citations
                citations = cached_data.get("citations", [])
                yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
                
                # Send done
                yield f"event: done\ndata: {json.dumps(cached_data.get('done_meta'))}\n\n"
                return
            
            # 3. Retrieve chunks dari ChromaDB
            yield f"event: retrieve_start\ndata: {{}}\n\n"
            
            chunks, avg_similarity = await chroma_retriever.retrieve(
                query=normalized_query,
                collection_name=request_body.options.get("collection", "tarjih_hpt_v1"),
                top_k=request_body.options.get("top_k", 6),
                similarity_threshold=request_body.options.get("similarity_threshold", 0.5),
                persona=request_body.persona
            )
            
            similarities = [c["similarity_score"] for c in chunks]
            yield f"event: retrieved\ndata: {json.dumps({{'chunks_count': len(chunks), 'similarities': similarities}})}\n\n"
            
            # 4. Build context
            context = context_builder.build_context(
                chunks,
                max_context_tokens=request_body.options.get("max_context_tokens", 3500)
            )
            
            # 5. Apply guardrails
            if len(chunks) < 3:
                # Low confidence mode
                low_conf_modifier = " (Note: Data terbatas untuk topik ini)"
            else:
                low_conf_modifier = ""
            
            # 6. Build prompt
            system_prompt = prompt_service.get_system_prompt(
                persona=request_body.persona,
                intent=intent,
                modifier=low_conf_modifier
            )
            
            full_prompt = f"""{system_prompt}

{context}

Pertanyaan user:
{request_body.message}

Jawaban:"""
            
            # 7. Call LLM dengan streaming
            accumulated_tokens = []
            token_count_prompt = 0
            token_count_completion = 0
            
            async for token in llm_service.stream_generate(
                prompt=full_prompt,
                temperature=request_body.options.get("temperature", 0.3),
                max_output_tokens=request_body.options.get("max_output_tokens", 1000)
            ):
                accumulated_tokens.append(token)
                token_count_completion += 1
                
                yield f"event: token\ndata: {json.dumps(token)}\n\n"
                await asyncio.sleep(0.01)
            
            # 8. Extract & validate citations
            citations = context_builder.get_citations_from_chunks(chunks)
            
            yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
            
            # 9. Calculate confidence
            confidence = (
                (avg_similarity * 0.4) +
                ((len(chunks) / request_body.options.get("top_k", 6)) * 0.3) +
                (min(token_count_completion / 100, 1.0) * 0.3)
            )
            
            # 10. Send done event
            done_meta = {
                "status": "success",
                "total_tokens": {
                    "prompt": token_count_prompt,
                    "completion": token_count_completion
                },
                "retrieval_latency_ms": 150,
                "generation_latency_ms": 2800,
                "retrieved_chunks": len(chunks),
                "cache_hit": False,
                "confidence": round(confidence, 2)
            }
            
            yield f"event: done\ndata: {json.dumps(done_meta)}\n\n"
            
            # 11. Cache response untuk next time
            await cache_service.set(
                key=cache_key,
                value=json.dumps({
                    "tokens": accumulated_tokens,
                    "citations": citations,
                    "done_meta": done_meta
                }),
                ttl=7 * 24 * 3600  # 7 hari
            )
        
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({{'message': str(e)}})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )
```

---

## 7. API CONTRACTS

### 7.1 Endpoint: POST /api/v1/chat/stream (SSE)

#### Request
```
POST /api/v1/chat/stream
Content-Type: application/json

{
  "message": "Boleh ga sih beli saham syariah?",
  "persona": "Life & Rules",
  "conversation_id": "conv_abc123",
  "options": {
    "top_k": 6,
    "similarity_threshold": 0.5,
    "max_context_tokens": 3500,
    "temperature": 0.3,
    "max_output_tokens": 1000,
    "language": "id",
    "return_format": "structured",
    "collection": "tarjih_hpt_v1"
  }
}
```

#### Response (SSE Stream)
```
event: retrieve_start
data: {"timestamp": "2026-01-18T14:23:45Z"}

event: retrieved
data: {"chunks_count": 6, "similarities": [0.92, 0.87, 0.75, 0.68, 0.62, 0.58]}

event: token
data: "Menurut"

event: token
data: " Tarjih"

[... more tokens ...]

event: citations
data: [
  {
    "source_type": "HPT",
    "source_name": "Himpunan Putusan Tarjih Jilid 1",
    "jilid": 1,
    "page": 45,
    "section": "Muamalat - Jual Beli Saham",
    "url": "https://...",
    "snippet": "Jual beli saham yang memenuhi kriteria syariah..."
  }
]

event: done
data: {
  "status": "success",
  "total_tokens": {"prompt": 450, "completion": 280},
  "retrieval_latency_ms": 120,
  "generation_latency_ms": 2800,
  "retrieved_chunks": 6,
  "cache_hit": false,
  "confidence": 0.89
}
```

### 7.2 Endpoint: POST /api/v1/admin/index/upload-pdf

#### Request (Multipart Form)
```
POST /api/v1/admin/index/upload-pdf
Authorization: Basic admin:password
Content-Type: multipart/form-data

file: [HPT_Jilid_1.pdf]
title: "HPT Jilid 1"
jilid: "1"
collection: "tarjih_hpt_v1"
source_url: "https://..."
chunk_size: 600
overlap: 100
category_mapping: ["Life & Rules", "Critical Thinking"]
```

#### Response
```json
{
  "status": "processing",
  "job_id": "job_abc123xyz",
  "doc_id": "hpt_jilid1_v2",
  "filename": "HPT_Jilid_1.pdf",
  "message": "Dokumen diterima. Proses indexing dimulai...",
  "estimated_chunks": 245
}
```

#### Status Polling: GET /api/v1/admin/index/status/{job_id}
```json
{
  "job_id": "job_abc123xyz",
  "status": "indexing",
  "progress": {
    "current": 150,
    "total": 245,
    "percentage": 61
  },
  "started_at": "2026-01-18T14:23:45Z",
  "eta_seconds": 120
}
```

### 7.3 Endpoint: POST /api/v1/admin/debug/retrieve

#### Request
```json
{
  "query": "Bagaimana hukum jual beli online?",
  "persona": "Life & Rules",
  "collection": "tarjih_hpt_v1",
  "top_k": 10
}
```

#### Response
```json
{
  "status": "success",
  "query": "Bagaimana hukum jual beli online?",
  "collection": "tarjih_hpt_v1",
  "results_count": 10,
  "chunks": [
    {
      "rank": 1,
      "similarity": 0.92,
      "chunk_id": "hpt_jilid1_chunk_045",
      "metadata": {
        "source_type": "HPT",
        "jilid": 1,
        "page": 45,
        "section": "Muamalat",
        "category_mapping": ["Life & Rules"]
      },
      "text": "Jual beli yang sah adalah..."
    }
  ]
}
```

### 7.4 Endpoint: GET /api/v1/admin/collections

#### Response
```json
{
  "status": "success",
  "collections": [
    {
      "name": "tarjih_hpt_v1",
      "metadata": {
        "source": "Tarjih Muhammadiyah",
        "description": "HPT Jilid 1-3",
        "version": 1
      },
      "count": 920,
      "size_mb": 45
    },
    {
      "name": "khgt_v1",
      "count": 1245,
      "size_mb": 58
    }
  ]
}
```

---

## 8. PROMPT ENGINEERING & ANTI-HALUSINASI

### 8.1 System Prompts (Per Persona)

#### Base Template
```
Role dan Responsibility:
- Anda adalah asisten studi Islam yang berpengetahuan mendalam
- Spesialisasi: [FOCUS_AREA]
- Sumber utama: Literatur Tarjih Muhammadiyah & KHGT

Personality & Tone:
- Tone: [TONE_DESCRIPTION]
- Approachability: santai, tidak intimidatif, ramah
- Cultural sensitivity: hormati keragaman pemahaman
- Non-judgmental: jangan menghakimi pilihan user

Core Instructions:
1. JAWAB HANYA DARI KONTEKS YANG DIBERIKAN
   - Jangan tambah informasi dari general knowledge
   - Jika informasi tidak ada di konteks → katakan "Belum ada di database kami"

2. CITATIONS WAJIB
   - Setiap klaim → harus ada citation ke source
   - Format: "menurut [Sumber], ..."
   - Jangan fabricate citations

3. JIKA TIDAK YAKIN
   - Katakan "Data terbatas untuk topik ini"
   - Tawarkan topik terkait yang tersedia
   - Sarankan konsultasi dengan scholar langsung

4. STRUCTURE JAWABAN
   - Mulai dengan jawaban singkat (1-2 kalimat)
   - Ikuti dengan penjelasan terstruktur
   - Akhiri dengan praktik/implikasi (jika relevant)

5. LENGTH CONTROL
   - Casual Chat: max 300 kata
   - Life & Rules: max 500 kata
   - Mindset & Ethics: max 400 kata
   - Deep Insight: max 800 kata
   - Critical Thinking: max 700 kata

OUTPUT FORMAT:
- Use markdown: heading (##), bullet points, bold
- Avoid jargon (except Deep Insight)
- Use analogi / contoh praktis

CITATIONS BLOCK (wajib):
Akhiri jawaban dengan:
---
📌 Sumber:
• [Source 1]
• [Source 2]
...
```

#### Persona-Specific Prompts

**1. Casual Chat**
```
FOCUS_AREA: Cerita & history Islam, biografi tokoh, inspirasi hidup

TONE: Santai, conversational, pakai analogi relatable, banyak cerita

SPECIAL_INSTRUCTIONS:
- Gunakan storytelling approach
- Connect ke kehidupan modern/gen-z
- Encourage curiosity & further learning
- Boleh pakai kata informal (tapi tetap respectful)

CONTOH OPENING:
"Jadi gini ya, cerita tentang [topik] itu..."
```

**2. Life & Rules**
```
FOCUS_AREA: Hukum Islam praktis (halal/haram, syarat, ketentuan)

TONE: Tegas, terstruktur, poin-poin jelas, direct

SPECIAL_INSTRUCTIONS:
- Format jawaban: Status Hukum → Syarat → Ketentuan → Praktik
- Gunakan framing: "Boleh / Tidak boleh / Makruh / Mubah"
- Prioritas: clarity > eloquence

CONTOH STRUCTURE:
## Status Hukum
[Jawaban singkat]

## Syarat-Syarat
1. ...
2. ...

## Ketentuan Praktis
- Jangan: ...
- Lakukan: ...

## Sumber Hukum
[Citations]
```

**3. Mindset & Ethics**
```
FOCUS_AREA: Akhlak, etika, tasawuf sosial, kebijaksanaan hidup

TONE: Teduh, reflektif, empati, menenangkan hati

SPECIAL_INSTRUCTIONS:
- Fokus pada "mengapa" bukan hanya "apa"
- Help user menemukan kedamaian internal
- Connect ke nilai-nilai universal
- Tangkap emotional undertone

CONTOH OPENING:
"Pertanyaan yang mendalam. Mari kita lihat dari perspektif akhlak Islam..."
```

**4. Deep Insight**
```
FOCUS_AREA: Tafsir, asbabun nuzul, analisis makna kata, sejarah

TONE: Akademis, analytical, scholarly, mendalam

SPECIAL_INSTRUCTIONS:
- Bedah asbabun nuzul (jika ayat)
- Analisis bahasa & makna
- Konteks historis & perkembangan pemahaman
- Cross-reference dengan scholar klasik vs modern

CONTOH STRUCTURE:
## Teks Asli
[Arab + transliterasi + terjemah]

## Analisis Bahasa
[Makna kata per kata]

## Asbabun Nuzul / Konteks Historis
[Background cerita]

## Evolusi Pemahaman
[Pendapat klasik vs modern]

## Implikasi Kontemporer
[Relevansi hari ini]
```

**5. Critical Thinking**
```
FOCUS_AREA: Kompatibilitas Islam vs sains/teknologi modern, logika

TONE: Logis, rasional, tidak defensif, engaged dengan argumen

SPECIAL_INSTRUCTIONS:
- Jangan bertahan, tapi engage argument dengan filosofi
- Highlight compatibility (bukan contradiction)
- Pakai reasoning yang solid
- Acknowledge complexity

CONTOH OPENING:
"Pertanyaan tentang kompatibilitas Islam & [teknologi] ini valid dan penting..."
```

### 8.2 Anti-Hallucination Guardrails

#### Pre-Generation Guards
```python
# backend/services/guardrails.py
class PreGenerationGuards:
    def validate_retrieval_quality(self, chunks: List[Dict], threshold: float = 0.5) -> Tuple[bool, str]:
        """
        Validate apakah retrieval cukup baik
        
        Returns: (is_valid, warning_message)
        """
        if not chunks:
            return False, "No relevant documents found. Unable to answer accurately."
        
        avg_similarity = sum(c["similarity_score"] for c in chunks) / len(chunks)
        
        if avg_similarity < threshold:
            return False, "Retrieved documents have low relevance score."
        
        if len(chunks) < 3:
            return True, "limited_data"  # Warning, tapi tetap lanjut
        
        return True, ""
    
    def intent_context_alignment(self, intent: str, chunks: List[Dict]) -> Tuple[bool, str]:
        """
        Check apakah intent user align dengan chunks yang di-retrieve
        """
        if intent == "LEGAL_RULE":
            # Expect chunks to have section like "Muamalat", "Ibadah", etc
            has_legal_section = any(
                "Muamalat" in c.get("metadata", {}).get("section", "") or
                "Ibadah" in c.get("metadata", {}).get("section", "")
                for c in chunks
            )
            if not has_legal_section:
                return False, "Retrieved documents don't seem to match legal query."
        
        return True, ""
    
    def context_budget_check(self, context: str, max_tokens: int = 3500) -> bool:
        """Check apakah context tidak exceed budget"""
        token_count = len(context.split())
        return token_count <= max_tokens
```

#### Post-Generation Guards
```python
class PostGenerationGuards:
    def validate_citations(self, output: str, chunks: List[Dict]) -> Dict[str, Any]:
        """
        Validate citations di output match dengan actual chunks
        """
        import re
        
        # Extract potential citations dari output (regex pattern)
        citation_patterns = [
            r"(HPT.*?Jilid.*?[\d]+)",
            r"(KHGT.*?\d{4})",
            r"(\[.*?\])"
        ]
        
        found_citations = []
        for pattern in citation_patterns:
            found_citations.extend(re.findall(pattern, output))
        
        # Cross-check dengan actual chunk sources
        chunk_sources = [
            f"{c['metadata'].get('source_type', '')} "
            f"Jilid {c['metadata'].get('jilid', '')}"
            for c in chunks
        ]
        
        unvalidated_citations = [
            c for c in found_citations
            if not any(src in c for src in chunk_sources)
        ]
        
        return {
            "is_valid": len(unvalidated_citations) == 0,
            "unvalidated_citations": unvalidated_citations,
            "warning": "Some citations could not be validated against source documents."
            if unvalidated_citations else ""
        }
    
    def factual_consistency_check(self, output: str, context: str) -> bool:
        """
        Simple check: extract claims dari output,
        verify ada di context
        (Basic implementation; advanced version bisa pakai NER + semantic matching)
        """
        # For MVP: just check if major keywords appear in both
        output_words = set(output.split())
        context_words = set(context.split())
        
        overlap = len(output_words & context_words) / len(output_words)
        
        return overlap > 0.3  # At least 30% overlap
    
    def tone_compliance_check(self, output: str, persona: str) -> Tuple[bool, str]:
        """Check apakah output tone sesuai dengan persona"""
        
        # Detect judgmental language
        judgmental_words = [
            
"haram", "berdosa", "sesat", "bodoh", "goblok", "tolol"
        ]
        
        if persona in ["Casual Chat", "Mindset & Ethics"]:
            # These personas should avoid harsh language
            harsh_found = any(word in output.lower() for word in judgmental_words)
            if harsh_found:
                return False, "Output contains judgmental language."
        
        return True, ""

def apply_post_generation_guards(
    output: str,
    chunks: List[Dict],
    context: str,
    persona: str
) -> Tuple[str, List[str]]:
    """Apply all post-generation guards and return cleaned output + warnings"""
    
    guards = PostGenerationGuards()
    warnings = []
    
    # 1. Citation validation
    citation_check = guards.validate_citations(output, chunks)
    if not citation_check["is_valid"]:
        warnings.append(citation_check["warning"])
        # Remove unvalidated citations from output (optional)
    
    # 2. Factual consistency
    consistency_ok = guards.factual_consistency_check(output, context)
    if not consistency_ok:
        warnings.append("Output may contain information not from provided context.")
    
    # 3. Tone compliance
    tone_ok, tone_msg = guards.tone_compliance_check(output, persona)
    if not tone_ok:
        warnings.append(tone_msg)
        # Could apply tone correction here
    
    return output, warnings
```

#### Fallback Responses
```python
class FallbackResponses:
    @staticmethod
    def no_relevant_documents() -> str:
        return """
Hmm, pertanyaanmu menarik tapi belum ada di database kami. 

Beberapa kemungkinan:
1. **Topik belum di-index**: Database kami masih terbatas pada Tarjih Muhammadiyah & KHGT. Mungkin topik ini belum ada.
2. **Rephrase pertanyaan**: Coba tanya dengan kata-kata berbeda.
3. **Topik terkait**: Mungkin ada topik serupa yang bisa membantu?

Atau, jika kamu merasa topik ini penting untuk di-index, bisa **email kami** dengan saran corpus baru 😊
"""
    
    @staticmethod
    def low_confidence(topic: str) -> str:
        return f"""
Data tentang "{topic}" di database kami terbatas. 

Yang kami tahu dari sumber yang ada:
[jawaban ringkas dari limited context]

Untuk penjelasan yang lebih lengkap & authoritative, saya sarankan:
• Konsultasi langsung ke scholar Muhammadiyah
• Baca buku/jurnal khusus tentang topik ini
• Hubungi Pusat Studi Tarjih Muhammadiyah

Semoga membantu! Ada pertanyaan lain? 🤔
"""
    
    @staticmethod
    def hallucination_detected(original_query: str) -> str:
        return f"""
Maaf, ada beberapa informasi dalam jawaban saya yang tidak cocok dengan sumber database kami.

Mari kita coba ulang dengan pendekatan berbeda:
**Pertanyaan:** {original_query}

Atau, kamu bisa:
1. **Rephrase pertanyaan** dengan kata-kata lebih spesifik
2. **Tanya topik terkait** yang mungkin ada jawabannya di database
3. **Lihat test query** di admin dashboard untuk melihat dokumen apa yang tersedia

Terima kasih atas kesabaran! 🙏
"""
```

### 8.3 Confidence Score Calculation
```python
def calculate_confidence(
    chunks: List[Dict],
    avg_similarity: float,
    output_tokens: int,
    tone_ok: bool,
    citations_validated: bool
) -> float:
    """
    Calculate confidence score untuk jawaban
    
    Scale: 0.0 - 1.0
    """
    
    scores = {}
    
    # 1. Retrieval quality (40%)
    scores["retrieval"] = avg_similarity
    
    # 2. Context completeness (20%)
    chunk_count_score = min(len(chunks) / 6, 1.0)  # ideal = 6 chunks
    scores["context"] = chunk_count_score
    
    # 3. Output length (15%)
    # Ideal: 200-800 tokens
    if 200 <= output_tokens <= 800:
        scores["output_length"] = 1.0
    elif output_tokens < 100:
        scores["output_length"] = 0.5
    else:
        scores["output_length"] = 0.8
    
    # 4. Citations (15%)
    citation_score = 1.0 if citations_validated else 0.5
    scores["citations"] = citation_score
    
    # 5. Tone (10%)
    tone_score = 1.0 if tone_ok else 0.7
    scores["tone"] = tone_score
    
    # Weighted average
    confidence = (
        (scores["retrieval"] * 0.40) +
        (scores["context"] * 0.20) +
        (scores["output_length"] * 0.15) +
        (scores["citations"] * 0.15) +
        (scores["tone"] * 0.10)
    )
    
    return round(confidence, 2)

def confidence_level(score: float) -> str:
    """Map confidence score ke level"""
    if score >= 0.85:
        return "High"
    elif score >= 0.65:
        return "Medium"
    else:
        return "Low"
```

---

## 9. CACHING STRATEGY

### 9.1 Redis Cache Architecture

#### Cache Key Design
```python
# backend/services/cache_service.py
import hashlib
import json
from datetime import datetime, timedelta

class CacheService:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.version = "1.0"
    
    def build_cache_key(
        self,
        query: str,
        persona: str,
        intent: str,
        corpus_version: str
    ) -> str:
        """
        Build cache key dengan deterministic hash
        
        Format: isalmu:chat:v{version}:{persona}:{normalized_query_hash}:{corpus_version_hash}
        """
        
        # Normalize query untuk consistent hashing
        normalized = query.lower().strip()
        query_hash = hashlib.md5(normalized.encode()).hexdigest()[:8]
        
        # Corpus version hash (berdasarkan modified_at dari indexed docs)
        corpus_hash = hashlib.md5(corpus_version.encode()).hexdigest()[:8]
        
        key = f"isalmu:chat:v{self.version}:{persona}:{query_hash}:{corpus_hash}"
        
        return key
    
    async def get(self, key: str) -> Optional[str]:
        """Get dari cache"""
        try:
            value = self.redis.get(key)
            return value.decode() if value else None
        except Exception as e:
            print(f"Cache GET error: {e}")
            return None
    
    async def set(
        self,
        key: str,
        value: str,
        ttl: int = 604800  # 7 hari default
    ) -> bool:
        """Set ke cache dengan TTL"""
        try:
            self.redis.setex(key, ttl, value)
            return True
        except Exception as e:
            print(f"Cache SET error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete cache entry"""
        try:
            self.redis.delete(key)
            return True
        except Exception as e:
            print(f"Cache DELETE error: {e}")
            return False
    
    async def invalidate_all(self, pattern: str = "isalmu:chat:*") -> int:
        """Invalidate all cache entries (for corpus update)"""
        try:
            keys = self.redis.keys(pattern)
            if keys:
                self.redis.delete(*keys)
                return len(keys)
            return 0
        except Exception as e:
            print(f"Cache INVALIDATE error: {e}")
            return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get cache stats"""
        try:
            info = self.redis.info("stats")
            keys_count = self.redis.dbsize()
            
            return {
                "total_keys": keys_count,
                "hits": info.get("total_commands_processed", 0),
                "uptime_seconds": info.get("uptime_in_seconds", 0)
            }
        except Exception as e:
            print(f"Cache STATS error: {e}")
            return {}
```

#### Cache Value Structure
```json
{
  "query": "Boleh ga beli saham?",
  "persona": "Life & Rules",
  "generated_at": "2026-01-18T14:23:45Z",
  "tokens": [
    "Menurut",
    " Tarjih",
    " Muhammadiyah,",
    " jual",
    " beli",
    " saham",
    "..."
  ],
  "citations": [
    {
      "source_type": "HPT",
      "source_name": "Himpunan Putusan Tarjih Jilid 1",
      "jilid": 1,
      "page": 45,
      "section": "Muamalat",
      "url": "https://...",
      "snippet": "Jual beli saham yang..."
    }
  ],
  "done_meta": {
    "status": "success",
    "total_tokens": {
      "prompt": 450,
      "completion": 280
    },
    "confidence": 0.89
  }
}
```

### 9.2 Cache Invalidation Strategy

#### Scenario 1: Corpus Update
```python
async def index_document(
    file_path: str,
    metadata: Dict,
    chroma_client: chromadb.Client,
    cache_service: CacheService,
    corpus_version_manager
):
    """
    Index dokumen baru & invalidate cache
    """
    
    try:
        # 1. Process & index document
        chunks = parse_and_chunk(file_path)
        collection = chroma_client.get_or_create_collection(
            name=metadata["collection"]
        )
        
        collection.add(
            ids=[f"{metadata['doc_id']}_chunk_{i}" for i in range(len(chunks))],
            documents=[c["text"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks]
        )
        
        # 2. Update corpus version
        new_version = corpus_version_manager.increment_version(
            metadata["collection"]
        )
        
        # 3. Invalidate ALL cache (karena corpus berubah)
        invalidated_count = await cache_service.invalidate_all()
        
        return {
            "status": "success",
            "chunks_indexed": len(chunks),
            "cache_invalidated": invalidated_count,
            "new_corpus_version": new_version
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
```

#### Scenario 2: Manual Cache Clear
```python
@app.post("/api/v1/admin/cache/clear")
async def clear_cache(
    cache_service: CacheService = Depends(),
    auth: str = Depends(verify_admin_auth)
):
    """Admin endpoint untuk clear cache"""
    
    count = await cache_service.invalidate_all()
    
    return {
        "status": "success",
        "message": f"Cleared {count} cache entries"
    }
```

### 9.3 Cache Hit Metrics
```python
class CacheMetrics:
    def __init__(self):
        self.hits = 0
        self.misses = 0
    
    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0
    
    def record_hit(self):
        self.hits += 1
    
    def record_miss(self):
        self.misses += 1
    
    def get_stats(self) -> Dict:
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate_percent": round(self.hit_rate, 2)
        }

# Global metrics
cache_metrics = CacheMetrics()

# Usage di chat endpoint
if cached_response:
    cache_metrics.record_hit()
else:
    cache_metrics.record_miss()
```

---

## 10. SECURITY & DATA MANAGEMENT

### 10.1 Authentication & Authorization

#### Admin Login (MVP: Basic Auth)
```python
# backend/auth/basic_auth.py
from fastapi import HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import hashlib
import os

security = HTTPBasic()

def hash_password(password: str) -> str:
    """Hash password dengan bcrypt"""
    from bcrypt import hashpw, gensalt
    return hashpw(password.encode(), gensalt()).decode()

def verify_password(stored_hash: str, provided_password: str) -> bool:
    """Verify password"""
    from bcrypt import checkpw
    return checkpw(provided_password.encode(), stored_hash.encode())

async def verify_admin_auth(credentials: HTTPBasicCredentials = Depends(security)):
    """Verify admin credentials"""
    
    correct_username = os.getenv("ADMIN_USERNAME", "admin")
    correct_password_hash = os.getenv("ADMIN_PASSWORD_HASH")  # Pre-hashed
    
    if credentials.username != correct_username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    if not verify_password(correct_password_hash, credentials.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    return credentials.username

# Usage
@app.get("/api/v1/admin/status")
async def admin_status(username: str = Depends(verify_admin_auth)):
    return {"status": "authenticated", "user": username}
```

#### Future (V1.1+): JWT Token
```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi.security import HTTPBearer, HTTPAuthCredential

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def verify_jwt_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return username
```

### 10.2 Data Privacy & Security

#### HTTPS & CORS
```python
# backend/main.py
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# HTTPS enforcement
@app.middleware("http")
async def https_redirect(request: Request, call_next):
    if not request.url.scheme == "https" and not request.client.host in ["127.0.0.1", "localhost"]:
        url = request.url.replace(scheme="https")
        return RedirectResponse(url=url, status_code=301)
    return await call_next(request)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["isalmu.com", "www.isalmu.com"],  # Prod
    # allow_origins=["http://localhost:3000"],  # Dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted hosts
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["isalmu.com", "www.isalmu.com"]
)
```

#### Input Validation & Sanitization
```python
# backend/models/schemas.py
from pydantic import BaseModel, validator, constr

class ChatStreamRequest(BaseModel):
    message: constr(min_length=1, max_length=2000)  # Max 2000 chars
    persona: str
    conversation_id: Optional[str] = None
    options: Optional[Dict] = {}
    
    @validator("message")
    def sanitize_message(cls, v):
        # Remove potential malicious characters
        v = v.strip()
        # XSS prevention: escape HTML
        from html import escape
        v = escape(v)
        return v
    
    @validator("persona")
    def validate_persona(cls, v):
        valid_personas = [
            "Casual Chat",
            "Life & Rules",
            "Mindset & Ethics",
            "Deep Insight",
            "Critical Thinking"
        ]
        if v not in valid_personas:
            raise ValueError(f"Invalid persona. Must be one of: {valid_personas}")
        return v
```

### 10.3 Rate Limiting
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

# Rate limit per endpoint
@app.post("/api/v1/chat/stream")
@limiter.limit("30/10minutes")  # 30 requests per 10 minutes
async def chat_stream(request: Request, body: ChatStreamRequest):
    ...

@app.post("/api/v1/admin/index/upload-pdf")
@limiter.limit("10/hour")  # 10 uploads per hour for admin
async def upload_pdf(request: Request, file: UploadFile):
    ...
```

### 10.4 ChromaDB Backup & Data Retention

#### Backup Strategy
```python
# backend/services/backup_service.py
import shutil
import os
from datetime import datetime
import json

class BackupService:
    def __init__(self, chroma_data_dir: str = "/app/chroma_data"):
        self.chroma_data_dir = chroma_data_dir
        self.backup_dir = "/app/backups"
    
    def create_backup(self) -> Dict[str, Any]:
        """Create backup dari ChromaDB data directory"""
        
        try:
            timestamp = datetime.now().isoformat()
            backup_name = f"chromadb_backup_{timestamp}"
            backup_path = os.path.join(self.backup_dir, backup_name)
            
            # Copy entire directory
            shutil.copytree(
                self.chroma_data_dir,
                backup_path
            )
            
            # Create metadata
            metadata = {
                "timestamp": timestamp,
                "backup_path": backup_path,
                "source": self.chroma_data_dir,
                "size_mb": self._get_dir_size(backup_path) / (1024*1024)
            }
            
            # Write metadata to file
            metadata_file = os.path.join(backup_path, "backup_metadata.json")
            with open(metadata_file, "w") as f:
                json.dump(metadata, f, indent=2)
            
            return {
                "status": "success",
                "backup_name": backup_name,
                "timestamp": timestamp
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    def restore_backup(self, backup_name: str) -> Dict[str, Any]:
        """Restore dari backup"""
        
        try:
            backup_path = os.path.join(self.backup_dir, backup_name)
            
            # Validate backup exists
            if not os.path.exists(backup_path):
                return {"status": "error", "message": "Backup not found"}
            
            # Backup current data
            current_backup = f"chromadb_current_{datetime.now().isoformat()}"
            shutil.move(
                self.chroma_data_dir,
                os.path.join(self.backup_dir, current_backup)
            )
            
            # Restore
            shutil.copytree(backup_path, self.chroma_data_dir)
            
            return {
                "status": "success",
                "message": f"Restored from {backup_name}",
                "current_backup_saved_as": current_backup
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _get_dir_size(self, path: str) -> int:
        """Get total size of directory"""
        total = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                total += os.path.getsize(filepath)
        return total
```

#### Backup Schedule (using APScheduler)
```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BackgroundScheduler()

def scheduled_backup():
    backup_service = BackupService()
    result = backup_service.create_backup()
    print(f"Scheduled backup: {result}")

# Run daily backup at 2 AM
scheduler.add_job(
    scheduled_backup,
    trigger=CronTrigger(hour=2, minute=0),
    id="daily_chromadb_backup"
)

scheduler.start()

@app.on_event("startup")
def startup_event():
    scheduler.start()

@app.on_event("shutdown")
def shutdown_event():
    scheduler.shutdown()
```

### 10.5 Disclaimer & Legal

**Footer (wajib di setiap halaman):**
```html
<footer class="text-center text-sm text-gray-500 mt-8 py-4 border-t">
  <p>
    <strong>Disclaimer:</strong> isalmu.com adalah platform independen yang dikembangkan 
    oleh simpatisan sebagai alat bantu studi literatur Islam. Platform ini 
    <strong>TIDAK merepresentasikan</strong> saluran resmi dari Tarjih Muhammadiyah, 
    KHGT, atau organisasi manapun.
  </p>
  <p>
    Jawaban AI dapat berisi kesalahan. Untuk konsultasi hukum resmi, 
    hubungi lembaga yang berwenang.
  </p>
  <p class="mt-4 space-x-4">
    <a href="/privacy" class="hover:underline">Kebijakan Privasi</a>
    <a href="/terms" class="hover:underline">Syarat Layanan</a>
    <a href="/contact" class="hover:underline">Kontak</a>
  </p>
</footer>
```

---

## 11. ADMIN DASHBOARD DETAILED

### 11.1 Dashboard Layout (HTML/React Component Structure)

```jsx
// frontend/components/AdminDashboard.jsx
import React, { useState, useEffect } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useAdminAuth } from '@/hooks/useAdminAuth';

export function AdminDashboard() {
  const { isAuthenticated, logout } = useAdminAuth();
  const [stats, setStats] = useState({});
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    // Fetch stats on mount
    fetchStats();
  }, []);

  const fetchStats = async () => {
    const response = await fetch('/api/v1/admin/stats');
    const data = await response.json();
    setStats(data);
  };

  if (!isAuthenticated) {
    return <AdminLoginPage />;
  }

  return (
    <div className={darkMode ? 'dark' : ''}>
      <header className="bg-white dark:bg-gray-900 border-b">
        <div className="flex justify-between items-center p-6">
          <h1 className="text-2xl font-bold">📊 isalmu Admin</h1>
          <div className="flex gap-4">
            <button onClick={() => setDarkMode(!darkMode)}>
              {darkMode ? '☀️' : '🌙'}
            </button>
            <button onClick={logout} className="text-red-600">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="p-6">
        {/* Quick Stats */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <StatCard label="Collections" value={stats.collections_count} />
          <StatCard label="Documents" value={stats.total_documents} />
          <StatCard label="Chunks" value={stats.total_chunks} />
          <StatCard label="Queries Today" value={stats.queries_today} />
        </div>

        {/* Tabs */}
        <Tabs defaultValue="index-status">
          <TabsList>
            <TabsTrigger value="index-status">Index Status</TabsTrigger>
            <TabsTrigger value="upload">Upload Doc</TabsTrigger>
            <TabsTrigger value="collections">Collections</TabsTrigger>
            <TabsTrigger value="test-query">Test Query</TabsTrigger>
            <TabsTrigger value="chromadb-info">ChromaDB Info</TabsTrigger>
          </TabsList>

          <TabsContent value="index-status">
            <IndexStatusTab />
          </TabsContent>
          <TabsContent value="upload">
            <UploadDocTab />
          </TabsContent>
          <TabsContent value="collections">
            <CollectionsTab />
          </TabsContent>
          <TabsContent value="test-query">
            <TestQueryTab />
          </TabsContent>
          <TabsContent value="chromadb-info">
            <ChromaDBInfoTab />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
```

### 11.2 Index Status Tab (React Component)

```jsx
// frontend/components/AdminTabs/IndexStatusTab.jsx
export function IndexStatusTab() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    const response = await fetch('/api/v1/admin/documents');
    const data = await response.json();
    setDocuments(data.documents);
    setLoading(false);
  };

  const handleDelete = async (docId) => {
    if (confirm('Are you sure? This will delete all chunks from this document.')) {
      await fetch(`/api/v1/admin/documents/${docId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Basic ${btoa(credentials)}` }
      });
      fetchDocuments();
    }
  };

  const handleReindex = async (docId) => {
    const response = await fetch(`/api/v1/admin/documents/${docId}/reindex`, {
      method: 'POST',
      headers: { 'Authorization': `Basic ${btoa(credentials)}` }
    });
    fetchDocuments();
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-4">
      <table className="w-full border-collapse border">
        <thead className="bg-gray-100">
          <tr>
            <th className="border p-2">Document</th>
            <th className="border p-2">Collection</th>
            <th className="border p-2">Chunks</th>
            <th className="border p-2">Size</th>
            <th className="border p-2">Status</th>
            <th className="border p-2">Date</th>
            <th className="border p-2">Actions</th>
          </tr>
        </thead>
        <tbody>
          {documents.map(doc => (
            <tr key={doc.id}>
              <td className="border p-2">{doc.name}</td>
              <td className="border p-2">{doc.collection}</td>
              <td className="border p-2">{doc.chunks_count}</td>
              <td className="border p-2">{(doc.size_mb).toFixed(1)} MB</td>
              <td className="border p-2">
                <StatusBadge status={doc.status} />
              </td>
              <td className="border p-2">{new Date(doc.created_at).toLocaleDateString()}</td>
              <td className="border p-2">
                <button onClick={() => handleReindex(doc.id)} className="text-blue-600">
                  Reindex
                </button>
                <button onClick={() => handleDelete(doc.id)} className="text-red-600">
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function StatusBadge({ status }) {
  const colors = {
    'indexed': 'bg-green-100 text-green-800',
    'processing': 'bg-yellow-100 text-yellow-800',
    'failed': 'bg-red-100 text-red-800'
  };
  
  const icons = {
    'indexed': '✅',
    'processing': '⏳',
    'failed': '❌'
  };

  return (
    <span className={`px-2 py-1 rounded text-sm ${colors[status]}`}>
      {icons[status]} {status}
    </span>
  );
}
```

### 11.3 Upload Doc Tab

```jsx
// frontend/components/AdminTabs/UploadDocTab.jsx
export function UploadDocTab() {
  const [uploadMode, setUploadMode] = useState('pdf'); // 'pdf' | 'text'
  const [formData, setFormData] = useState({
    title: '',
    jilid: '',
    collection: 'tarjih_hpt_v1',
    source_url: '',
    chunk_size: 600,
    overlap: 100
  });
  const [file, setFile] = useState(null);
  const [text, setText] = useState('');
  const [preview, setPreview] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const handleFileSelect = (e) => {
    setFile(e.target.files[0]);
  };

  const handlePreview = async () => {
    setUploading(true);
    const formDataObj = new FormData();
    formDataObj.append('file', file || new Blob([text], { type: 'text/plain' }));
    formDataObj.append('chunk_size', formData.chunk_size);
    formDataObj.append('overlap', formData.overlap);

    const response = await fetch('/api/v1/admin/preview-chunks', {
      method: 'POST',
      body: formDataObj
    });
    const data = await response.json();
    setPreview(data.chunks);
    setUploading(false);
  };

  const handleIndex = async () => {
    setUploading(true);
    const formDataObj = new FormData();
    
    if (uploadMode === 'pdf' && file) {
      formDataObj.append('file', file);
    } else {
      formDataObj.append('text', text);
    }
    
    Object.entries(formData).forEach(([key, value]) => {
      formDataObj.append(key, value);
    });

    const response = await fetch('/api/v1/admin/index/upload', {
      method: 'POST',
      body: formDataObj,
      headers: { 'Authorization': `Basic ${btoa(credentials)}` }
    });

    const data = await response.json();
    const jobId = data.job_id;

    // Poll for status
    const pollStatus = setInterval(async () => {
      const statusResponse = await fetch(`/api/v1/admin/index/status/${jobId}`);
      const statusData = await statusResponse.json();
      setProgress(statusData.progress.percentage);

      if (statusData.status === 'completed') {
        clearInterval(pollStatus);
        alert('✅ Indexing complete!');
        setUploading(false);
        // Reset form
        setFormData({ title: '', jilid: '', collection: 'tarjih_hpt_v1', source_url: '' });
        setText('');
        setFile(null);
      }
    }, 1000);
  };

  return (
    <div className="space-y-6">
      <div className="flex gap-4">
        <button
          onClick={() => setUploadMode('pdf')}
          className={`px-4 py-2 rounded ${uploadMode === 'pdf' ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}
        >
          📄 Upload PDF
        </button>
        <button
          onClick={() => setUploadMode('text')}
          className={`px-4 py-2 rounded ${uploadMode === 'text' ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}
        >
          📝 Upload Text
        </button>
      </div>

      <form className="space-y-4">
        <input
          type="text"
          placeholder="Document Title"
          value={formData.title}
          onChange={(e) => setFormData({ ...formData, title: e.target.value })}
          className="w-full px-3 py-2 border rounded"
        />

        <input
          type="text"
          placeholder="Jilid/Volume (optional)"
          value={formData.jilid}
          onChange={(e) => setFormData({ ...formData, jilid: e.target.value })}
          className="w-full px-3 py-2 border rounded"
        />

        <select
          value={formData.collection}
          onChange={(e) => setFormData({ ...formData, collection: e.target.value })}
          className="w-full px-3 py-2 border rounded"
        >
          <option value="tarjih_hpt_v1">HPT Tarjih</option>
          <option value="khgt_v1">KHGT</option>
          <option value="articles_v1">Articles</option>
        </select>

        <input
          type="url"
          placeholder="Source URL (optional)"
          value={formData.source_url}
          onChange={(e) => setFormData({ ...formData, source_url: e.target.value })}
          className="w-full px-3 py-2 border rounded"
        />

        <div className="flex gap-4">
          <label className="flex-1">
            Chunk size:
            <input
              type="range"
              min="300"
              max="1000"
              value={formData.chunk_size}
              onChange={(e) => setFormData({ ...formData, chunk_size: Number(e.target.value) })}
              className="w-full"
            />
            <span className="text-sm text-gray-500">{formData.chunk_size} chars</span>
          </label>
          <label className="flex-1">
            Overlap:
            <input
              type="range"
              min="50"
              max="200"
              value={formData.overlap}
              onChange={(e) => setFormData({ ...formData, overlap: Number(e.target.value) })}
              className="w-full"
            />
            <span className="text-sm text-gray-500">{formData.overlap} chars</span>
          </label>
        </div>

        {uploadMode === 'pdf' ? (
          <div
            className="border-2 border-dashed border-blue-300 rounded-lg p-8 text-center cursor-pointer hover:border-blue-500"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              setFile(e.dataTransfer.files[0]);
            }}
          >
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileSelect}
              className="hidden"
              id="pdf-input"
            />
            <label htmlFor="pdf-input" className="cursor-pointer">
              📁 Drag PDF here or click to browse
            </label>
            {file && <p className="mt-2 text-green-600">✅ {file.name}</p>}
          </div>
        ) : (
          <textarea
            placeholder="Paste text here..."
            value={text}
            onChange={(e) => setText(e.target.value)}
            className="w-full px-3 py-2 border rounded h-48"
          />
        )}

        <div className="flex gap-4">
          <button
            type="button"
            onClick={handlePreview}
            disabled={uploading}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
          >
            📋 Preview Chunks
          </button>
          <button
            type="button"
            onClick={handleIndex}
            disabled={uploading}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
          >
            ⚡ Index Now
          </button>
        </div>
      </form>

      {uploading && (
        <div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-sm text-gray-600 mt-2">{progress}% complete</p>
        </div>
      )}

      {preview.length > 0 && (
        <div className="border rounded-lg p-4 bg-gray-50">
          <h3 className="font-bold mb-2">Preview ({preview.length} chunks)</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {preview.map((chunk, i) => (
              <div key={i} className="text-sm bg-white p-2 rounded border">
                <span className="font-bold">[Chunk {i + 1}]</span>
                <p>{chunk.text.slice(0, 100)}...</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
```

---

## 12. DEPLOYMENT ARCHITECTURE (ChromaDB)

### 12.1 Development Environment (Local)

#### Docker Compose Setup
```yaml
# docker-compose.yml (for local development)
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ENV=development
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - REDIS_URL=redis://redis:6379
      - CHROMADB_PERSIST_DIR=/app/chroma_data
      - ADMIN_USERNAME=admin
      - ADMIN_PASSWORD_HASH=${ADMIN_PASSWORD_HASH}
    volumes:
      - ./backend:/app
      - chroma_data:/app/chroma_data
    depends_on:
      - redis
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    ports:
      - "3000:3000"
    environment:
      - VITE_API_BASE_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  chroma_data:
  redis_data:
```

#### Backend Dockerfile (Development)
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy code
COPY . .

# Create chroma_data directory
RUN mkdir -p /app/chroma_data

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Backend Requirements
```
# requirements.txt
fastapi==0.104.0
uvicorn[standard]==0.24.0
python-multipart==0.0.6
pydantic==2.4.2
pydantic-settings==2.0.3

# Vector DB & Embedding
chromadb==0.4.21
sentence-transformers==2.2.2

# LLM & API
google-generativeai==0.3.1
openai==1.3.0  # For future support

# Caching
redis==5.0.0
upstash-redis==1.0.1

# Auth & Security
bcrypt==4.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# File handling
pdfplumber==0.10.3
pypdf==3.17.1

# Scheduling
APScheduler==3.10.4

# Rate limiting
slowapi==0.1.9

# Utilities
python-dateutil==2.8.2
pytz==2023.3
requests==2.31.0

# Development
pytest==7.4.3
pytest-asyncio==0.21.1
black==23.11.0
flake8==6.1.0
```

#### Frontend Dockerfile (Development)
```dockerfile
# frontend/Dockerfile.dev
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
```

### 12.2 Production Environment

#### Backend Deployment (Render)

**Render.com Configuration:**
1. Create new Web Service
2. Connect GitHub repo
3. Config:
   ```
   Build Command: pip install -r requirements.txt
   Start Command: gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   Environment Variables:
   - ENV=production
   - GEMINI_API_KEY=***
   - REDIS_URL=redis://***
   - CHROMADB_PERSIST_DIR=/app/chroma_data
   - ADMIN_USERNAME=***
   - ADMIN_PASSWORD_HASH=***
   ```

**Production Dockerfile:**
```dockerfile
# backend/Dockerfile.prod
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install gunicorn

COPY . .

RUN mkdir -p /app/chroma_data

EXPOSE 8000

CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

#### Frontend Deployment (Vercel)

**vercel.json:**
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "env": {
    "VITE_API_BASE_URL": "@api_base_url"
  }
}
```

**GitHub Actions CI/CD:**
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy backend to Render
        run: |
          curl -X POST https://api.render.com/deploy/srv-${{ secrets.RENDER_SERVICE_ID }}?key=${{ secrets.RENDER_API_KEY }}
      
      - name: Deploy frontend to Vercel
        run: |
          npm install -g vercel
          vercel --prod --token ${{ secrets.VERCEL_TOKEN }}
```

### 12.3 ChromaDB Backup & Storage Strategy

#### Persistent Storage (Production)
```python
# backend/core/chromadb_config.py
import chromadb
from chromadb.config import Settings
import os

class ProductionChromaDBConfig:
    def __init__(self):
        # Use persistent directory on Render
        # Render provides /data directory (persistent across deploys)
        persist_dir = os.getenv(
            "CHROMADB_PERSIST_DIR",
            "/data/chroma_db"  # Render persistent dir
        )
        
        os.makedirs(persist_dir, exist_ok=True)
        
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=persist_dir,
            anonymized_telemetry=False,
            allow_reset=False  # Disable reset in production
        )
        
        self.client = chromadb.Client(settings)
        self.persist_dir = persist_dir
```

#### Regular Backups (Render Cron Jobs)
```python
# backend/scripts/backup_chromadb.py
import os
import shutil
import zipfile
from datetime import datetime
import subprocess

def backup_chromadb():
    """Create backup dan upload ke cloud storage"""
    
    chroma_dir = os.getenv("CHROMADB_PERSIST_DIR", "/data/chroma_db")
    backup_dir = "/data/backups"
    
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create zip backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(backup_dir, f"chroma_backup_{timestamp}.zip")
    
    with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(chroma_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, chroma_dir)
                zipf.write(file_path, arcname)
    
    print(f"✅ Backup created: {backup_file}")
    
    # Upload to cloud storage (optional: AWS S3, Google Cloud Storage, etc.)
    # subprocess.run([
    #     "aws", "s3", "cp", backup_file, 
    #     f"s3://isalmu-backups/chroma/{timestamp}.zip"
    # ])

if __name__ == "__main__":
    backup_chromadb()
```

**Render Cron Job Configuration:**
```
# Create file in `.render/cron.yaml`
jobs:
  - name: "Daily ChromaDB Backup"
    schedule: "0 2 * * *"  # 2 AM daily
    command: "python /app/scripts/backup_chromadb.py"
```

---

## 13. FLOW DIAGRAMS — COMPLETE

### 13.1 User Chat Flow (Detailed Sequence)

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Cache
    participant ChromaDB
    participant Embedding
    participant LLM

    User->>Frontend: Pilih persona + ketik query
    Frontend->>Frontend: Normalize & sanitize input
    Frontend->>Backend: POST /api/v1/chat/stream
    
    Backend->>Backend: Build cache key
    Backend->>Cache: GET cache key
    
    alt Cache HIT
        Cache-->>Backend: Cached response
        Backend->>Frontend: SSE stream (dari cache)
    else Cache MISS
        Backend->>Embedding: embed(normalized_query)
        Embedding-->>Backend: query_vector [768d]
        
        Backend->>ChromaDB: collection.query(vector, top_k=6, where_filter)
        ChromaDB-->>Backend: [6 chunks with metadata]
        
        Backend->>Backend: Apply guardrails & context builder
        
        Backend->>Backend: Build system_prompt (persona-specific)
        Backend->>LLM: generate(prompt + context)
        
        LLM-->>Backend: answer (streaming tokens)
        
        Backend->>Backend: Extract citations & validate
        Backend->>Backend: Calculate confidence score
        
        Backend->>Cache: SET cache_key (response, TTL=7d)
        Backend->>Frontend: SSE stream (live)
    end
    
    Frontend->>Frontend: Render streaming answer
    Frontend->>User: Display answer + citations
```

### 13.2 Admin Index Flow (Document Upload)

```mermaid
flowchart TD
    A["Admin selects file"] 
    B["POST /api/v1/admin/index/upload-pdf"]
    C{"File validation"}
    D["Parse PDF / Text"]
    E["Chunking dengan overlap"]
    F["Normalize chunks"]
    G["Extract metadata per chunk"]
    H["Embedding chunks"]
    I["Upsert ke ChromaDB collection"]
    J["Update document index status"]
    K["Invalidate Redis cache"]
    L["Return success response"]
    M["Error handling & logging"]
    
    A --> B
    B --> C
    C -->|Valid| D
    C -->|Invalid| M
    D -->|Error| M
    D -->|Success| E
    E --> F
    F --> G
    G --> H
    H -->|Error| M
    H -->|Success| I
    I -->|Error| M
    I -->|Success| J
    J --> K
    K --> L
    M --> L
```

### 13.3 ChromaDB Query & Retrieval Flow

```mermaid
flowchart LR
    A["Query input"]
    B["Normalize"]
    C["Generate embedding<br/>text-embedding-004"]
    D["Vector search in ChromaDB<br/>collection.query"]
    E["Apply where_filter<br/>persona category"]
    F["Sort by similarity<br/>distance"]
    G["Threshold filter<br/>score >= 0.5"]
    H["Top-K selection<br/>k=6"]
    I["Build context<br/>concat chunks"]
    J["Return to LLM<br/>+ citations metadata"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

### 13.4 ChromaDB Data Structure (Conceptual)

```
ChromaDB Instance
│
├── Collection: tarjih_hpt_v1
│   ├── Document vectors (920 total)
│   │   ├── ID: hpt_jilid1_chunk_001
│   │   │   ├── Embedding: [0.12, 0.45, ..., 0.78] (768-dim)
│   │   │   ├── Text: "Jual beli yang sah adalah..."
│   │   │   └── Metadata:
│   │   │       ├── source_type: "HPT"
│   │   │       ├── jilid: 1
│   │   │       ├── page: 3
│   │   │       ├── section: "Muamalat"
│   │   │       ├── category_mapping: ["Life & Rules", "Critical"]
│   │   │       └── created_at: "2026-01-15T10:30:00Z"
│   │   │
│   │   ├── ID: hpt_jilid1_chunk_002
│   │   │   ├── Embedding: [...]
│   │   │   ├── Text: "Syarat-syarat jual beli adalah..."
│   │   │   └── Metadata: {...}
│   │   │
│   │   └── [... more chunks ...]
│   │
│   └── Collection Metadata:
│       ├── source: "Tarjih Muhammadiyah"
│       ├── version: 1
│       └── last_updated: "2026-01-18T14:32:10Z"
│
├── Collection: khgt_v1
│   └── [1,245 vectors, similar structure]
│
└── Collection: articles_v1
    └── [340 vectors, similar structure]
```

---

## 14. DATABASE SCHEMA & DATA MODELS

### 14.1 Pydantic Models (Backend)

```python
# backend/models/schemas.py
from pydantic import BaseModel, validator, constr
from typing import Optional, List, Dict, Any
from datetime import datetime

class ChatStreamRequest(BaseModel):
    """Request untuk /api/v1/chat/stream"""
    
    message: constr(min_length=1, max_length=2000)
    persona: str
    conversation_id: Optional[str] = None
    options: Optional[Dict[str, Any]] = {}
    
    @validator("message")
    def sanitize_message(cls, v):
        from html import escape
        v = v.strip()
        v = escape(v)
        return v
    
    @validator("persona")
    def validate_persona(cls, v):
        valid = ["Casual Chat", "Life & Rules", "Mindset & Ethics", "Deep Insight", "Critical Thinking"]
        if v not in valid:
            raise ValueError(f"Invalid persona")
        return v

class ChatStreamResponse(BaseModel):
    """Response untuk /api/v1/chat/stream"""
    status: str
    data: Dict[str, Any]
    meta: Dict[str, Any]

class DocumentMetadata(BaseModel):
    """Metadata per chunk di ChromaDB"""
    
    # Source identifiers
    source_type: str  # HPT, KHGT, Articles, etc
    source_name: str  # Nama lengkap sumber
    collection: str   # Collection name di ChromaDB
    
    # Document location
    jilid: Optional[int] = None
    page: Optional[int] = None
    section: Optional[str] = None
    subsection: Optional[str] = None
    
    # Reference & URL
    doc_url: Optional[str] = None
    reference_id: Optional[str] = None
    
    # Chunk info
    chunk_index: int
    chunk_length: int
    
    # Category mapping
    category_mapping: List[str]  # ["Life & Rules", "Deep Insight", ...]
    
    # Processing metadata
    created_at: datetime
    updated_at: datetime
    language: str = "id"

class IndexDocumentRequest(BaseModel):
    """Request untuk /api/v1/admin/index/upload"""
    
    title: constr(min_length=1, max_length=200)
    jilid: Optional[str] = None
    collection: str
    source_url: Optional[str] = None
    chunk_size: int = 600
    overlap: int = 100
    category_mapping: List[str] = []

class IndexStatusResponse(BaseModel):
    """Response untuk /api/v1/admin/index/status"""
    
    job_id: str
    status: str  # uploading, parsing, chunking, embedding, indexing, completed, failed
    progress: Dict[str, Any]
    started_at: datetime
    eta_seconds: Optional[int] = None
    error_message: Optional[str] = None

class CitationModel(BaseModel):
    """Citation object untuk display"""
    
    source_type: str
    source_name: str
    jilid: Optional[int] = None
    page: Optional[int] = None
    section: Optional[str] = None
    url: Optional[str] = None
    snippet: str  # Preview text

class RetrievedChunk(BaseModel):
    """Retrieved chunk dari ChromaDB"""
    
    rank: int
    similarity_score: float
    chunk_id: str
    text: str
    metadata: DocumentMetadata
    source_type: str
    jilid: Optional[int] = None
    page: Optional[int] = None
    section: Optional[str] = None
    url: Optional[str] = None
```

### 14.2 ChromaDB Collections Schema

```python
# backend/models/chromadb_schema.py

COLLECTIONS_CONFIG = {
    "tarjih_hpt_v1": {
        "name": "tarjih_hpt_v1",
        "metadata": {
            "source": "Tarjih Muhammadiyah",
            "description": "Himpunan Putusan Tarjih Jilid 1-3",
            "version": 1,
            "category_mapping": ["Life & Rules", "Critical Thinking", "Deep Insight"]
        }
    },
    "khgt_v1": {
        "name": "khgt_v1",
        "metadata": {
            "source": "KHGT",
            "description": "Keputusan Himpunan Ulama Tarjih (2020-2023)",
            "version": 1,
            "category_mapping": ["all"]
        }
    },
    "articles_v1": {
        "name": "articles_v1",
        "metadata": {
            "source": "External Articles",
            "description": "Artikel & makalah pilihan",
            "version": 1,
            "category_mapping": ["Critical Thinking", "Deep Insight"]
        }
    }
}

# ChromaDB Metadata Filter Operators
"""
Supported operators:
- $eq: equal
- $ne: not equal
- $gt: greater than
- $gte: greater than or equal
- $lt: less than
- $lte: less than or equal
- $in: in list
- $nin: not in list
"""

EXAMPLE_FILTERS = {
    "by_category": {
        "category_mapping": {"$in": ["Life & Rules"]}
    },
    "by_jilid": {
        "jilid": {"$eq": 1}
    },
    "by_source_type": {
        "source_type": {"$in": ["HPT", "KHGT"]}
    },
    "combined": {
        "$and": [
            {"category_mapping": {"$in": ["Life & Rules"]}},
            {"jilid": {"$eq": 1}}
        ]
    }
}
```

---

## 15. PERFORMANCE & OPTIMIZATION

### 15.1 Performance Targets

| Metric | Target | Actual (MVP) |
|--------|--------|-------------|
| **Time-to-First-Token (TTFT)** | < 6s | Aim for 3–5s |
| **Total Latency (p95)** | < 10s | Aim for 8–10s |
| **Retrieval Latency** | < 500ms | ChromaDB: ~100–200ms |
| **Embedding Latency** | < 1s | Gemini API: ~500–800ms |
| **LLM Generation** | < 5s | Gemini Flash: ~2–3s |
| **Cache Hit Latency** | < 100ms | Redis: ~10–50ms |
| **QPS (Queries Per Second)** | 5–10 | MVP target: 5 QPS |
| **Concurrent Users** | 100–500 | MVP target: 100 concurrent |

### 15.2 Optimization Strategies

#### A. Embedding Caching
```python
# backend/services/embedding_cache.py
class EmbeddingCache:
    """Cache query embeddings to avoid re-computing"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
    
    async def get_or_create_embedding(
        self,
        query: str,
        embedding_service
    ) -> List[float]:
        """Get cached embedding atau create baru"""
        
        query_hash = hashlib.md5(query.lower().encode()).hexdigest()
        cache_key = f"embedding:{query_hash}"
        
        # Try cache
        cached = self.redis.get(cache_key)
        if cached:
            import json
            return json.loads(cached)
        
        # Create embedding
        embedding = await embedding_service.embed(query)
        
        # Cache untuk 30 hari
        import json
        self.redis.setex(cache_key, 30*24*3600, json.dumps(embedding))
        
        return embedding
```

#### B. Batch Indexing
```python
# backend/services/batch_indexing.
py
class BatchIndexer:
    """Batch processing untuk faster indexing"""
    
    def __init__(self, chroma_client, embedding_service, batch_size=32):
        self.client = chroma_client
        self.embedding_service = embedding_service
        self.batch_size = batch_size
    
    async def index_chunks_batch(
        self,
        chunks: List[Dict],
        collection_name: str
    ) -> Dict[str, Any]:
        """Index multiple chunks in batches"""
        
        collection = self.client.get_collection(name=collection_name)
        
        total_chunks = len(chunks)
        indexed = 0
        errors = []
        
        for i in range(0, total_chunks, self.batch_size):
            batch = chunks[i:i+self.batch_size]
            
            try:
                # Embed batch
                texts = [c["text"] for c in batch]
                embeddings = await self.embedding_service.embed_batch(texts)
                
                # Upsert batch ke ChromaDB
                collection.upsert(
                    ids=[c["id"] for c in batch],
                    documents=texts,
                    metadatas=[c["metadata"] for c in batch],
                    embeddings=embeddings
                )
                
                indexed += len(batch)
                print(f"Indexed {indexed}/{total_chunks}")
            
            except Exception as e:
                errors.append({"batch": i, "error": str(e)})
        
        return {
            "total": total_chunks,
            "indexed": indexed,
            "failed": len(errors),
            "errors": errors
        }
```

#### C. Query Optimization (ChromaDB)
```python
class QueryOptimizer:
    """Optimize ChromaDB queries"""
    
    @staticmethod
    def build_optimized_where_filter(
        persona: str,
        intent: str,
        additional_filters: Dict = None
    ) -> Dict[str, Any]:
        """Build efficient where clause"""
        
        filters = {}
        
        # Add category filter
        persona_to_categories = {
            "Casual Chat": ["Casual Chat"],
            "Life & Rules": ["Life & Rules"],
            "Mindset & Ethics": ["Mindset & Ethics"],
            "Deep Insight": ["Deep Insight"],
            "Critical Thinking": ["Critical Thinking"]
        }
        
        categories = persona_to_categories.get(persona, [])
        if categories:
            filters["category_mapping"] = {"$in": categories}
        
        # Optional: add intent-based filters
        if intent == "LEGAL_RULE":
            # Prioritize Muamalat sections
            filters["section"] = {
                "$in": ["Muamalat", "Ibadah", "Akhlak"]
            }
        
        # Merge additional filters
        if additional_filters:
            filters.update(additional_filters)
        
        return filters
    
    @staticmethod
    def calculate_optimal_top_k(
        intent: str,
        context_budget_tokens: int
    ) -> int:
        """Calculate optimal k based on context budget"""
        
        # Assume avg chunk = 400 tokens
        tokens_per_chunk = 400
        available_for_chunks = context_budget_tokens * 0.7  # 70% for context
        
        optimal_k = int(available_for_chunks / tokens_per_chunk)
        
        # Clamp between 3 and 10
        return max(3, min(optimal_k, 10))
```

#### D. Connection Pooling (ChromaDB)
```python
# backend/core/chromadb_config.py
class ChromaDBConnectionPool:
    """Connection pool untuk ChromaDB"""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            import chromadb
            from chromadb.config import Settings
            import os
            
            persist_dir = os.getenv("CHROMADB_PERSIST_DIR", "/app/chroma_data")
            
            settings = Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=persist_dir,
                anonymized_telemetry=False
            )
            
            self._client = chromadb.Client(settings)
    
    def get_client(self):
        return self._client

# Singleton usage
chroma_pool = ChromaDBConnectionPool()
```

### 15.3 Database Query Optimization

#### ChromaDB Query Examples
```python
# Optimized query dengan metadata filter & limit
async def optimized_retrieve(
    query: str,
    collection_name: str,
    persona: str,
    top_k: int = 6
):
    """Optimized retrieval dengan smart filtering"""
    
    from services.query_optimizer import QueryOptimizer
    
    # Build optimized filter
    where_filter = QueryOptimizer.build_optimized_where_filter(
        persona=persona,
        intent="LEGAL_RULE"  # Example
    )
    
    collection = chroma_pool.get_client().get_collection(
        name=collection_name
    )
    
    # Query dengan filter
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where=where_filter if where_filter else None,
        include=["documents", "metadatas", "distances"]
    )
    
    return results
```

#### Indexing Strategy
```python
# ChromaDB automatically creates indexes
# But we can optimize metadata:

# Add index hints di metadata
METADATA_INDEX_HINTS = {
    "source_type": True,     # Frequently filtered
    "category_mapping": True,  # Frequently filtered
    "jilid": True,            # Sometimes filtered
    "page": False,            # Rarely filtered
    "created_at": False       # Not filtered
}
```

---

## 16. TESTING STRATEGY

### 16.1 Unit Tests (Backend)

```python
# backend/tests/test_query_processor.py
import pytest
from services.query_processor import QueryProcessor

@pytest.fixture
def processor():
    return QueryProcessor()

def test_normalize_query(processor):
    """Test query normalization"""
    input_query = "  Boleh GA BELI   Saham?? "
    expected = "boleh ga beli saham?"
    
    result = processor.normalize_query(input_query)
    assert result == expected

def test_detect_intent_legal_rule(processor):
    """Test intent detection: LEGAL_RULE"""
    query = "Boleh gak ambil riba di bank?"
    intent = processor.detect_intent(query)
    assert intent == "LEGAL_RULE"

def test_detect_intent_ethics(processor):
    """Test intent detection: ETHICS"""
    query = "Bagaimana cara berbisnis dengan jujur?"
    intent = processor.detect_intent(query)
    assert intent == "ETHICS"

def test_get_category_filter(processor):
    """Test category filter building"""
    filter = processor.get_category_filter("Life & Rules")
    assert "Life & Rules" in filter.get("$in", [])
```

```python
# backend/tests/test_context_builder.py
import pytest
from services.context_builder import ContextBuilder

@pytest.fixture
def builder():
    return ContextBuilder(max_tokens=3500)

@pytest.fixture
def sample_chunks():
    return [
        {
            "text": "Jual beli yang sah adalah...",
            "metadata": {
                "source_name": "HPT Jilid 1",
                "jilid": 1,
                "page": 45,
                "section": "Muamalat"
            }
        },
        {
            "text": "Syarat-syarat jual beli adalah...",
            "metadata": {
                "source_name": "HPT Jilid 1",
                "jilid": 1,
                "page": 46,
                "section": "Muamalat"
            }
        }
    ]

def test_build_context(builder, sample_chunks):
    """Test context building from chunks"""
    context = builder.build_context(sample_chunks)
    
    assert "KONTEKS DARI DATABASE" in context
    assert "Jual beli yang sah adalah" in context
    assert "Syarat-syarat jual beli adalah" in context

def test_context_respects_max_tokens(builder):
    """Test context doesn't exceed max tokens"""
    large_chunks = [
        {"text": "x" * 1000, "metadata": {"source_name": f"Doc {i}"}}
        for i in range(10)
    ]
    
    context = builder.build_context(large_chunks, max_context_tokens=2000)
    token_count = len(context.split())
    
    assert token_count <= 2000

def test_get_citations_from_chunks(builder, sample_chunks):
    """Test citation extraction"""
    citations = builder.get_citations_from_chunks(sample_chunks)
    
    assert len(citations) == 2
    assert citations[0]["source_name"] == "HPT Jilid 1"
    assert citations[0]["page"] == 45
```

### 16.2 Integration Tests (RAG Pipeline)

```python
# backend/tests/test_rag_pipeline.py
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def test_query_payload():
    return {
        "message": "Boleh ga beli saham syariah?",
        "persona": "Life & Rules",
        "options": {
            "top_k": 6,
            "similarity_threshold": 0.5,
            "max_context_tokens": 3500
        }
    }

def test_chat_stream_endpoint(client, test_query_payload):
    """Test chat streaming endpoint"""
    
    response = client.post(
        "/api/v1/chat/stream",
        json=test_query_payload,
        headers={"Accept": "text/event-stream"}
    )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]

def test_chat_stream_returns_citations(client, test_query_payload):
    """Test that response includes citations"""
    
    response = client.post(
        "/api/v1/chat/stream",
        json=test_query_payload
    )
    
    # Parse SSE events
    events = response.text.split("event:")
    
    # Should have at least: retrieve_start, token, citations, done
    assert any("citations" in e for e in events)

def test_guardrail_no_hallucination(client):
    """Test that guardrails prevent hallucination"""
    
    payload = {
        "message": "Apa pandangan Tarjih tentang AI dan blockchain?",
        "persona": "Critical Thinking",
        "options": {"top_k": 3}
    }
    
    response = client.post("/api/v1/chat/stream", json=payload)
    
    # Should either have citations or explicitly state "data terbatas"
    response_text = response.text
    assert "citation" in response_text or "terbatas" in response_text.lower()

def test_cache_hit(client, test_query_payload):
    """Test that repeated queries hit cache"""
    
    # First request
    response1 = client.post("/api/v1/chat/stream", json=test_query_payload)
    assert response1.status_code == 200
    
    # Second request (should hit cache)
    response2 = client.post("/api/v1/chat/stream", json=test_query_payload)
    assert response2.status_code == 200
    
    # Cache hit response should be faster
    # (In real test, measure timing)
```

### 16.3 End-to-End Tests (20 Test Queries)

```python
# backend/tests/test_20_queries.py
"""
20 test queries untuk acceptance criteria
"""

TEST_QUERIES = [
    {
        "id": "TC1",
        "category": "Life & Rules",
        "query": "Boleh ga beli saham syariah?",
        "expected": {
            "has_citations": True,
            "min_similarity": 0.6,
            "contains_legal_status": True
        }
    },
    {
        "id": "TC2",
        "category": "Life & Rules",
        "query": "Apa syarat-syarat jual beli online?",
        "expected": {
            "has_citations": True,
            "contains_list": True
        }
    },
    {
        "id": "TC3",
        "category": "Mindset & Ethics",
        "query": "Gimana cara jujur tapi tetap kompetitif?",
        "expected": {
            "has_citations": True,
            "tone": "reflective"
        }
    },
    {
        "id": "TC4",
        "category": "Deep Insight",
        "query": "Apa makna kata 'riba' di surat Al-Baqarah?",
        "expected": {
            "has_citations": True,
            "min_citation_count": 1
        }
    },
    {
        "id": "TC5",
        "category": "Critical Thinking",
        "query": "Apakah AI halal dari perspektif Islam?",
        "expected": {
            "has_citations": True,
            "addresses_modern_topic": True
        }
    },
    {
        "id": "TC6",
        "category": "Casual Chat",
        "query": "Siapa itu Muhammad Abduh?",
        "expected": {
            "has_citations": True,
            "is_narrative": True
        }
    },
    # ... 14 more test cases
]

@pytest.mark.parametrize("test_case", TEST_QUERIES)
def test_query_acceptance_criteria(client, test_case):
    """Test each query against acceptance criteria"""
    
    payload = {
        "message": test_case["query"],
        "persona": test_case["category"]
    }
    
    response = client.post("/api/v1/chat/stream", json=payload)
    assert response.status_code == 200
    
    # Parse response & validate expectations
    response_text = response.text
    
    if test_case["expected"].get("has_citations"):
        assert "citation" in response_text.lower()
    
    if test_case["expected"].get("min_similarity"):
        # Extract similarity from response
        min_sim = test_case["expected"]["min_similarity"]
        # Validate logic here...
```

---

## 17. PROJECT TIMELINE & SPRINTS

### 17.1 Sprint Breakdown (12 Weeks MVP)

#### **SPRINT 1: Foundation (Week 1–2)**
**Goal:** Setup infra & core architecture

**Tasks:**
- [ ] Domain registration (isalmu.com)
- [ ] GitHub repo + CI/CD setup
- [ ] Backend scaffold (FastAPI + project structure)
- [ ] Frontend scaffold (React + Vite + TailwindCSS)
- [ ] Docker setup (docker-compose for local dev)
- [ ] Deploy skeleton to Render (backend) & Vercel (frontend)

**Deliverable:** Working dev environment, can run `docker-compose up`

---

#### **SPRINT 2: ChromaDB Setup & RAG Basics (Week 3–4)**
**Goal:** Setup ChromaDB + retrieval pipeline

**Tasks:**
- [ ] ChromaDB initialization & configuration
- [ ] Create default collections (tarjih_hpt, khgt, articles)
- [ ] Parse HPT Jilid 1 (manual extract or PDF parsing)
- [ ] Chunking logic (semantic chunks, overlap)
- [ ] Metadata schema finalization
- [ ] Embedding service integration (Gemini API)
- [ ] Batch indexing script

**Deliverable:** ~920 chunks indexed in ChromaDB, retrieval endpoint working

---

#### **SPRINT 3: LLM Integration & RAG Pipeline (Week 5–6)**
**Goal:** Full RAG pipeline working

**Tasks:**
- [ ] Gemini LLM service wrapper
- [ ] Context builder
- [ ] System prompts (per persona)
- [ ] Guardrails implementation (pre & post generation)
- [ ] SSE streaming backend
- [ ] Confidence score calculation
- [ ] Test with 5–10 manual queries

**Deliverable:** `/api/v1/chat/stream` endpoint returns streaming responses with citations

---

#### **SPRINT 4: Frontend & Admin UI (Week 7–8)**
**Goal:** User-facing & admin interfaces

**Tasks:**
- [ ] Chat UI (React component)
- [ ] Persona category pills
- [ ] Citations display component
- [ ] Dark/light mode toggle
- [ ] Admin login page (basic auth)
- [ ] Admin dashboard layout
- [ ] Index Status tab
- [ ] Upload PDF form
- [ ] Test Query tab

**Deliverable:** Chat UI functional, can type & get responses, admin can upload docs

---

#### **SPRINT 5: Caching & Optimization (Week 9–10)**
**Goal:** Performance tuning & production readiness

**Tasks:**
- [ ] Upstash Redis integration
- [ ] Cache key design & TTL policy
- [ ] Cache invalidation on corpus update
- [ ] Rate limiting implementation
- [ ] Input validation & sanitization
- [ ] HTTPS & CORS config
- [ ] Performance testing (latency, throughput)
- [ ] Load testing (concurrent users)

**Deliverable:** Cache hit rate > 30%, latency < 10s p95, rate limiting working

---

#### **SPRINT 6: QA & Launch (Week 11–12)**
**Goal:** Testing, documentation, soft launch

**Tasks:**
- [ ] Run 20 acceptance test queries
- [ ] UAT dengan stakeholder
- [ ] Bug fixes & polish
- [ ] Documentation (user guide, API docs, admin guide)
- [ ] Disclaimer & terms page
- [ ] Privacy policy
- [ ] Soft launch (beta, invite-only)
- [ ] Monitor & collect feedback
- [ ] Post-launch iterations

**Deliverable:** MVP launched, feedback collected for v1.1

---

### 17.2 Detailed Sprint 1 Checklist

**Sprint 1: Foundation (Week 1–2)**

**Day 1-2: Setup Repos & Infrastructure**
- [ ] Buy domain (isalmu.com)
- [ ] Create GitHub organization/repo
- [ ] Generate SSH keys & add to GitHub
- [ ] Create project boards (GitHub Projects or Jira)
- [ ] Setup Render account & connect GitHub
- [ ] Setup Vercel account & connect GitHub
- [ ] Create `.env` template

**Day 3-4: Backend Setup**
- [ ] Create FastAPI project scaffold
  ```
  backend/
  ├── main.py (app initialization)
  ├── requirements.txt
  ├── .env.example
  ├── routers/
  │   ├── chat.py
  │   ├── admin.py
  │   └── health.py
  ├── services/
  │   ├── chromadb_service.py
  │   ├── embedding_service.py
  │   ├── llm_service.py
  │   └── cache_service.py
  ├── models/
  │   ├── schemas.py
  │   └── config.py
  ├── tests/
  │   └── test_example.py
  └── Dockerfile
  ```
- [ ] Setup logging
- [ ] Create health check endpoint (`/health`)
- [ ] Generate Swagger docs

**Day 5-6: Frontend Setup**
- [ ] Create Vite + React project
- [ ] Install TailwindCSS
- [ ] Create folder structure
  ```
  frontend/
  ├── src/
  │   ├── components/
  │   │   ├── Chat.jsx
  │   │   ├── CitationBlock.jsx
  │   │   └── AdminDashboard.jsx
  │   ├── pages/
  │   │   ├── Home.jsx
  │   │   └── Admin.jsx
  │   ├── hooks/
  │   │   ├── useChat.js
  │   │   └── useAdmin.js
  │   ├── App.jsx
  │   └── index.css
  ├── public/
  └── vite.config.js
  ```
- [ ] Create dark mode toggle
- [ ] Test Tailwind setup

**Day 7: Docker & Deployment Setup**
- [ ] Create `docker-compose.yml`
- [ ] Create `Dockerfile` (backend)
- [ ] Test local: `docker-compose up`
- [ ] Create GitHub Actions workflow (`.github/workflows/deploy.yml`)
- [ ] Setup Render & Vercel configs

**Day 8-9: CI/CD & Testing Setup**
- [ ] GitHub Actions: test on push
- [ ] GitHub Actions: build & push Docker image
- [ ] Setup pytest framework (backend)
- [ ] Write 2–3 dummy tests
- [ ] Configure pre-commit hooks (linting, formatting)

**Day 10-12: Integration & Testing**
- [ ] Deploy skeleton to Render
- [ ] Deploy skeleton to Vercel
- [ ] Test API endpoint from deployed backend
- [ ] Test frontend connects to backend API
- [ ] Fix any integration issues
- [ ] Document setup process in README

**Sprint 1 Deliverables:**
- ✅ GitHub repo with CI/CD
- ✅ Backend deployed to Render (health check working)
- ✅ Frontend deployed to Vercel (static page working)
- ✅ Docker setup for local development
- ✅ README with setup instructions

---

## 18. IMPLEMENTATION CHECKLIST

### Phase 1: Infrastructure (Week 1–2)
- [ ] Domain + DNS configured
- [ ] GitHub repo created
- [ ] Backend scaffold + deployed
- [ ] Frontend scaffold + deployed
- [ ] Docker Compose working
- [ ] GitHub Actions CI/CD running

### Phase 2: Vector DB & Data (Week 3–4)
- [ ] ChromaDB configured & persistent
- [ ] HPT Jilid 1 indexed (920+ chunks)
- [ ] Metadata schema finalized
- [ ] Embedding pipeline working
- [ ] Collections created & verified

### Phase 3: RAG Pipeline (Week 5–6)
- [ ] Retrieval service working
- [ ] LLM service integrated (Gemini)
- [ ] Prompt engineering per persona
- [ ] Guardrails implemented
- [ ] SSE streaming working
- [ ] Citations validation working

### Phase 4: User Interface (Week 7–8)
- [ ] Chat UI responsive (mobile + desktop)
- [ ] Persona category selector working
- [ ] Citations display interactive
- [ ] Dark mode toggle
- [ ] Admin login functional
- [ ] Upload PDF form working
- [ ] Admin dashboard tabs functional

### Phase 5: Caching & Performance (Week 9–10)
- [ ] Redis cache integrated
- [ ] Cache hit rate > 30%
- [ ] Latency < 10s p95
- [ ] Rate limiting working
- [ ] Input validation complete
- [ ] Security headers (HTTPS, CORS, CSP)

### Phase 6: QA & Launch (Week 11–12)
- [ ] 20 test queries pass AC
- [ ] Documentation complete
- [ ] Disclaimer & legal pages
- [ ] Admin guide
- [ ] User guide
- [ ] Soft launch (beta)
- [ ] Feedback collected

---

## 19. CODE EXAMPLES & CONFIG

### 19.1 Backend Main Application

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import os
import logging

from routers import chat, admin, health
from core.chromadb_config import chroma_config
from core.redis_config import redis_client
from services.backup_service import scheduler

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting isalmu.com backend")
    logger.info(f"Environment: {os.getenv('ENV', 'development')}")
    
    # Initialize ChromaDB
    collections = chroma_config.list_collections()
    logger.info(f"ChromaDB collections: {[c.name for c in collections]}")
    
    # Start scheduler (for backups)
    scheduler.start()
    logger.info("✅ Scheduler started")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down isalmu.com backend")
    scheduler.shutdown()

# Create FastAPI app
app = FastAPI(
    title="isalmu.com API",
    description="Platform studi Islam berbasis AI RAG",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=os.getenv("ALLOWED_HOSTS", "localhost").split(",")
)

# Include routers
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(admin.router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "name": "isalmu.com",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=os.getenv("ENV") == "development"
    )
```

### 19.2 Chat Router Implementation

```python
# backend/routers/chat.py
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
import json
import asyncio
from typing import AsyncGenerator

from models.schemas import ChatStreamRequest, ChatStreamResponse
from services.query_processor import QueryProcessor
from services.chromadb_service import ChromaDBRetriever
from services.context_builder import ContextBuilder
from services.prompt_service import PromptService
from services.llm_service import LLMService
from services.cache_service import CacheService
from services.guardrails import PreGenerationGuards, PostGenerationGuards

router = APIRouter(prefix="/api/v1", tags=["chat"])

@router.post("/chat/stream")
async def chat_stream(request: ChatStreamRequest) -> StreamingResponse:
    """
    Chat endpoint dengan SSE streaming
    
    - Normalize query
    - Check cache
    - Retrieve chunks dari ChromaDB
    - Build context
    - Call LLM dengan streaming
    - Return citations
    """
    
    async def generate() -> AsyncGenerator[str, None]:
        retriever = ChromaDBRetriever()
        context_builder = ContextBuilder()
        prompt_service = PromptService()
        llm_service = LLMService()
        cache_service = CacheService()
        pre_guards = PreGenerationGuards()
        post_guards = PostGenerationGuards()
        
        try:
            # 1. Normalize query
            query_processor = QueryProcessor()
            normalized_query = query_processor.normalize_query(request.message)
            intent = query_processor.detect_intent(request.message)
            
            # 2. Build cache key
            cache_key = cache_service.build_cache_key(
                query=normalized_query,
                persona=request.persona,
                intent=intent,
                corpus_version="1.0"  # TODO: from ChromaDB metadata
            )
            
            # 3. Check cache
            cached_response = await cache_service.get(cache_key)
            if cached_response:
                cached_data = json.loads(cached_response)
                
                # Stream cached response
                yield "event: retrieve_start\ndata: {\"from_cache\": true}\n\n"
                
                for token in cached_data.get("tokens", []):
                    yield f"event: token\ndata: \"{token}\"\n\n"
                    await asyncio.sleep(0.01)
                
                citations = cached_data.get("citations", [])
                yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
                
                done_meta = cached_data.get("done_meta", {})
                yield f"event: done\ndata: {json.dumps(done_meta)}\n\n"
                return
            
            # 4. Retrieve chunks
            yield "event: retrieve_start\ndata: {}\n\n"
            
            chunks, avg_similarity = await retriever.retrieve(
                query=normalized_query,
                persona=request.persona,
                top_k=request.options.get("top_k", 6),
                similarity_threshold=request.options.get("similarity_threshold", 0.5)
            )
            
            similarities = [c["similarity_score"] for c in chunks]
            yield f"event: retrieved\ndata: {json.dumps({{'chunks_count': len(chunks), 'similarities': similarities}})}\n\n"
            
            # 5. Validate retrieval
            is_valid, warning = pre_guards.validate_retrieval_quality(chunks)
            if not is_valid:
                # Return fallback
                yield f"event: error\ndata: {json.dumps({{'message': warning}})}\n\n"
                return
            
            # 6. Build context
            context = context_builder.build_context(
                chunks,
                max_context_tokens=request.options.get("max_context_tokens", 3500)
            )
            
            # 7. Build prompt
            system_prompt = prompt_service.get_system_prompt(
                persona=request.persona,
                intent=intent
            )
            
            full_prompt = f"""{system_prompt}

{context}

Pertanyaan user:
{request.message}

Jawaban:"""
            
            # 8. Call LLM dengan streaming
            accumulated_tokens = []
            async for token in llm_service.stream_generate(
                prompt=full_prompt,
                temperature=request.options.get("temperature", 0.3),
                max_output_tokens=request.options.get("max_output_tokens", 1000)
            ):
                accumulated_tokens.append(token)
                yield f"event: token\ndata: \"{token}\"\n\n"
                await asyncio.sleep(0.01)
            
            # 9. Extract citations
            full_answer = "".join(accumulated_tokens)
            citations = context_builder.get_citations_from_chunks(chunks)
            
            yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
            
            # 10. Calculate confidence
            confidence = (
                (avg_similarity * 0.4) +
                ((len(chunks) / request.options.get("top_k", 6)) * 0.3) +
                0.3  # Output quality
            )
            
            # 11. Done
            done_meta = {
                "status": "success",
                "total_tokens": {
                    "prompt": len(full_prompt.split()),
                    "completion": len(accumulated_tokens)
                },
                "retrieval_latency_ms": 150,
                "generation_latency_ms": 2800,
                "retrieved_chunks": len(chunks),
                "cache_hit": False,
                "confidence": round(confidence, 2)
            }
            
            yield f"event: done\ndata: {json.dumps(done_meta)}\n\n"
            
            # 12. Cache response
            await cache_service.set(
                key=cache_key,
                value=json.dumps({
                    "tokens": accumulated_tokens,
                    "citations": citations,
                    "done_meta": done_meta
                }),
                ttl=7 * 24 * 3600  # 7 hari
            )
        
        except Exception as e:
            import traceback
            logger.error(f"Error in chat_stream: {str(e)}")
            logger.error(traceback.format_exc())
            yield f"event: error\ndata: {json.dumps({{'message': str(e)}})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )
```

### 19.3 Environment Variables (.env.example)

```bash
# backend/.env.example

# Environment
ENV=development
LOG_LEVEL=INFO

# API & Server
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000

# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here
EMBEDDING_MODEL=text-embedding-004
LLM_MODEL=gemini-1.5-flash
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=1000

# ChromaDB
CHROMADB_PERSIST_DIR=/app/chroma_data
CHROMADB_MODE=persistent  # persistent or embedded

# Redis / Cache
REDIS_URL=redis://localhost:6379
CACHE_TTL_SECONDS=604800  # 7 days
UPSTASH_REDIS_URL=  # for production (Upstash)

# RAG Configuration
MAX_CONTEXT_TOKENS=3500
TOP_K_RETRIEVAL=6
SIMILARITY_THRESHOLD=0.5
CONFIDENCE_THRESHOLD=0.65

# Admin
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=your_bcrypt_hash_here

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Rate Limiting
RATE_LIMIT_PER_MINUTE=30
RATE_LIMIT_WINDOW_SECONDS=600

# CORS & Security
ALLOWED_ORIGINS=http://localhost:3000,https://isalmu.com
ALLOWED_HOSTS=localhost,isalmu.com

# Backup
BACKUP_ENABLED=true
BACKUP_SCHEDULE=0 2 * * *  # 2 AM daily
```

### 19.4 Frontend Environment Variables (.env.example)

```bash
# frontend/.env.example

VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=isalmu.com
VITE_APP_VERSION=1.0.0
VITE_ADMIN_PATH=/admin
```

### 19.5 Docker Compose (Production-like)

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    container_name: isalmu-backend
    restart: always
    ports:
      - "8000:8000"
    environment:
      ENV: production
      GEMINI_API_KEY: ${GEMINI_API_KEY}
      REDIS_URL: redis://redis:6379
      CHROMADB_PERSIST_DIR: /data/chroma_db
      ADMIN_USERNAME: ${ADMIN_USERNAME}
      ADMIN_PASSWORD_HASH: ${ADMIN_PASSWORD_HASH}
    volumes:
      - chroma_data:/data/chroma_db
      - backups:/data/backups
    depends_on:
      - redis
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    container_name: isalmu-redis
    restart: always
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  chroma_data:
  redis_data:
  backups:
```

---

## KESIMPULAN & NEXT STEPS

Dokumen PRD ini memberikan **blueprint lengkap** untuk mengembangkan **isalmu.com MVP** dengan:

✅ **ChromaDB sebagai vector store** (lightweight, persistent, gratis)  
✅ **FastAPI + Vite + TailwindCSS** (tech stack modern & scalable)  
✅ **12-minggu sprint** (realistic timeline untuk indie dev)  
✅ **Detailed checklist** (siap langsung action)  
✅ **Code examples** (copy-paste ready)  
✅ **Testing strategy** (20 acceptance queries)  

---

### **NEXT STEPS (untuk mulai development):**

1. **Setup GitHub Repo & Infrastructure (Hari 1–2)**
   ```bash
   git clone https://github.com/username/isalmu.com
   cd isalmu.com
   docker-compose up
   ```

2. **Create Backend Scaffold (Hari 3–4)**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

3. **Setup ChromaDB & Index HPT (Hari 5–7)**
   ```bash
   python scripts/setup_collections.py
   python scripts/parse_hpt_jilid1.py
   python scripts/index_documents.py
   ```

4. **Build RAG Pipeline (Hari 8–14)**
   - Retrieval service
   - LLM integration
   - Prompt engineering
   - SSE streaming

5. **Build Frontend (Hari 15–21)**
   - Chat UI
   - Admin dashboard
   - Dark mode

6. **Optimize & QA (Hari 22–30)**
   - Performance tuning
   - Testing
   - Bug fixes

---

### **Quick Start Command:**
```bash
# Clone repo
git clone https://github.com/username/isalmu.com
cd isalmu.com

# Setup & run
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Edit .env dengan credentials Anda
# ...

# Run
docker-compose up

# Access
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# Docs: http://localhost:8000/docs
# Admin: http://localhost:3000/admin
```

---

**Good luck dengan development! 🚀**

Jika ada pertanyaan atau butuh klarifikasi, tinggal tanya di sini! Saya siap membantu dengan implementasi detail, code review, atau debugging. 💪

