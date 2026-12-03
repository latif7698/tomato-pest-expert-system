# Laporan konteks proyek untuk Antigravity

Dibuat 2026-12-03 dari pembacaan folder proyek. Sumber kebenaran tetap dokumen di `docs/`; laporan ini ringkasan. Bila ada konflik, ikuti `docs/decisions/DECISION_LOG.md` dan `docs/scrum/BOARD.md`.

> **Pembaruan 2026-12-03 (B-17, D-25 sampai D-28).** Snapshot aktif kini `l04-2026-12-03-v2`: **10 kelas** (5 hama P9, P10, P12, P13, P14 + 5 penyakit pembanding P1, P2, P4, P6, P8), 24 gejala, 27 relasi positif, 11 sumber. v1 (`l04-2026-11-08-v1`) tak berubah dan diarsipkan di `data/verified/archive/`. `domain` = `tomato_pests_and_diseases`, pest punya `category` (`hama`/`penyakit`), migrasi `0002`, seed mengimpor v1 lalu v2, `render.yaml` dipin ke v2 (belum dideploy). Angka "lima hama, 10 gejala, 11 relasi" dan "82 tes" di bagian bawah adalah keadaan sebelum B-17; keadaan terkini: 91 tes lulus lokal (termasuk PostgreSQL 17 Docker), B-17 berstatus **Review**. Batas: sistem hanya membandingkan 10 kelas itu, bukan seluruh penyakit tomat; P11, P3, P5, P7 di luar dataset. Detail dan butir pemeriksaan manusia yang masih terbuka: `docs/knowledge/L04_DISEASE_ADDITION_2026-12-03.md`. Jalankan tes dengan variabel `KNOWLEDGE_*` dan `DATABASE_*` di-unset agar tes API tidak terpengaruh lingkungan.

## 1. Ringkasan

Sistem pakar web untuk mengidentifikasi **dugaan hama** tanaman tomat. Pengguna memilih gejala dan tingkat keyakinan pengamatan. Sistem menghitung Certainty Factor (CF) positif per hama, lalu menampilkan peringkat, penanda seri, jejak hitung (trace), dan sumber. Ini tugas kuliah Kecerdasan Buatan (semester 5), bukan produk lapangan.

Batas klaim (wajib dipatuhi di kode, UI, dan teks):
- CF **bukan** akurasi, probabilitas terkalibrasi, atau diagnosis pasti.
- `verified` berarti sumber diperiksa manusia (pengguna sendiri, Asep Abdul Latip, 2026-11-08) menurut D-17. Itu **bukan** validasi pakar.
- Belum ada kasus berlabel pakar, bukti akurasi, atau kelayakan lapangan.
- Skala keyakinan pengguna (0.25/0.5/0.75/1.0) keputusan desain, belum divalidasi.

## 2. Stack dan perintah

Python 3.12, FastAPI 0.141.1, Pydantic 2.13.4, Uvicorn, SQLAlchemy 2.0.57, Alembic, psycopg 3. UI HTML/CSS/JS tanpa framework. Uji browser memakai Playwright (Node 22). CI memakai GitHub Actions. Target deploy Render (native Python) dengan Neon PostgreSQL.

```bash
python -m pytest tests -q          # terakhir tercatat 82 lulus di CI (1 tes PostgreSQL butuh TEST_DATABASE_DIRECT_URL)
ruff check app tests migrations
KNOWLEDGE_MODE=verified uvicorn app.main:app      # buka http://127.0.0.1:8000/
npm run test:browser:verified      # server verified harus jalan; npm run test:browser untuk demo
alembic upgrade head && python -m app.db.seed     # hanya untuk backend postgres, pakai DATABASE_DIRECT_URL
```

Konfigurasi lewat env: `KNOWLEDGE_MODE` (demo|verified, default demo), `KNOWLEDGE_BACKEND` (json|postgres, default json), `KNOWLEDGE_VERSION` (wajib untuk postgres, saat ini `l04-2026-11-08-v1`), `DATABASE_URL` (pooled), `DATABASE_DIRECT_URL` (migrasi/seed).

## 3. Arsitektur kode

| Berkas | Peran |
| --- | --- |
| `app/services/cf_engine.py` | Mesin CF murni, tanpa I/O atau server. `calculate_cf(knowledge, observations)` mengembalikan `CFResult`. |
| `app/services/knowledge_loader.py` | Memuat JSON dari direktori mode terpilih; gagal tertutup, tanpa fallback ke demo. |
| `app/services/consultation_service.py` | Memetakan hasil engine ke kontrak HTTP (`list_symptoms`, `get_pest`, `consult`). `handling` hanya tampil di mode verified. |
| `app/schemas/knowledge.py` | Model Pydantic strict/frozen dan pemeriksaan integritas (ID unik, referensi, duplikat aturan, `cf_expert` 0..1 dan finite, status sesuai mode). |
| `app/schemas/consultation.py` | Skema request/response API. |
| `app/api/routes.py` | `GET /healthz`, `GET /symptoms`, `GET /pests/{id}`, `POST /consultations`. Tipis, error terkontrol. |
| `app/main.py` | `create_app`, melayani `static/`, handler error (422 `invalid_input`, dll.). |
| `app/config.py` | Membaca env sekali; menolak kombinasi tidak sah. |
| `app/db/{models,store,seed}.py` | Tabel snapshot pengetahuan, impor tak dapat ditimpa (SHA-256 kanonis), baca versi terpin, simpan konsultasi anonim. |
| `migrations/versions/0001_reviewed_knowledge.py` | Migrasi Alembic tunggal. |
| `app/static/` | `index.html`, `js/{api,consultation,result}.js`, `css/styles.css`. |
| `data/{demo,verified,review,evaluation}/` | Data dipisah per status. Lihat bagian 5. |
| `tests/` | Unit (CF, loader, data L04, verified), API, database, smoke PostgreSQL, dua skrip browser (`.cjs`). |

