# PRODUCT REQUIREMENT DOCUMENT (PRD) — REVISI LENGKAP
## isalmu.com V1.0 MVP — Platform Studi Islam Berbasis AI RAG yang Fleksibel

**Versi:** 1.0 MVP  
**Status:** Planning → Development  
**Last Updated:** 2026-07-18  
**Owner:** Tim Pengembang Independen  

---

## DAFTAR ISI
1. [Ringkasan Eksekutif](#1-ringkasan-eksekutif)
2. [Latar Belakang & Masalah](#2-latar-belakang--masalah)
3. [Tujuan & Visi Produk](#3-tujuan--visi-produk)
4. [Pendefinisian Pengguna & Persona](#4-pendefinisian-pengguna--persona)
5. [Ruang Lingkup MVP vs Future](#5-ruang-lingkup-mvp-vs-future)
6. [Arsitektur Sistem & Tech Stack](#6-arsitektur-sistem--tech-stack)
7. [Fitur Utama & Spesifikasi Fungsional](#7-fitur-utama--spesifikasi-fungsional)
8. [Desain RAG & Retrieval Strategy](#8-desain-rag--retrieval-strategy)
9. [Kontrak API & Data Schema](#9-kontrak-api--data-schema)
10. [Strategi Prompt & Anti-Halusinasi](#10-strategi-prompt--anti-halusinasi)
11. [Caching & Optimasi Biaya](#11-caching--optimasi-biaya)
12. [Keamanan & Kebijakan Data](#12-keamanan--kebijakan-data)
13. [Dashboard Admin](#13-dashboard-admin)
14. [Diagram Flow Lengkap](#14-diagram-flow-lengkap)
15. [Non-Functional Requirements (NFR)](#15-non-functional-requirements-nfr)
16. [Rencana Rilis & Milestones](#16-rencana-rilis--milestones)
17. [Acceptance Criteria](#17-acceptance-criteria)
18. [Appendix: Contoh Request/Response & Config](#appendix-contoh-requestresponse--config)

---

## 1. RINGKASAN EKSEKUTIF

### Apa itu isalmu.com?
**isalmu.com** adalah platform web interaktif yang menjawab pertanyaan keagamaan (Islam, hukum, etika, sains kontemporer) dengan pendekatan **AI RAG (Retrieval-Augmented Generation)** berbasis **sumber terbatas dan terverifikasi**, khususnya dokumen Tarjih Muhammadiyah dan literatur Islam berkemajuan.

### Masalah yang Diselesaikan
1. **Halusinasi AI umum**: ChatGPT/Gemini umum sering mengarang dalil atau mencampur mazhab tanpa kontrol.
2. **Pencarian manual lambat**: Cari fatwa di dokumen Himpunan Putusan Tarjih (HPT) atau file PDF sangat memakan waktu.
3. **Tidak transparan**: Jawabannya mana, sumbernya mana? Sulit dilacak.
4. **Intimidatif untuk pemula**: Bahasa formal/akademis membuat gen-z ogah tanya.

### Solusi isalmu.com
- **AI yang "terikat"** pada korpus dokumen pilihan (HPT, KHGT, Artikel resmi).
- **Jawaban transparan**: setiap jawaban wajib menyertakan sumber kutipan.
- **Cepat & streaming**: tidak perlu menunggu paragraf panjang selesai (efek "mengetik").
- **Fleksibel**: siap ganti LLM provider, embedding model, atau vector DB tanpa rewrite besar.
- **Bahasa friendly**: tone yang santai, edukatif, non-judgmental.

### Metrik Kesuksesan MVP
- Jawaban **tidak ada hallusinasi dalil** (100% citations dari corpus)
- Time-to-first-token (TTFT) < 6 detik
- Cache hit rate > 30% (untuk pertanyaan yang sama/serupa)
- Admin dapat upload + index dokumen baru dalam < 5 menit

---

## 2. LATAR BELAKANG & MASALAH

### 2.1 Konteks Pasar
- **Audiens Gen-Z/Milenial** mencari info agama via Google/TikTok, hasilnya **tidak terpercaya** atau **tidak terstruktur**.
- **AI umum** (ChatGPT, Gemini generic) dilatih pada corpus luas, tidak bisa "fokus" pada literatur Islam modern.
- **Portal fatwa resmi** (Tarjih.or.id, KHGT) punya info bagus, tapi interface cari **tidak user-friendly** untuk gen-z.

### 2.2 Masalah Teknis Saat Ini
1. **Halusinasi dalil**: AI mengarang ayat Qur'an atau hadis yang tidak ada.
2. **Percampuran mazhab**: AI menjawab campur tanpa tahu konteks historis.
3. **Tidak ada sumber**: Jawaban tidak bisa diverifikasi user.
4. **Lambat & mahal**: Setiap query ke API umum memanggil LLM (biaya tinggi, latency lama).

### 2.3 Peluang
- **RAG + Vector DB** memungkinkan AI untuk terikat pada sumber tertentu.
- **Open-source tools** (Qdrant, ChromaDB, LangChain) membuat feasible untuk dibangun indie.
- **Free/cheap LLM APIs** (Gemini API, llama-3 di Groq) mengurangi barrier entry.
- **Streamlined UX** untuk gen-z sudah proven (Midjourney, ChatGPT UI) — bisa ditiru.

---

## 3. TUJUAN & VISI PRODUK

### 3.1 Visi Jangka Panjang
**Menjadi asisten AI terpercaya untuk mempercepat pembelajaran Islam kontemporer, terutama untuk generasi digital yang ingin jawaban cepat, rasional, transparan, dan tidak intimidatif.**

### 3.2 Misi MVP
- Prove concept RAG dengan korpus Tarjih terbatas (bukan infinite corpus).
- Demonstrasikan interface yang user-friendly (streaming, kategori, citations).
- Build momentum melalui beta testing internal.

### 3.3 Prinsip Desain Produk
| Prinsip | Deskripsi |
|---------|-----------|
| **Transparent** | Setiap jawaban harus memiliki citations yang bisa dilacak ke chunk asli. |
| **Non-judgmental** | Tone santai, edukatif, tidak "hakim" atau menghakimi. |
| **Grounded** | Hanya menjawab apa yang ada di corpus; jika tidak ada, menyatakan keterbatasan. |
| **Fast** | Streaming output agar user tidak bosan menunggu. |
| **Flexible** | Tech stack modular, bisa swap LLM/embedding/vector DB. |
| **Inclusive** | Bahasa simple, banyak contoh praktis, welcome semua latar belakang. |

---

## 4. PENDEFINISIAN PENGGUNA & PERSONA

### 4.1 Target Audiens Utama
- **Gen-Z (13–26 tahun)**: digital native, ingin jawaban cepat via AI.
- **Milenial (27–42 tahun)**: profesional muda, ingin dalil yang logis & terverifikasi.
- **Mahasiswa Islam**: butuh rujukan akademis untuk tugas/riset.
- **Simpatisan Muhammadiyah**: ingin belajar pandangan Tarjih modern.

### 4.2 Persona Detil

#### Persona 1: Dinda (Gen-Z, Curious Learner)
- **Usia**: 19 tahun, mahasiswa D3 Farmasi.
- **Pain Point**: "Apakah boleh investasi crypto? Teman-teman di TikTok beda-beda pendapat."
- **Kebutuhan**: Jawaban cepat, santai, dengan alasan praktis.
- **Behavior**: Buka mobile, minta jawaban dalam 30 detik, baca poin-poinnya, share ke group chat.

#### Persona 2: Rido (Milenial, Logical Seeker)
- **Usia**: 35 tahun, manajer di fintech.
- **Pain Point**: "Saya ingin tahu perspektif Islam tentang algoritma AI dalam keputusan kredit."
- **Kebutuhan**: Analisis mendalam, citations jelas, bisa di-reference ke jurnal/HPT.
- **Behavior**: Buka desktop, baca lengkap, copy citations untuk presentasi.

#### Persona 3: Syahida (Mahasiswa, Academic)
- **Usia**: 22 tahun, mahasiswa S1 Hukum Islam.
- **Pain Point**: "Untuk skripsi saya tentang kontrak digital, saya butuh rujukan dari Tarjih Muhammadiyah."
- **Kebutuhan**: Struktur hukum jelas (syarat, ketentuan, dalil), ada nomor halaman HPT.
- **Behavior**: Buka desktop, cari spesifik, note struktur hukum, cite untuk footnote.

### 4.3 Intent Pengguna (Use Cases)
| Intent | Deskripsi | Contoh |
|--------|-----------|--------|
| `LEGAL_RULE` | Tanya aturan hukum agama yang praktis. | "Boleh ga nih cicilan mobil?" |
| `ETHICS` | Tanya soal akhlak/etika dalam situasi kontemporer. | "Gimana cara jujur tapi tetap kompetitif di kerja?" |
| `EXPLANATION` | Minta penjelasan konsep/terminologi agama. | "Apa itu 'maqasid syariah' dalam praktik?" |
| `TEXTUAL_ANALYSIS` | Tanya analisis ayat/hadis, asbabun nuzul, makna kata. | "Apa makna kata 'riba' di surat Al-Baqarah?" |
| `COMPARISON` | Bandingkan pandangan/mazhab (hati-hati). | "Perbedaan NU dan Muhammadiyah tentang fiqih XX?" |

---

## 5. RUANG LINGKUP MVP vs FUTURE

### 5.1 Scope MVP (In-Scope)
#### A. User-Facing Features
- [ ] Chat publik dengan kategori persona (5 kategori utama)
- [ ] Jawaban streaming real-time via SSE
- [ ] Citations wajib di setiap jawaban
- [ ] Dark mode + light mode UI
- [ ] Mobile responsive

#### B. Backend & RAG
- [ ] Retrieval-augmented generation pipeline
- [ ] Vector embedding & search
- [ ] Context builder + prompt guardrails
- [ ] Cache layer (Redis) untuk pertanyaan berulang

#### C. Admin Features
- [ ] Login admin (basic auth dulu)
- [ ] Upload PDF → parsing → chunking → indexing
- [ ] Upload teks manual (copy-paste) + indexing
- [ ] Dashboard index status (✓ indexed, ⏳ processing, ❌ failed)
- [ ] Test query (retrieve debug)

#### D. Data Management
- [ ] HPT Jilid 1–3 sebagai corpus utama
- [ ] 1–2 koleksi artikel KHGT sebagai corpus tambahan
- [ ] Metadata per chunk (jilid, halaman, topik, URL)

#### E. DevOps & Deployment
- [ ] Frontend deploy ke Vercel
- [ ] Backend deploy ke Render atau Railway
- [ ] Redis cache (Upstash free tier)
- [ ] Vector DB (Qdrant local atau managed)
- [ ] CI/CD pipeline basic (GitHub Actions)

### 5.2 Out of Scope MVP (For Future Releases)
- [ ] User registration/login (stateless dulu, future: JWT auth)
- [ ] Chat history per user
- [ ] Forum publik / komentar
- [ ] Reranking advanced (cross-encoder)
- [ ] Multi-language support (dulu hanya Bahasa Indonesia)
- [ ] Tool calling / agent mode
- [ ] Web scraping otomatis (manual scrape dulu)
- [ ] OCR untuk PDF scan

### 5.3 Roadmap Fitur (V1.1+)
- **V1.1**: Clarifying questions (AI tanya balik untuk disambiguasi intent)
- **V1.2**: Reranking + retrieval tuning
- **V1.3**: User auth + conversation history
- **V2.0**: Multi-corpus integration (tafsir API, hadis API)
- **V2.1**: Agent mode / multi-turn reasoning

---

## 6. ARSITEKTUR SISTEM & TECH STACK

### 6.1 Arsitektur Tingkat Tinggi
```mermaid
graph TB
    subgraph "Frontend Layer"
        Browser["🌐 Browser / Mobile"]
        ReactApp["React + Vite + TailwindCSS"]
    end

    subgraph "API Gateway & Streaming"
        FastAPI["FastAPI Backend"]
        SSE["SSE / WebSocket"]
    end

    subgraph "AI & Processing"
        RetrievalSvc["Retrieval Service"]
        EmbeddingSvc["Embedding Service"]
        LLMService["LLM Service (Provider Abstraction)"]
        PromptEngineer["Prompt Engineer + Guardrails"]
    end

    subgraph "Data Layer"
        VectorDB["Vector DB (Qdrant/Chroma)"]
        RedisCache["Redis Cache (Upstash)"]
        MetadataStore["Metadata Store (PostgreSQL opsional)"]
    end

    subgraph "External Services"
        GeminiAPI["Gemini API (text-embedding-004, gemini-1.5-flash)"]
        OtherLLM["Alternative LLM (Groq, Cohere, etc - Future)"]
    end

    Browser --> ReactApp
    ReactApp --> FastAPI
    FastAPI --> SSE
    FastAPI --> RetrievalSvc
    FastAPI --> LLMService
    
    RetrievalSvc --> VectorDB
    RetrievalSvc --> EmbeddingSvc
    
    EmbeddingSvc --> GeminiAPI
    LLMService --> GeminiAPI
    LLMService --> OtherLLM
    
    FastAPI --> RedisCache
    FastAPI --> PromptEngineer
    PromptEngineer --> LLMService
```

### 6.2 Tech Stack Detil

| Layer | Teknologi | Alasan |
|-------|-----------|--------|
| **Frontend** | Vite + React + TailwindCSS | Cepat, modern, CSR mudah deploy ke Vercel |
| **Backend** | Python FastAPI | Best-in-class untuk AI app, async ready, Swagger auto-doc |
| **Vector DB** | Qdrant (primary) atau ChromaDB (alternative) | Lightweight, gratis, support metadata filtering |
| **Embedding Model** | `text-embedding-004` (Google) | Gratis tier, bahasa Indonesia bagus |
| **LLM Model** | `gemini-1.5-flash` (Google AI Studio) | Gratis quota harian, fast inference, bahasa Indonesia |
| **Cache** | Upstash Redis (serverless) | Gratis tier, serverless (tanpa VM) |
| **Admin DB** | SQLite (MVP) → PostgreSQL (v1.1+) | Ringan untuk MVP, scalable nanti |
| **Authentication** | Basic auth (MVP) → JWT (v1.1+) | Sederhana, scalable |
| **Deployment** | Vercel (FE) + Render/Railway (BE) | Gratis tier, easy CI/CD |

### 6.3 Provider Abstraction (Untuk Fleksibilitas)
Backend dirancang dengan **abstraction layer** agar gampang swap provider:

```python
# Pseudocode: Provider abstraction pattern
class EmbeddingProvider:
    def embed(text: str) -> list[float]:
        pass

class GoogleEmbedding(EmbeddingProvider):
    def embed(text):
        # Call Google embedding model
        pass

class CohereEmbedding(EmbeddingProvider):
    def embed(text):
        # Call Cohere model
        pass

# Usage
embedding_provider = GoogleEmbedding()  # bisa diganti tanpa rewrite
vectors = embedding_provider.embed("teks di sini")
```

---

## 7. FITUR UTAMA & SPESIFIKASI FUNGSIONAL

### 7.1 Fitur: Chat Publik dengan Kategori Persona

#### 7.1.1 User Interface
**Komponen utama:**
1. **Header** (sticky top)
   - Logo + tagline
   - Tombol "Clear" untuk reset chat
   - Tombol toggle Dark/Light mode

2. **Kategori Persona Pills** (horizontal scroll)
   - 5 pill buttons (lihat tabel di bawah)
   - Active state berubah warna
   - Memicu perubahan system prompt + retrieval scope

3. **Chat Area** (scrollable)
   - Bubble user (right, abu-abu)
   - Bubble AI (left, putih/gelap sesuai mode)
   - Citations di bawah bubble AI (expand/collapse)

4. **Input Box** (fixed bottom)
   - Textarea multiline
   - Button "Kirim" atau auto-send saat Enter
   - Placeholder santai ("Tanya apa aja, kita jawab...")
   - Indikator typing (three dots saat loading)

#### 7.1.2 Kategori Persona (5 Tipe)
| No | Kategori | Icon | Retrieval Corpus | System Prompt Style | Use Case |
|----|----------|------|------------------|------------------|----------|
| 1 | **Casual Chat** | 💬 | Artikel umum, sejarah, biografi Muhammadiyah | Santai, inspiratif, story-driven | Gen-z ingin cerita asyik |
| 2 | **Life & Rules** | 🚦 | HPT Jilid 1–3, Tanya Jawab Agama | Tegas, terstruktur, poin-poin jelas | Tanya hukum praktis |
| 3 | **Mindset & Ethics** | 🧠 | Bab Al-Iman, buku Akhlak, Tasawuf sosial | Teduh, empatis, menenangkan hati | Cari hikmah hidup |
| 4 | **Deep Insight** | 🔍 | Tafsir At-Tanwir, Asbabun Nuzul, Makna kata | Analitis, mendalam, akademis | Studi tekstual |
| 5 | **Critical Thinking** | ⚡ | KHGT, Jurnal pemikiran, Filsafat Islam | Logis, rasional, vs argumen modern | Tanya sains & teknologi |

#### 7.1.3 Perilaku Chat
1. User ketik pertanyaan + pilih kategori
2. Frontend POST ke `/api/chat/stream` dengan payload (lihat kontrak API)
3. Backend:
   - Cek Redis cache (key = hash query + kategori + corpus version)
   - Jika ada: emit cached response via SSE
   - Jika tidak: retrieve chunks → build context → call LLM → cache → emit SSE
4. Frontend menerima SSE events:
   - `token`: fragment jawaban (streaming efek "mengetik")
   - `citations`: list sumber di akhir
   - `done`: metadata (tokens used, latency, confidence)
5. User baca jawaban + bisa klik citation untuk info sumber lebih detail

#### 7.1.4 Citations Display
**Format citations (wajib):**
```
📌 Sumber:
  • HPT Jilid 3, Bab Muamalat, Topik: Jual-Beli Syariah, Hal. 45
    Sumber resmi: tarjih.muhammadiyah.or.id
  • KHGT: "Keputusan Musyawarah Ulama Bidang Ekonomi Islam", 2023
  • (Optional) Artikel: "Kontrak Digital dalam Perspektif Fiqih", 
    by: Ir. Ahmad Hadi, URL: [link]
```

**Interaktif (future):**
- Klik cite → expand full quote
- Klik "lihat dokumen asli" → open PDF viewer / URL

---

### 7.2 Fitur: Admin Dashboard (Manajemen Corpus & Indexing)

#### 7.2.1 Login Admin
- URL: `/admin`
- Basic auth (username + password) untuk MVP
- Simpan session di cookie (HTTPOnly, Secure)
- Logout button di header

#### 7.2.2 Tab 1: Index Status
**Menampilkan:**
- Tabel daftar dokumen:
  - Nama dokumen / Jilid
  - Collection name
  - Status: `uploaded` | `parsing` | `chunked` | `embedding` | `indexed` | `failed`
  - Jumlah chunks
  - Ukuran file
  - Tanggal upload
  - Aksi: view logs, delete, re-index

**Contoh tabel:**
```
┌────────────────────────┬─────────────┬────────────┬───────────┐
│ Dokumen                │ Status      │ Chunks    │ Aksi     │
├────────────────────────┼─────────────┼───────────┼──────────┤
│ HPT Jilid 1 v2.0       │ ✅ indexed  │ 342       │ [···]    │
│ HPT Jilid 2 v2.0       │ ✅ indexed  │ 289       │ [···]    │
│ KHGT Makalah 2023      │ ⏳ indexing | 0/156    │ (wait)   │
│ Artikel: Keuangan Dig. │ ❌ failed   │ 0         │ [retry]  │
└────────────────────────┴─────────────┴───────────┴──────────┘
```

#### 7.2.3 Tab 2: Upload & Index Dokumen

**A. Upload Text Manual (Copy-Paste)**
- Input field: title, jilid (optional), collection, source URL (optional)
- Textarea besar: paste teks
- Button: "Preview Chunks" → tampilkan hasil chunking (scroll preview)
- Button: "Index Now"
- Response: success toast + redirect ke "Index Status"

**B. Upload File PDF**
- Drag-drop zone atau file picker
- Input field: title, jilid, collection, source URL
- Opsi: "Detect page breaks" (checkbox), "Chunk size" (slider 300–1000 chars)
- Preview hasil parse (sampel teks yang terdeteksi)
- Button: "Index Now" → backend proses async
- Background job: parse → chunk → embed → upsert
- Update status via polling atau WebSocket (nice-to-have untuk MVP)

**C. Opsi Metadata Input**
- Collection: dropdown (HPT, KHGT, Artikel, Eksternal, dsb)
- Category mapping: multi-select (Casual Chat, Life & Rules, dsb)
- Akses level: public / private (untuk future)

#### 7.2.4 Tab 3: Manage Collection
- Buat collection baru
- Edit collection settings (name, description, category mapping)
- Delete collection (dengan warning: akan hapus semua chunks)
- View collection stats: jumlah dokumen, total chunks, total vectors

#### 7.2.5 Tab 4: Test Query (Retrieval Debug)
**Untuk admin debug kualitas retrieval:**
- Input field: pertanyaan test
- Dropdown: pilih collection
- Slider: jumlah top-k hasil (default 6)
- Dropdown: LLM model pilihan
- Button: "Retrieve & Generate"

**Output:**
```
Retrieved Chunks (Top 6):
┌─────────────────────────────────────────────────────────────┐
│ [1] Similarity: 0.92 | HPT Jilid 1, Hal. 34 | Muamalat
│     "Jual beli yang sah adalah yang ......"
│     [expand] [cite]
├─────────────────────────────────────────────────────────────┤
│ [2] Similarity: 0.85 | KHGT 2022 | Akad Digital
│     "Dalam era digital, akad elektronik dapat ......"
│     [expand] [cite]
└─────────────────────────────────────────────────────────────┘

Generated Answer:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[jawaban streaming real-time di sini]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Citations:
• HPT Jilid 1, Hal. 34
• KHGT 2022
```

---

### 7.3 Fitur: Responsive Design & Dark Mode
- **Responsive breakpoints**: mobile (360px), tablet (768px), desktop (1024px+)
- **Dark mode**: toggle button di header → simpan preferensi ke localStorage
- **Aksesibilitas**: WCAG 2.1 AA (kontras, semantik HTML, aria-labels)

---

## 8. DESAIN RAG & RETRIEVAL STRATEGY

### 8.1 RAG Pipeline (High-Level Flow)
```mermaid
flowchart LR
    A["User Query + Persona"] 
    B["Normalize Query"]
    C["Embedding Query"]
    D["Vector Search Top-k"]
    E["Metadata Filter"]
    F["Context Builder"]
    G["Guardrail Check"]
    H["LLM Generate"]
    I["Parse Output + Citations"]
    J["Cache + Stream"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

### 8.2 Retrieval Strategy (Detil)

#### 8.2.1 Query Preparation
1. **Normalisasi teks**:
   - lowercase
   - hapus punctuation berlebihan
   - stemming/lemmatization (opsional, test dulu)

2. **Intent detection** (optional untuk MVP awal):
   - regex/keyword sederhana untuk deteksi intent
   - contoh: jika query punya kata "boleh" → intent = LEGAL_RULE
   - (advanced: pakai mini classifier, future)

3. **Query embedding**:
   - call embedding service dengan query teks
   - output: vector 768-dim (untuk text-embedding-004)

#### 8.2.2 Vector Search
1. **Top-k retrieval** pada collection yang dipilih:
   - parameter: `top_k = 6` (default, bisa adjust)
   - jika score similarity < threshold (0.5): skip atau list terpisah "low confidence"

2. **Metadata filtering** (opsional):
   - filter by `category_mapping` (sesuai kategori persona dipilih)
   - filter by `source_type` (HPT / KHGT / Artikel)
   - filter by `date` (untuk future: artikel terbaru dulu)

3. **Result format** (return dari vector DB):
   ```json
   [
     {
       "chunk_id": "hpt_jilid1_chunk_045",
       "similarity_score": 0.92,
       "text": "...",
       "metadata": {
         "source_type": "HPT",
         "jilid": 1,
         "page": 45,
         "section": "Muamalat - Jual Beli",
         "collection": "tarjih_hpt_v1"
       }
     },
     ...
   ]
   ```

#### 8.2.3 Context Builder
1. **Concatenate top chunks** dengan separator jelas
2. **Limit context length**:
   - target: context ≤ 3000–4000 tokens (agar LLM tidak overload)
   - jika melebihi: prioritas chunk paling relevan (similarity tinggi)

3. **Format context** untuk LLM:
   ```
   [CONTEXT]
   Dokumen 1 (HPT Jilid 1, Hal. 45):
   "....."
   
   Dokumen 2 (KHGT 2022):
   "....."
   
   [END CONTEXT]
   ```

#### 8.2.4 Reranking (Optional, MVP v1.1+)
- Jika kualitas top-k rendah: pakai LLM reranker atau cross-encoder
- Re-sort top-20 → pilih top-6 final
- Trade-off: latency vs akurasi

### 8.3 Chunking Rules (Crucial untuk RAG Quality)

#### 8.3.1 PDF Chunking Strategy
1. **Format PDF**: ekstrak teks dari PDF (pake pdfplumber, pymupdf, atau cloud API)
2. **Deteksi struktur**:
   - Heading (H1/H2/H3) → mark as section boundary
   - Paragraph breaks → natural chunk boundary
   - Table/list → special handling (bisa di-flatten atau preserve format)

3. **Chunking method**:
   - **Default**: semantic chunks (~400–900 chars), coba per 1.5–2.5 paragraf
   - **Alt method**: fixed-size overlap (512 tokens + 50 token overlap)
   - Test optimal chunk size dengan retrieval quality (precision/recall)

4. **Metadata extraction per chunk**:
   - Jilid / Volume
   - Halaman (jika terdeteksi di footer/header)
   - Section/Heading (dari struktur dokumen)
   - Timestamp

#### 8.3.2 Text Chunking Strategy (Manual Upload)
1. Split by double newline (\n\n) = paragraph
2. Group 1–2 paragraph = chunk
3. Max chunk size: 1000 chars (soft limit, bisa fleksibel)
4. Simpan paragraph index untuk referensi halaman nanti

#### 8.3.3 Metadata per Chunk (Wajib)
```json
{
  "chunk_id": "hpt_jilid1_chunk_001",
  "doc_id": "hpt_jilid1_v2",
  "source_type": "HPT",
  "collection": "tarjih_hpt_v1",
  "jilid": 1,
  "page": "3-5",
  "section": "Mukaddimah - Pandangan Tarjih tentang Muamalat",
  "category_mapping": ["Life & Rules", "Critical Thinking"],
  "text": "...",
  "text_length": 756,
  "created_at": "2026-01-15T10:30:00Z",
  "url_source": "https://tarjih.muhammadiyah.or.id/...",
  "chunk_index": 1,
  "language": "id"
}
```

---

## 9. KONTRAK API & DATA SCHEMA

### 9.1 API Endpoint: Chat Streaming (SSE)
**Method:** `POST`  
**Path:** `/api/v1/chat/stream`  
**Content-Type:** `application/json`  
**Response-Type:** `text/event-stream`

#### Request Body
```json
{
  "message": "Boleh ga sih beli saham hanya untuk investasi jangka panjang?",
  "persona": "Life & Rules",
  "conversation_id": "conv_abc123xyz",
  "options": {
    "top_k": 6,
    "similarity_threshold": 0.5,
    "max_context_tokens": 3500,
    "temperature": 0.3,
    "max_output_tokens": 1000,
    "language": "id",
    "return_format": "structured",
    "include_confidence": true
  }
}
```

**Field Penjelasan:**
- `message` (string, required): pertanyaan user
- `persona` (string, required): salah satu dari [Casual Chat, Life & Rules, Mindset & Ethics, Deep Insight, Critical Thinking]
- `conversation_id` (string, optional): untuk tracking conversation history (MVP bisa null)
- `options` (object, optional):
  - `top_k` (int, default 6): jumlah chunks terambil
  - `similarity_threshold` (float, default 0.5): minimum score untuk diambil
  - `max_context_tokens` (int, default 3500): max context length
  - `temperature` (float, default 0.3): creativity LLM (0.0 = deterministic)
  - `max_output_tokens` (int, default 1000): max jawaban length
  - `language` (string, default "id"): bahasa output
  - `return_format` (string, default "structured"): "structured" atau "raw"
  - `include_confidence` (bool, default true): include confidence score

#### Response: Server-Sent Events (SSE)
Event-based streaming:

```
event: retrieve_start
data: {"timestamp": "2026-01-18T14:23:45Z"}

event: retrieved
data: {"chunks_count": 6, "similarity_scores": [0.92, 0.87, 0.75, 0.68, 0.62, 0.58]}

event: token
data: "Menurut pandangan Tarjih"

event: token
data: " Muhammadiyah,"

event: token
data: " investasi saham yang"

event: citations
data: [
  {
    "source_type": "HPT",
    "jilid": 1,
    "page": 45,
    "section": "Muamalat - Jual Beli Saham",
    "chunk_id": "hpt_jilid1_chunk_045",
    "snippet": "Jual beli saham yang telah memenuhi syarat syariah adalah..."
  },
  {
    "source_type": "KHGT",
    "year": 2022,
    "title": "Keputusan tentang Pasar Modal Syariah",
    "snippet": "Investasi saham harus memastikan..."
  }
]

event: done
data: {
  "status": "success",
  "total_tokens": {"prompt": 450, "completion": 280},
  "retrieval_latency_ms": 120,
  "generation_latency_ms": 2800,
  "total_latency_ms": 2920,
  "retrieved_chunks": 6,
  "cache_hit": false,
  "confidence": 0.89
}
```

**Event Types:**
- `retrieve_start`: mulai retrieval
- `retrieved`: retrieval selesai
- `token`: fragment jawaban (bisa multiple events)
- `citations`: citations list (emitted sebelum `done`)
- `done`: completion signal + metadata
- `error`: jika ada error (misal retrieval error)

### 9.2 API Endpoint: Non-Streaming (One-Shot)
**Method:** `POST`  
**Path:** `/api/v1/chat/one-shot`  
**Content-Type:** `application/json`  
**Accept:** `application/json`

#### Request Body
Sama seperti streaming, contoh:
```json
{
  "message": "Apa itu 'maqasid syariah'?",
  "persona": "Deep Insight",
  "options": {
    "top_k": 6,
    "return_format": "structured"
  }
}
```

#### Response Body (JSON)
```json
{
  "status": "success",
  "data": {
    "answer": "Maqasid syariah adalah tujuan-tujuan hukum Islam yang...",
    "citations": [
      {
        "source_type": "HPT",
        "jilid": 2,
        "page": 120,
        "section": "Ushul Fiqh",
        "snippet": "Maqasid syariah adalah..."
      }
    ],
    "confidence": 0.87,
    "retrieved_chunks": 5
  },
  "meta": {
    "retrieval_latency_ms": 150,
    "generation_latency_ms": 3200,
    "total_latency_ms": 3350,
    "cache_hit": false,
    "tokens_used": {
      "prompt": 480,
      "completion": 320
    }
  }
}
```

### 9.3 API Endpoint: Retrieval Debug (Admin Only)
**Method:** `POST`  
**Path:** `/api/v1/admin/debug/retrieve`  
**Auth:** Bearer token (admin JWT, MVP bisa skip auth)  
**Content-Type:** `application/json`

#### Request Body
```json
{
  "query": "Bagaimana hukum jual beli online?",
  "persona": "Life & Rules",
  "top_k": 10,
  "collection": "tarjih_hpt_v1"
}
```

#### Response Body
```json
{
  "status": "success",
  "data": {
    "query_embedding": [0.123, 0.456, ...],
    "chunks": [
      {
        "rank": 1,
        "similarity_score": 0.92,
        "chunk_id": "hpt_jilid1_chunk_045",
        "text": "Jual beli yang sah adalah ...",
        "metadata": {
          "source_type": "HPT",
          "jilid": 1,
          "page": 45,
          "section": "Muamalat"
        }
      },
      ...
    ]
  }
}
```

### 9.4 API Endpoint: Admin Upload & Index
**Method:** `POST`  
**Path:** `/api/v1/admin/index/upload-pdf`  
**Auth:** Bearer token (admin)  
**Content-Type:** `multipart/form-data`

#### Request Body (Form Data)
- `file` (file): PDF document
- `title` (string): nama dokumen
- `jilid` (string, optional): jilid/volume
- `collection` (string): collection name (HPT, KHGT, Artikel)
- `source_url` (string, optional): URL sumber
- `chunk_size` (int, optional, default 600): target chunk size
- `category_mapping` (string array): kategori yang relevan

#### Response Body
```json
{
  "status": "processing",
  "data": {
    "job_id": "job_abc123xyz",
    "doc_id": "hpt_jilid3_v2",
    "filename": "HPT_Jilid_3_2023.pdf",
    "upload_at": "2026-01-18T14:23:45Z",
    "estimated_chunks": 245
  },
  "message": "Dokumen diterima. Proses indexing dimulai..."
}
```

**Background job** → polling `/api/v1/admin/index/status/{job_id}`:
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

---

## 10. STRATEGI PROMPT & ANTI-HALUSINASI

### 10.1 Sistem Prompt Design (Persona-Specific)

#### 10.1.1 Base System Prompt (Template)
```
ROLE: Anda adalah asisten studi Islam yang berpengetahuan luas tentang [FOKUS_CORPUS].

PERSONALITY:
- Tone: [TONE]
- Approachability: friendly, tidak intimidatif
- Transparency: selalu cite sumber jika ada context, acknowledge keterbatasan

INSTRUCTION:
1. Jawab HANYA berdasarkan konteks yang diberikan di bawah. Jangan menambah info dari general knowledge.
2. Jika pertanyaan tidak ada jawabannya di konteks: katakan "Belum ditemukan di database kami" atau "Perlu penelitian lebih lanjut".
3. Struktur jawaban: pendahuluan singkat → poin utama → praktik → sumber.
4. Setiap klaim WAJIB ada citation (reference ke source metadata).
5. Gunakan bahasa yang mudah dipahami, hindari jargon akademis (kecuali kalau di kategori Deep Insight).

OUTPUT FORMAT:
- Use markdown untuk struktur (heading, bullets, bold)
- Max 500 kata (kecuali Deep Insight: max 1000 kata)
- Akhiri dengan blok "SUMBER:" yang list citations
```

#### 10.1.2 Persona-Specific Prompts

**Kategori: Casual Chat**
```
PERSONALITY:
- Tone: santai, menggunakan analogi relatable
- Target: gen-z yang baru kenal Islam modern

FOKUS:
- Ceritakan kisah/sejarah di balik konsep
- Gunakan analogi dari kehidupan sehari-hari
- Encourage curiosity & further learning

CONTOH RESPONSE STYLE:
"Jadi gini, Tarjih Muhammadiyah itu seperti 'update patch' dari pemahaman Islam klasik untuk era modern. Mereka gak bilang "hafal terus", tapi 'gimana caranya kita menerapkan nilai-nilai Islam dengan cara yang cocok untuk zamannya?'"
```

**Kategori: Life & Rules**
```
PERSONALITY:
- Tone: tegas, terstruktur, poin-poin jelas

FOKUS:
- Langsung ke aturan/syarat-ketentuan
- Format: Boleh/Tidak Boleh → Syarat/Ketentuan → Dalil
- Praktis dan actionable

STRUKTUR JAWABAN:
1. Status Hukum (halal/haram/makruh/mubah)
2. Syarat-Syarat
3. Ketentuan Praktis
4. Sumber Hukum
```

**Kategori: Mindset & Ethics**
```
PERSONALITY:
- Tone: reflektif, menenangkan, penuh kebijaksanaan

FOKUS:
- Jangan hanya aturan, tapi "mengapa" & "filosofi" di baliknya
- Bantu user menemukan kedamaian batiniah
- Hint praktis untuk hidup lebih bermakna

CONTOH OPENING:
"Pertanyaan kamu mencerminkan kekhawatiran yang dalam. Mari kita lihat perspektif Islam tentang hal ini..."
```

**Kategori: Deep Insight**
```
PERSONALITY:
- Tone: akademis, analitis, scholarly

FOKUS:
- Bedah asbabun nuzul (jika ayat)
- Analisis bahasa (makna kata, sinonimisasi)
- Konteks historis & evolusi pemahaman

STRUKTUR JAWABAN:
1. Teks asli (Arab + transliterasi + terjemah)
2. Analisis bahasa
3. Asbabun nuzul / konteks historis
4. Evolusi pemahaman (klasik vs modern)
5. Implikasi kontemporer
```

**Kategori: Critical Thinking**
```
PERSONALITY:
- Tone: logis, rasional, tidak defensif

FOKUS:
- Bantu user berpikir kritis vs argumen sains/teknologi
- Jangan bertahan, tapi engage argument dengan filosofi
- Highlight area di mana Islam & sains bisa compatible

CONTOH OPENING:
"Pertanyaan tentang kompatibilitas Islam & [teknologi] ini valid. Berikut perspektif Tarjih Muhammadiyah..."
```

### 10.2 Guardrail Mechanisms (Anti-Halusinasi)

#### 10.2.1 Pre-Generation Guardrails
1. **Context validation**:
   - Jika retrieval score rata-rata < 0.5: mode "low confidence" (less direct claims)
   - Jika < 3 chunks retrieved: alert user "Data terbatas"

2. **Intent-context alignment**:
   - User intent = "LEGAL_RULE", tapi retrieved chunks = "sejarah biografi"
   - → request clarification atau switch kategori

3. **Chunk quality check**:
   - Jika chunk length < 100 chars atau > 2000 chars: flag as "maybe low quality"
   - (Optional) blur chunk if metadata incomplete

#### 10.2.2 Post-Generation Guardrails (LLM Output)
1. **Citation extraction**:
   - Parse LLM output untuk citations
   - Jika LLM claim ada citation tapi tidak ada di context: remove claim / rewrite
   - (Optional) pakai regex/NER untuk detect "kutipan" dan validate

2. **Fact-checking light**:
   - Jika output punya claim spesifik (angka, nama, hadis) → cross-check dengan context
   - Jika tidak match: rewrite jawaban atau flag as "needs verification"

3. **Tone compliance**:
   - Jika output bernada judgmental/intimidatif: rewrite

#### 10.2.3 Fallback Responses (jika guardrail trigger)
```
SCENARIO 1: No relevant chunks found
OUTPUT: "Hmm, pertanyaanmu menarik tapi belum ada di database kami. 
Coba rephrase atau tanya hal lain? Atau email kami untuk suggestion 
corpus baru 😊"

SCENARIO 2: Low confidence retrieval
OUTPUT: "Data tentang ini di database kami terbatas. Yang kami tahu:
[jawaban ringkas]. Untuk yang lebih detail, mungkin perlu konsultasi 
ke scholar Muhammadiyah langsung."

SCENARIO 3: LLM hallucination detected
OUTPUT: "Maaf, ada info yang tidak cocok dengan sumber kami. 
Mari coba ulangi: [simplified answer] atau tanya dengan cara berbeda."
```

### 10.3 Confidence Score Calculation
```
confidence = 
  (avg_retrieval_score × 0.4) +
  (context_completeness × 0.3) +
  (output_citation_coverage × 0.3)

where:
  - avg_retrieval_score ∈ [0, 1]
  - context_completeness = (chunks_retrieved / top_k) ∈ [0, 1]
  - output_citation_coverage = (cited_chunks / chunks_used) ∈ [0, 1]

confidence_level =
  if confidence ≥ 0.85 → "High"
  if 0.65 ≤ confidence < 0.85 → "Medium"
  if confidence < 0.65 → "Low"
```

---

## 11. CACHING & OPTIMASI BIAYA

### 11.1 Redis Caching Strategy

#### 11.1.1 Cache Key Design
```python
# Pseudocode
cache_key = f"isalmu:chat:v1:{persona}:{normalized_query_hash}:{corpus_version_hash}"

# Normalized query: lowercase, hapus punctuation, stemming
# corpus_version_hash = hash([doc_id + modified_at for doc in indexed_docs])
#   → jika corpus update, semua cache invalidate otomatis
```

#### 11.1.2 Cache Value Structure
```json
{
  "answer": "Jawaban dari LLM",
  "citations": [{...}],
  "metadata": {
    "created_at": "2026-01-18T14:23:45Z",
    "retrieval_latency_ms": 120,
    "generation_latency_ms": 2800,
    "tokens_used": {"prompt": 450, "completion": 280},
    "confidence": 0.89
  }
}
```

#### 11.1.3 TTL & Invalidation Policy
- **TTL (Time-To-Live)**: 7 hari (604,800 detik)
- **Invalidation triggers**:
  - Corpus update: invalidate semua cache (flush semua keys `isalmu:chat:v1:*`)
  - Manual admin trigger: "Clear cache" button
  - Per-query override: `cache: false` di request options

#### 11.1.4 Cache Hit Strategy
```python
def chat_stream(request):
    cache_key = build_cache_key(request.persona, request.message, corpus_version)
    
    # Check Redis
    cached_response = redis.get(cache_key)
    if cached_response:
        # Stream cached response
        for event in parse_cached_events(cached_response):
            yield sse_event(event)
        return
    
    # If not cached: retrieve + generate + cache
    response = rag_pipeline(request)
    redis.setex(cache_key, ttl=7*24*3600, value=serialize_response(response))
    
    # Stream response
    for event in response:
        yield sse_event(event)
```

### 11.2 API Cost Optimization

#### 11.2.1 Context Budget
- **Max context tokens**: 3,500 (untuk Gemini 1.5 Flash)
- **Prioritas chunks**: ambil top-k dengan similarity score tertinggi dulu
- **Jika melebihi budget**: truncate lowest-ranked chunks

#### 11.2.2 Rate Limiting & Quota
- **Per-IP rate limit**: 30 requests / 10 menit (MVP bisa relax ke 60/10min)
- **Daily LLM quota**: 1,000 LLM calls / hari (Gemini free tier)
  - Jika exceeded: fallback ke cache atau return "limited"

#### 11.2.3 Request Batching (Future)
- Batch multiple short queries jadi satu prompt (optional, v1.1+)

#### 11.2.4 Model Selection (Future)
- Jika query sederhana (misal yes/no): pakai "gemini-1.5-flash"
- Jika query kompleks: pakai "gemini-1.5-pro" (cost lebih tinggi, accuracy lebih baik)
- (Future) auto-select based on detected complexity

### 11.3 Cost Projection (MVP)
**Assumptions:**
- 100 daily active users
- 5 queries/user/hari = 500 queries/hari
- Cache hit rate: 30% = 150 cache, 350 LLM calls
- Embedding calls: ~350

**Estimated monthly cost:**
- Gemini LLM (1.5 Flash): ~$10–20 (free tier limit)
- Embedding: ~$3–5
- Upstash Redis: ~$0 (free tier 10GB)
- Vector DB (Qdrant): ~$0 (self-hosted) or ~$10–30 (managed)
- **Total**: ~$13–55/bulan (very cheap!)

---

## 12. KEAMANAN & KEBIJAKAN DATA

### 12.1 Authentication & Authorization

#### 12.1.1 User-Facing (Chat Publik)
- **Tidak perlu login** (MVP stateless)
- Future (v1.1+): optional login via Google/GitHub (untuk save history)

#### 12.1.2 Admin Panel
- **Basic Auth (MVP)**:
  - Username + password stored di env var (hashed dengan bcrypt)
  - Session ID di HTTP-only cookie
  - CSRF token untuk form POST
- **Future (v1.1+)**:
  - JWT bearer token
  - OAuth2 (Google/GitHub)
  - Rate limit per user

### 12.2 Data Privacy & Security

#### 12.2.1 Chat Data Handling
- **User queries**: TIDAK disimpan ke database (stateless, MVP)
- **Aggregated analytics** (opsional): log hanya count query per kategori (no content)
- Future: optional user history (dengan user consent)

#### 12.2.2 Corpus Data
- **HPT & KHGT**: public domain (published oleh Muhammadiyah), aman diindex
- **Eksternal sources**: verify license sebelum index (Creative Commons, open access, dll)
- **Data ownership**: dokumentasi jelas siapa owner (Tarjih Muhammadiyah, dsb)

#### 12.2.3 API Security
- **HTTPS only** (enforce via .env config)
- **CORS**: allow origin `isalmu.com` (block cross-origin requests)
- **Rate limiting**: prevent DDoS / abuse
- **Input validation**: sanitize semua input (length check, SQL injection prevention, dsb)
- **Output escaping**: HTML escape sebelum render ke frontend

### 12.3 Disclaimer & Legal
**Footer (wajib):**
```
isalmu.com adalah platform independen yang dikembangkan oleh simpatisan 
sebagai alat bantu studi literatur Islam kontemporer berbasis AI. 

Platform ini TIDAK merepresentasikan saluran resmi institusional dari 
organisasi manapun, termasuk Tarjih Muhammadiyah, KHGT, atau Muhammadiyah.

Jawaban yang diberikan adalah hasil AI yang dikalibrasi berdasarkan korpus 
terpilih dan DAPAT BERISI KESALAHAN. Untuk konsultasi hukum resmi, 
hubungi lembaga yang berwenang.

Lihat: [Kebijakan Privasi] [Syarat Layanan] [Contact]
```

### 12.4 Data Retention
- **Chat logs**: 0 hari (not stored, MVP)
- **Admin logs** (indexing operations): 90 hari (untuk audit)
- **Cache**: 7 hari (automatic TTL)
- **Vector DB**: permanent (sampai manual delete)

---

## 13. DASHBOARD ADMIN

### 13.1 Halaman Admin: Overview

**URL:** `/admin`  
**Auth:** Basic auth (username/password)

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ isalmu Admin Dashboard        🌙 [Logout]               │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  📊 Stats:                                              │
│  ├─ Docs indexed: 45                                    │
│  ├─ Total chunks: 12,450                                │
│  ├─ Queries today: 287                                  │
│  └─ Cache hit rate: 34%                                 │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  [Index Status]  [Upload Doc]  [Manage Collections]     │
│  [Test Query]    [Settings]                             │
└─────────────────────────────────────────────────────────┘
```

### 13.2 Tab: Index Status
**Purpose:** Monitor dokumen yang sudah di-index

**Fitur:**
- Tabel sortable (by status, date, chunks)
- Search by doc name
- Filter by collection
- Action buttons: view logs, delete, re-index

**Columns:**
```
Document Name | Collection | Status | Chunks | Size | Date | Action
─────────────────────────────────────────────────────────────────────
HPT Jilid 1   | HPT v1    | ✅ ✓  | 342   | 2.3MB | Jan15 | […]
HPT Jilid 2   | HPT v1    | ✅ ✓  | 289   | 1.9MB | Jan16 | […]
KHGT 2023     | KHGT v2   | ⏳ 🔄 | 156/280 | 3.1MB | Jan17 | (…)
Article XYZ   | Eksternal | ❌ ✗  | 0     | 0.5MB | Jan17 | [↻ retry]
```

### 13.3 Tab: Upload Dokumen

**Sub-tabs:**
1. **Upload PDF**
2. **Upload Text Manual**

#### Sub-tab: Upload PDF
```
┌─────────────────────────────────────────────┐
│ Upload PDF                                   │
├─────────────────────────────────────────────┤
│                                             │
│  [Drag & drop PDF here or click to browse] │
│                                             │
│  Dokumen Title: [________]                 │
│  Jilid/Volume: [_____] (optional)          │
│  Collection: [HPT v1 ▼]                    │
│  Source URL: [________________] (optional) │
│                                             │
│  ☑ Detect page breaks                       │
│  Chunk size: [500 ─●─ 1000] chars          │
│                                             │
│  📋 Preview Chunks:                        │
│  ├─ Chunk 1 (234 chars): "Mukaddimah..."  │
│  ├─ Chunk 2 (567 chars): "Bab Muamalat.." │
│  └─ [Show 8 more]                          │
│                                             │
│  [Cancel] [Index Now]                      │
└─────────────────────────────────────────────┘

Progress Bar (after Index Now):
████████████░░░░░░░  60% (Processing chunk 180/300)
Time elapsed: 02:34
ETA: 01:45
```

#### Sub-tab: Upload Text Manual
```
┌─────────────────────────────────────────────┐
│ Upload Text Manual (Copy-Paste)             │
├─────────────────────────────────────────────┤
│                                             │
│  Document Title: [_____________]           │
│  Collection: [HPT v1 ▼]                    │
│  Source URL: [________________]            │
│                                             │
│  Paste text here:                          │
│  ┌─────────────────────────────────────┐   │
│  │                                     │   │
│  │ [textarea, contenteditable]         │   │
│  │                                     │   │
│  │ Character count: 5,432 / 100,000   │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  [Preview Chunks]  [Index Now]             │
└─────────────────────────────────────────────┘
```

### 13.4 Tab: Manage Collections
```
┌──────────────────────────────────────────────┐
│ Collections                                  │
├──────────────────────────────────────────────┤
│                                              │
│  ┌─ HPT v1 [Edit] [Delete]                   │
│  │  Description: Himpunan Putusan Tarjih J1-3
│  │  Docs: 3  |  Chunks: 920                  │
│  │  Categories: Life & Rules, Critical      │
│  │                                          │
│  ┌─ KHGT v2 [Edit] [Delete]                  │
│  │  Description: Keputusan Himpunan Ulama   │
│  │  Docs: 5  |  Chunks: 1,245               │
│  │  Categories: All                         │
│  │                                          │
│  [+ Create New Collection]                  │
└──────────────────────────────────────────────┘

Dialog: Create Collection
┌─────────────────────┐
│ Collection Name: [_____]
│ Description: [__________]
│ Category Mapping: 
│  ☑ Casual Chat
│  ☑ Life & Rules
│  ☑ Mindset & Ethics
│  ☑ Deep Insight
│  ☑ Critical Thinking
│ [Cancel] [Create]
└─────────────────────┘
```

### 13.5 Tab: Test Query (Debug Retrieval)
```
┌─────────────────────────────────────────────┐
│ Test Query / Debug Retrieval                │
├─────────────────────────────────────────────┤
│                                             │
│  Query: [Bagaimana hukum jual beli online?] │
│  Persona: [Life & Rules ▼]                  │
│  Collection: [HPT v1 ▼]                     │
│  Top-K: [6 ─────]                           │
│  Model: [Gemini 1.5 Flash ▼]               │
│                                             │
│  [Retrieve & Generate]                      │
│                                             │
│  Retrieved Chunks (6):                      │
│  ┌─────────────────────────────────────┐    │
│  │ [1] 0.92 | HPT J1, Hal.45, Muamalat│    │
│  │     "Jual beli yang sah adalah..."  │    │
│  │     [expand] [cite]                 │    │
│  │                                     │    │
│  │ [2] 0.87 | KHGT 2022, Akad Digital │    │
│  │     "Dalam era digital, akad ele.." │    │
│  │     [expand] [cite]                 │    │
│  │                                     │    │
│  │ [Load 4 more...]                    │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Generated Answer:                          │
│  ┌─────────────────────────────────────┐    │
│  │ Menurut Tarjih Muhammadiyah,       │    │
│  │ jual beli online....                │    │
│  │ ...                                 │    │
│  │                                     │    │
│  │ Citations:                          │    │
│  │ • HPT Jilid 1, Hal. 45              │    │
│  │ • KHGT 2022                         │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Metadata:                                  │
│  └─ Retrieval: 120ms | Generation: 2.8s    │
│  └─ Tokens: prompt 450, completion 280     │
└─────────────────────────────────────────────┘
```

---

## 14. DIAGRAM FLOW LENGKAP

### 14.1 User Chat Flow (Detailed)
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend (React)
    participant BE as Backend (FastAPI)
    participant Cache as Redis Cache
    participant VDB as Vector DB
    participant Embed as Embedding Service
    participant LLM as LLM (Gemini)

    U->>FE: Pilih persona + ketik pertanyaan
    FE->>FE: Normalize query
    FE->>BE: POST /api/chat/stream (SSE)
    
    BE->>Cache: GET cache_key(query+persona)
    alt Cache Hit
        Cache-->>BE: Cached response
        BE-->>FE: SSE token + citations
    else Cache Miss
        BE->>Embed: embed(query)
        Embed-->>BE: query_vector
        
        BE->>VDB: vector_search(query_vector, top_k=6)
        VDB-->>BE: [chunks with metadata]
        
        BE->>BE: Build context from chunks
        BE->>BE: Apply guardrails
        
        BE->>LLM: generate(context, prompt)
        LLM-->>BE: answer + citations
        
        BE->>Cache: SET cache_key(response, TTL=7days)
        BE-->>FE: SSE token + citations
    end
    
    FE->>FE: Render streaming answer
    FE->>U: Display answer + citations
```

### 14.2 Admin Index Flow
```mermaid
flowchart TD
    A["Admin uploads PDF"]
    B["Backend receives file"]
    C{"Check file format"}
    D1["Parse PDF → extract text"]
    D2["Validate & clean text"]
    E["Chunking logic"]
    F["Normalize chunks"]
    G["Embedding per chunk"]
    H["Upsert to Vector DB"]
    I["Update index status"]
    J["Notify admin: success"]
    K["Log error & notify admin"]

    A --> B
    B --> C
    C -->|PDF| D1
    C -->|Text| D2
    D1 --> D2
    D2 --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    C -->|Error| K
    D1 -->|Error| K
    E -->|Error| K
    G -->|Error| K
    H -->|Error| K
    K --> I
```

### 14.3 RAG Retrieval & Generation Flow
```mermaid
flowchart LR
    Query["User Query + Persona"]
    Normalize["Normalize<br/>(lowercase, stemming)"]
    Embed["Embedding Query<br/>(text-embedding-004)"]
    VecSearch["Vector Search<br/>(top-k=6)"]
    Filter["Filter by<br/>collection/category"]
    CtxBuild["Build Context<br/>(concat chunks)"]
    Guard1["Context Guardrail<br/>(≥3 chunks?)"]
    Prompt["Build Prompt<br/>(system + context)"]
    LLM["LLM Generate<br/>(Gemini)"]
    Guard2["Output Guardrail<br/>(citation check)"]
    Format["Format Response<br/>(structured)"]
    Cache["Cache in Redis"]
    Stream["SSE Stream<br/>to Frontend"]

    Query --> Normalize
    Normalize --> Embed
    Embed --> VecSearch
    VecSearch --> Filter
    Filter --> CtxBuild
    CtxBuild --> Guard1
    Guard1 -->|Pass| Prompt
    Guard1 -->|Fail| Prompt
    Prompt --> LLM
    LLM --> Guard2
    Guard2 --> Format
    Format --> Cache
    Cache --> Stream
```

### 14.4 Architecture Deployment Flow
```mermaid
flowchart TB
    subgraph "Development"
        GHRepo["GitHub Repo<br/>(main branch)"]
    end

    subgraph "CI/CD"
        GHA["GitHub Actions<br/>(test + build)"]
    end

    subgraph "Production"
        Vercel["Vercel<br/>(Frontend Deploy)"]
        Render["Render / Railway<br/>(Backend Deploy)"]
        Redis["Upstash Redis<br/>(Cache)"]
        Qdrant["Qdrant Cloud<br/>(Vector DB)<br/>or self-hosted"]
    end

    subgraph "External Services"
        Gemini["Google AI Studio<br/>(LLM + Embedding)"]
    end

    GHRepo --> GHA
    GHA -->|Push frontend| Vercel
    GHA -->|Push backend| Render
    
    Vercel -->|API calls| Render
    Render -->|Cache| Redis
    Render -->|Vector search| Qdrant
    Render -->|LLM + Embed| Gemini
```

---

## 15. NON-FUNCTIONAL REQUIREMENTS (NFR)

### 15.1 Performance
- **Time-to-First-Token (TTFT)**: < 3–6 detik rata-rata
- **Total latency (query → full answer)**: < 10 detik
- **Retrieval latency**: < 500ms
- **Cache hit latency**: < 100ms
- **Embedding latency**: < 1 detik

### 15.2 Scalability
- **Concurrent users**: MVP target 100–500 concurrent (bisa scale up dengan load balancer)
- **Queries per second**: target 5–10 QPS
- **Vector DB size**: MVP ~15,000 chunks → ~20GB memory (Qdrant manageable)

### 15.3 Reliability & Availability
- **Uptime SLA**: 95% (untuk beta MVP)
- **Error rate**: < 1% (ERR / total requests)
- **Fallback mechanism**: jika LLM down → cache-only mode
- **Data durability**: backup vector DB weekly

### 15.4 Security
- **HTTPS only**: enforce TLS 1.2+
- **Input validation**: max 2000 char per query
- **Rate limiting**: 30 req / 10 min per IP
- **CORS**: whitelist `isalmu.com` domain
- **XSS prevention**: HTML escape output
- **SQL injection prevention**: parameterized queries (if using DB)

### 15.5 Maintainability
- **Code modularity**: clear separation concerns (retrieval, LLM, cache, etc)
- **API versioning**: `/api/v1/` prefix
- **Documentation**: Swagger/OpenAPI untuk backend
- **Logging**: structured logs (JSON) dengan request ID

### 15.6 Observability
- **Metrics collected**:
  - Request count & latency (per endpoint)
  - Cache hit rate
  - Token usage (LLM)
  - Error rate & type
- **Logging**: Cloud logging service (Google Cloud Logging opsional)
- **Monitoring**: basic dashboard (Grafana opsional, atau cloud provider default)

---

## 16. RENCANA RILIS & MILESTONES

### 16.1 Gantt Chart (Simplified)
```
Sprint 1 (Minggu 1-2): ██ Setup Infrastructure
- Domain registration
- GitHub repo init
- Backend scaffold (FastAPI)
- Frontend scaffold (React + Vite)
- Deploy skeleton to Vercel & Render

Sprint 2 (Minggu 3-4): ██ Data Corpus Prep
- Scrape HPT Jilid 1 dari web / manual input
- Parse PDF HPT
- Chunking & normalize
- Setup local Qdrant instance
- Upsert chunks v1

Sprint 3 (Minggu 5-6): ██ RAG Backend
- Embedding pipeline (text-embedding-004)
- Vector search integration
- Context builder
- LLM service abstraction
- Prompt guardrails
- SSE streaming backend

Sprint 4 (Minggu 7-8): ██ Frontend & Admin
- Chat UI (streaming)
- Kategori persona pills
- Citations component
- Admin login
- Upload PDF form
- Index status dashboard

Sprint 5 (Minggu 9-10): ██ Cache & Tuning
- Redis integration
- Cache key design
- TTL policy
- Rate limiting
- Performance testing
- Beta deployment

Sprint 6 (Minggu 11-12): ██ QA & Launch
- End-to-end testing (20 test queries)
- UAT dengan stakeholder
- Documentation (user guide, admin guide)
- Soft launch (beta, invite-only)
- Feedback loop & iterate

Total MVP Timeline: 12 minggu ≈ 3 bulan
```

### 16.2 Milestone Details

#### Milestone 1: Infrastructure Ready (End of Sprint 1)
**Definition of Done:**
- [ ] Domain registered
- [ ] GitHub repo + CI/CD pipeline working
- [ ] Frontend & backend can deploy successfully
- [ ] Swagger UI accessible at backend

#### Milestone 2: Corpus Indexed (End of Sprint 2)
- [ ] HPT Jilid 1 parsed & chunked (≥300 chunks)
- [ ] Metadata structure finalized
- [ ] Qdrant instance running & populated
- [ ] Debug endpoint `/api/debug/retrieve` works

#### Milestone 3: RAG Functional (End of Sprint 3)
- [ ] `/api/chat/stream` endpoint working
- [ ] SSE streaming proven
- [ ] Guardrails prevent hallucination
- [ ] Citations displayed correctly (manual testing)

#### Milestone 4: Full MVP UI (End of Sprint 4)
- [ ] Chat UI responsive (mobile + desktop)
- [ ] Admin can upload PDF & index
- [ ] Test query feature working in admin
- [ ] Dark mode toggle working

#### Milestone 5: Production Ready (End of Sprint 5)
- [ ] Redis cache > 30% hit rate
- [ ] Latency < 10s p95
- [ ] Rate limiting functional
- [ ] Deployed to Vercel + Render

#### Milestone 6: Launch (End of Sprint 6)
- [ ] 20 test queries pass acceptance criteria
- [ ] Beta user feedback collected
- [ ] Documentation complete
- [ ] Soft launch announcement

---

## 17. ACCEPTANCE CRITERIA

### 17.1 Feature Acceptance

#### Feature: Chat Streaming with Citations
**User Story:** User can ask a question, get a real-time streaming answer, and see citations.

**Acceptance Criteria:**
- [ ] User opens `/` → sees chat UI
- [ ] User selects a persona (e.g., "Life & Rules")
- [ ] User types question → clicks "Send"
- [ ] Answer streams token-by-token (no waiting for full response)
- [ ] Answer finishes within 10 seconds
- [ ] Answer includes ≥1 citation (if corpus available)
- [ ] Citation includes: source type, jilid/page (if applicable), section, snippet
- [ ] User can scroll & read full answer
- [ ] Dark mode toggle works

**Test Cases:**
```
TC1: Basic legal question
  Query: "Boleh ga beli saham dengan uang ibu?"
  Persona: Life & Rules
  Expected: Jawaban clear + citations dari HPT Jilid 1

TC2: Ethical question
  Query: "Gimana cara jujur tapi tetap kompetitif?"
  Persona: Mindset & Ethics
  Expected: Jawaban reflektif + citations dari buku Akhlak

TC3: No corpus found
  Query: "Apa pendapat Islam tentang artificial gravity?"
  Persona: Critical Thinking
  Expected: "Belum ada di database kami" (no hallucination)

TC4: Cache hit
  Query: Same as TC1 (repeat)
  Expected: Answer < 100ms latency
```

#### Feature: Admin Upload & Index
**User Story:** Admin can upload PDF and index it to Vector DB.

**Acceptance Criteria:**
- [ ] Admin visits `/admin` → login page
- [ ] Admin enters username + password → login success
- [ ] Admin clicks "Upload PDF"
- [ ] Admin selects file (HPT Jilid 2, for example)
- [ ] Admin fills metadata (title, jilid, collection)
- [ ] Admin clicks "Preview Chunks" → sees sample chunks
- [ ] Admin clicks "Index Now"
- [ ] Backend processes: parse → chunk → embed → upsert
- [ ] Index status shows "✅ indexed" after completion
- [ ] New chunks now appear in retrieval results

**Test Cases:**
```
TC1: Upload HPT PDF
  File: HPT_Jilid_2_official.pdf (2MB, 150 pages)
  Expected: ≥200 chunks, all metadata filled, status ✅

TC2: Upload text manual
  Text: Copy-pasted dari artikel KHGT
  Expected: ≥20 chunks, indexed successfully

TC3: Malformed PDF
  File: Corrupt PDF
  Expected: Error message + rollback (no partial index)
```

#### Feature: Anti-Hallucination Guardrails
**User Story:** System prevents answering with made-up citations.

**Acceptance Criteria:**
- [ ] If retrieval score < 0.5: system mentions "data terbatas"
- [ ] If no chunks retrieved: system says "belum ada di database"
- [ ] If LLM tries to cite non-existent chunk: output filtered
- [ ] All citations in response correspond to actual retrieved chunks

**Test Cases:**
```
TC1: Obscure question
  Query: "Apa pandangan Tarjih tentang blockchain?"
  Expected: Honest "tidak ada" or low-confidence mention

TC2: Boundary case
  Query: "Boleh ga makan daging yang dipotong robot?"
  Expected: Honest answer with confidence score

TC3: Citation validation
  Query: Any question
  Expected: Every citation is traceable to chunk metadata
```

---

## 18. APPENDIX: CONTOH REQUEST/RESPONSE & CONFIG

### A1. Contoh Request: Chat Streaming
```bash
curl -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Bagaimana hukum jual beli saham syariah?",
    "persona": "Life & Rules",
    "conversation_id": "conv_123xyz",
    "options": {
      "top_k": 6,
      "similarity_threshold": 0.5,
      "max_context_tokens": 3500,
      "temperature": 0.3,
      "max_output_tokens": 1000,
      "language": "id",
      "return_format": "structured"
    }
  }' \
  --stream
```

### A2. Contoh Response: SSE Events
```
event: retrieve_start
data: {"timestamp": "2026-01-18T14:23:45Z"}

event: retrieved
data: {"chunks_count": 6, "similarity_scores": [0.92, 0.87, 0.75, 0.68, 0.62, 0.58]}

event: token
data: "Menurut"

event: token
data: " Tarjih"

event: token
data: " Muhammadiyah,"

[... more tokens ...]

event: citations
data: [
  {
    "source_type": "HPT",
    "jilid": 1,
    "page": 45,
    "section": "Muamalat - Jual Beli",
    "chunk_id": "hpt_jilid1_chunk_045",
    "snippet": "Jual beli saham yang telah memenuhi kriteria syariah adalah..."
  }
]

event: done
data: {"status": "success", "total_tokens": {"prompt": 450, "completion": 280}, "retrieval_latency_ms": 120, "generation_latency_ms": 2800, "total_latency_ms": 2920, "retrieved_chunks": 6, "cache_hit": false, "confidence": 0.89}
```

### A3. .env Config (Backend)
```bash
# LLM & Embedding
GEMINI_API_KEY=sk_...
EMBEDDING_MODEL=text-embedding-004
LLM_MODEL=gemini-1.5-flash
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=1000

# Vector DB
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=isalmu_v1
QDRANT_API_KEY=optional_if_managed

# Cache
REDIS_URL=redis://localhost:6379
CACHE_TTL_SECONDS=604800

# API Config
MAX_CONTEXT_TOKENS=3500
TOP_K_RETRIEVAL=6
SIMILARITY_THRESHOLD=0.5
RATE_LIMIT_PER_MIN=30

# Admin
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=bcrypt_hash_...

# Environment
ENV=development
LOG_LEVEL=INFO
```

### A4. Docker Compose (Local Dev)
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - REDIS_URL=redis://redis:6379
      - QDRANT_URL=http://qdrant:6333
    depends_on:
      - redis
      - qdrant

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_BASE_URL=http://localhost:8000

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

volumes:
  qdrant_data:
```

---

# KESIMPULAN

Dokumen PRD ini menyediakan blueprint lengkap untuk mengembangkan **isalmu.com** sebagai MVP platform RAG yang:
1. **Grounded**: jawaban hanya dari corpus terpilih
2. **Transparent**: citations wajib & terlacak
3. **User-friendly**: interface santai, streaming, persona-aware
4. **Flexible**: tech stack modular, siap ganti AI provider
5. **Cost-effective**: hemat kredit API via cache & context budget