## 4. Metode CF (kontrak)

- Per aturan cocok: `support = cf_expert × cf_user`.
- Gabungan per hama, mulai 0: `after = before + support × (1 − before)`. Tanpa pembulatan antar langkah; bulatkan hanya untuk tampilan.
- Hanya dukungan positif. Gejala tidak dipilih bukan bukti negatif. Hama tanpa dukungan tidak ditampilkan.
- Tanpa dukungan sama sekali: `status = "no_support"`, `candidates = []`. Permintaan kosong valid (200).
- Gejala duplikat, ID asing, atau `cf_user` di luar skala: ditolak (`ValueError` di engine, 422 di API).
- Peringkat kompetisi: seri (selisih ≤ `1e-12`) berbagi `rank` dan `is_tied = true`. Urutan ID hanya untuk tampilan.
- Trace diurutkan per `pest_id`, lalu `symptom_id`. Tiap langkah memuat `cf_expert`, `cf_user`, `support`, `before`, `after`, `source_id`, `source_locator`.
- Contoh uji: `0.8×1.0` lalu `0.6×0.5` menghasilkan `0.86`.

## 5. Data pengetahuan

Mode `demo` (`data/demo/knowledge_demo.json`) sintetis, diberi label demo, tidak boleh dianggap nyata. Mode `verified` (`data/verified/knowledge_verified.json`, versi `l04-2026-11-08-v1`) berasal dari artikel L04 (SRC-01, Jurnal JEPIN Untan) plus lima sumber deskripsi.

| Hama | Gejala yang dimodelkan (cf_expert) |
| --- | --- |
| P9 Nematoda Akar | G23 (0.8), G24 (0.8) |
| P10 Penggerek Daun | G25 (0.8), G26 (0.4) |
| P12 Lalat Buah | G30 (0.8), G31 (0.4), G32 (0.6) |
| P13 Ulat Grayak | G31 (0.4), G34 (0.4) |
| P14 Ulat Tanah | G36 (0.8), G37 (0.8) |

Totalnya lima hama, 10 gejala, 11 relasi. `cf_expert = MB − MD` dari Tabel IV artikel (hlm. cetak 454–455).

Yang sengaja **tidak** masuk dataset:
- P11 Kepik Tomat ditahan (D-19): sumber lain menyebutnya terutama predator.
- Enam relasi bernilai negatif (MB−MD < 0) tidak dimodelkan (D-11).
- Aturan AND di artikel (R9–R14) diuraikan per gejala (D-12). Ini tafsir proyek, bukan replikasi artikel; skor bisa berbeda dari artikel.
- `handling` (penanganan) kosong karena belum ada sumber yang dipilih.
- Berkas review (`data/review/*`) adalah jejak audit, bukan input aplikasi.

Larangan dari `AGENTS.md`: jangan mengarang hama, gejala, bobot, sumber, atau rekomendasi penanganan; jangan memuat data demo secara diam-diam di mode verified.

## 6. Persistensi PostgreSQL (Sprint 4, D-23/D-24)

- Default tetap JSON. Backend postgres hanya untuk mode verified dengan versi eksplisit; tidak ada fallback ke JSON bila DB atau snapshot hilang/berubah (digest dicek saat baca).
- Impor snapshot tak dapat ditimpa. Konten berubah berarti versi baru plus audit baru.
- `POST /consultations` menyimpan observasi dan hasil secara anonim (tanpa akun/IP/nama). Gagal simpan menghasilkan 503 `storage_unavailable`. Tidak ada endpoint riwayat publik.
- `/healthz` mengecek DB bila backend postgres aktif (503 bila gagal).
- Proses web tidak menjalankan migrasi. Migrasi dan seed produksi adalah langkah operator terpisah dengan URL direct.
- `render.yaml`: plan `free`, `autoDeployTrigger: checksPass`, health check `/healthz`, `DATABASE_URL` rahasia (`sync: false`).
- CI (`.github/workflows/ci.yml`): job `python` (Ruff, Alembic, seed, pytest di PostgreSQL 17 terisolasi) dan job `browser` (verified JSON).

## 7. Status pekerjaan (per BOARD.md dan WORK_LOG.md)

| Status | Item |
| --- | --- |
| Done | B-01–B-11, B-14. CI PR #3 lulus: 82 tes Python, Ruff, browser verified, migrasi/impor PostgreSQL terisolasi. |
| In Progress | B-13 (selaraskan dokumen akhir; menunggu B-12). B-15 (deploy): Neon dan Render **belum dibuat**, belum ada deploy produksi. |
| Ready | B-16: tetapkan kebijakan retensi dan job pembersihan catatan konsultasi sebelum layanan dibuka umum. |
| Blocked | B-12: evaluasi terhadap kasus berlabel pakar. Tidak ada kasus nyata. Protokol di `docs/testing/DOMAIN_EVALUATION_PROTOCOL.md`, template di `data/evaluation/cases_template.csv`. |

Git: branch `main`, HEAD `29863c7` (merge PR #3). Perubahan lokal belum di-commit: `.gitignore`. Berkas laporan ini juga baru.

## 8. Batas dan risiko yang perlu diketahui

1. **Kesetaraan nama**: padanan nama ilmiah L04 dan nama umum Indonesia (mis. "Penggerek Daun", "Ulat Grayak") tidak dibuktikan sumber berbahasa Inggris. Flag tetap di draf.
2. **Metode artikel**: klarifikasi ke penulis tentang persamaan (2), penggabungan CF negatif, makna AND, Tabel III, dan asal MB/MD ditunda (D-16). Jangan klaim hasil sama dengan artikel (90% di artikel tidak boleh dipakai sebagai akurasi sistem ini).
3. **Retensi data**: jangan buka layanan umum dengan pencatatan konsultasi sebelum B-16 selesai.
4. **Free tier**: Render dapat menidurkan layanan; Neon/Render punya kuota dan bisa berbayar.
5. **Lingkungan**: sandbox sebelumnya gagal meluncurkan Chromium dan bind localhost; tes browser lulus di WSL pengguna dan di CI.
6. **Rahasia**: ada `.env` lokal (hanya nama variabel yang dicek, nilai tidak dibaca). `.gitignore` mengabaikan `.env` dan `.env.*`. Jangan menampilkan, menyalin, atau commit isinya.
7. **Pengecualian `.gitignore`**: baris terakhir `.env.example` meniadakan `!.env.example` di atasnya. Perilakunya perlu diperiksa bila `.env.example` ingin dilacak.
8. **Folder `docs/result claude/` dan `docs/myresult/`** berisi keluaran audit/prompt sesi AI sebelumnya dan catatan pengguna. Itu bahan sejarah, bukan sumber utama. Versi terkini ada di `docs/knowledge/`.

## 9. Aturan kerja untuk agen

- Baca dulu: `docs/product/SCOPE.md`, `docs/decisions/DECISION_LOG.md`, `docs/scrum/BOARD.md`, sprint aktif (`SPRINT_04.md`).
- Kerjakan hanya yang diminta; jaga pekerjaan yang ada. Pisahkan CF engine dari API, UI, dan data.
- Jalankan uji relevan sebelum menyatakan selesai; jangan menulis PASS tanpa eksekusi. Perbarui `BOARD.md` dan `WORK_LOG.md` berdasarkan bukti.
- Jangan deploy, commit, atau push tanpa instruksi pengguna. Jangan memasukkan `.venv`, cache, atau rahasia ke Git.
- Perubahan keputusan harus menyebut alasan, bukti, dan dampaknya pada kontrak, backlog, dan pengujian (tambahkan baris D-xx baru, jangan menimpa).
- Bahasa dokumen dan UI: Indonesia.

## 10. Peta dokumen

- Produk: `docs/product/{SCOPE,REQUIREMENTS}.md`
- Arsitektur: `docs/architecture/{OVERVIEW,PROJECT_STRUCTURE,API_CONTRACT,POSTGRES_DEPLOYMENT}.md`
- Metode: `docs/method/CERTAINTY_FACTOR.md`
- Pengetahuan: `docs/knowledge/{KNOWLEDGE_SPEC,SOURCE_REGISTER,VERIFICATION_CHECKLIST,L04_*}.md`, `data/README.md`
- Mutu: `docs/testing/{TEST_PLAN,ACCEPTANCE_CRITERIA,DOMAIN_EVALUATION_PROTOCOL}.md`
- Kerja: `docs/scrum/{PRODUCT_BACKLOG,BOARD,SPRINT_01..04,WORK_LOG}.md`, `docs/decisions/DECISION_LOG.md`, `docs/handoff/IMPLEMENTATION_HANDOFF.md` (catatan sejarah Sprint 1)

## 11. Langkah berikutnya yang masuk akal

1. B-16: tulis kebijakan retensi dan job penghapusan catatan konsultasi.
2. B-15: buat Neon dan Render, jalankan migrasi dan seed terkontrol, cek `/healthz` serta alur UI di URL publik. Perlu kredensial dari pengguna.
3. B-12: kumpulkan kasus berlabel pakar independen, lalu evaluasi sesuai protokol.
4. B-13: selaraskan dokumen akhir setelah B-12 dan B-15.
