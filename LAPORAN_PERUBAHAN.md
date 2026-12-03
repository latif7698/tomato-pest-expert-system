# Laporan Pengerjaan Perubahan Sistem Pakar Tomat (Snapshot v2)

**Tanggal:** 2026-12-03  
**Versi Basis Pengetahuan:** `l04-2026-12-03-v2` (menggantikan `l04-2026-11-08-v1` sebagai versi aktif; arsip `v1` tetap tersimpan)  
**Domain:** Hama dan Penyakit Pembanding Tanaman Tomat (*Certainty Factor*)

---

## 1. Latar Belakang Perubahan

Pada versi awal (`v1`), sistem hanya memuat **5 kelas hama** tanaman tomat dari artikel L04 (Adellia dkk., 2022, *JEPIN*). Dalam diskusi bimbingan muncul pertanyaan penting: di lapangan gejala yang terlihat bisa saja berasal dari **penyakit** (virus, bakteri, jamur), bukan hanya hama, dan gejala antar-keduanya sering tumpang tindih.

Untuk menjawab kebutuhan tersebut tanpa membuat ruang kelas terlalu besar, dilakukan perluasan terkontrol pada versi `v2` dengan menambahkan **5 penyakit pembanding** dari sumber L04 yang sama, sehingga total basis pengetahuan menjadi **10 kelas (5 hama + 5 penyakit), 24 gejala, dan 27 relasi positif**.

---

## 2. Kelas yang Ditambahkan dan Alasannya

Lima penyakit yang dipilih dari Tabel I dan Tabel IV L04 adalah penyakit yang seluruh relasi `cf_expert = MB − MD` bernilai positif (`> 0`), mewakili ragam agen penyebab, serta menunjukkan tumpang tindih gejala:

| Kode | Nama (L04) | Kategori / Agen | Gejala & Bobot (`MB − MD`) | Alasan Pembanding |
| --- | --- | --- | --- | --- |
| **P1** | Busuk (*Phytophthora infestans*) | Penyakit (Oomycete/Jamur) | `G1` (0.8), `G2` (0.2), `G3` (0.4) | Kasus utama di contoh hitung L04; berbagi `G3` dengan P2 |
| **P2** | Bercak (*Alternaria solani*) | Penyakit (Jamur) | `G3` (0.6), `G4` (0.4), `G5` (0.2) | Memperlihatkan kompetisi peringkat via gejala `G3` yang sama |
| **P4** | Layu Bakteri (*Ralstonia solanacearum*) | Penyakit (Bakteri) | `G8` (0.8), `G9` (0.4), `G10` (0.4), `G11` (0.2) | Mewakili agen bakteri dengan gejala layu bertahap |
| **P6** | Kapang Daun (*Fulvia fulva*) | Penyakit (Jamur) | `G15` (0.6), `G16` (0.6), `G17` (0.2) | Pembanding bercak daun terhadap hama Penggerek Daun (`P10`) |
| **P8** | Tomato Mozaik Virus (TMV) | Penyakit (Virus) | `G21` (0.8), `G22` (0.6), `G23` (0.2) | Mewakili agen virus; berbagi gejala `G23` (*Tanaman kerdil*) dengan hama Nematoda Akar (`P9`) |

### Yang Sengaja Tidak Dimasukkan
- **P11 Kepik Tomat (*Nesidiocoris tenuis*):** Tetap ditahan di arsip tinjauan (**D-19**) karena literatur entomologi (`SRC-04`) menilainya terutama sebagai serangga **predator** dengan dampak beragam pada tomat, bukan hama mutlak.
- **P3, P5, P7:** Tidak dimasukkan untuk menjaga batas 5 penyakit tambahan (`P3` juga memiliki satu relasi bernilai negatif pada `G6`).
- **Relasi negatif (`MB − MD < 0`):** Tetap tidak dimodelkan sesuai kontrak CF positif proyek (**D-11**).

---

## 3. Audit Sumber dan Catatan Kritis Data

Setiap penyakit baru dilengkapi deskripsi parafrasa berbahasa Indonesia dari sumber ekstensi pertanian bereputasi (`SRC-08` s.d. `SRC-12`: Cornell Vegetables, NC State Extension, UMass Extension), bukan dari ingatan model AI. Dari audit sumber tersebut, beberapa temuan dicatat secara transparan (**D-26**):

1. **Penamaan P8:** Mengikuti Tabel I L04 (`Tomato Mozaik Virus (TMV)`), dengan penjelasan di deskripsi mengenai perbedaan *Tobacco mosaic virus* (TMV) dan *Tomato mosaic virus* (ToMV) pada literatur virologi.
2. **Konflik `P2–G5`:** L04 memberi bobot `0.2` untuk serangan pada daun/buah muda, sedangkan `SRC-09` menyebut *early blight* umumnya dimulai pada daun lebih tua/bawah. Bobot dipertahankan sesuai L04 dan konflik dicatat pada deskripsi serta log keputusan.
3. **Gejala yang hanya bersandar pada L04:** `P1–G2` (bau busuk), `P1–G3` (bercak hitam konsentrik), dan `P4–G11` (akar adventif) dipertahankan sesuai Tabel IV L04, namun dicatat bahwa sumber deskripsi (`SRC-08`, `SRC-10`) tidak menyebutkannya (dan `SRC-09` mengaitkan bercak konsentris dengan *early blight*/P2).
4. **Konteks lingkungan P6:** `SRC-11` menekankan kondisi rumah kaca berkelembapan tinggi sehingga relevansinya untuk lahan terbuka di Indonesia dicatat sebagai keterbatasan.
5. **Koreksi ejaan `G3`:** Teks Tabel II L04 tertulis `"konsektrik"`, diperbaiki menjadi `"konsentrik"` pada label UI dengan catatan asal teks di `source_locator`.
6. **Penanganan (`handling`):** Tetap dikosongkan (`null`) untuk seluruh kelas demi konsistensi (solusi pada Tabel V L04 hanya tersedia untuk P1).

---

## 4. Perubahan Teknis yang Dilakukan

- **Mesin CF (`app/services/cf_engine.py`):** Tidak diubah; tetap terpisah dari API, UI, dan data domain.
- **Skema & Validasi (`app/schemas/knowledge.py`, `app/schemas/consultation.py`):** Menambahkan dukungan domain `tomato_pests_and_diseases` dan field `category` (`hama` / `penyakit`) yang diekspos pada `GET /pests/{id}`.
- **Basis Data & Migrasi (`migrations/versions/0002_pest_category_domain.py`, `app/db/`):** Menambahkan kolom `domain` dan `category`; hash kanonis `v1` tetap terjaga (tidak tertimpa) dan `v2` dapat diimpor secara idempoten.
- **Antarmuka Pengguna (`app/static/`):** Memperbarui judul, catatan cakupan batas (10 kelas), serta label kategori (*Hama* / *Penyakit pembanding*) pada kartu hasil.
- **Konfigurasi & Dokumentasi:** Mem-pin `KNOWLEDGE_VERSION=l04-2026-12-03-v2` pada `.env.example` dan `render.yaml`; memperbarui `DECISION_LOG.md` (`D-25`–`D-28`), `SCOPE.md`, `SOURCE_REGISTER.md`, `BOARD.md`, `WORK_LOG.md`, serta menambahkan `docs/knowledge/L04_DISEASE_ADDITION_2026-12-03.md`.

---

## 5. Batas Klaim Sistem

- **Nilai CF bukan akurasi atau diagnosis pasti:** Nilai CF hanya menunjukkan tingkat dukungan model terhadap kandidat dalam basis pengetahuan berdasarkan gejala yang dipilih pengguna.
- **Status `verified` bukan validasi pakar lapangan:** Status `verified` berarti aturan dan sumber telah diperiksa manusia terhadap rujukan tertulis (**D-17**), bukan validasi dari pakar agronomi independen.
- **Cakupan terbatas:** Sistem hanya membandingkan **10 kelas** di dalam basis pengetahuan; penyakit lain dan kekurangan nutrisi berada di luar cakupan. Evaluasi akurasi dengan kasus berlabel pakar independen (**B-12**) masih terbuka.

---

## 6. Status Pengujian dan Tindak Lanjut

Pengujian di lingkungan lokal (WSL/Docker lokal sebelum push ke GitHub) dilaporkan lulus seluruhnya:
- `pytest`: **90 lulus, 1 dilewati** (tes PostgreSQL nyata); dengan container PostgreSQL 17 lokal: **91 lulus**.
- `ruff check app tests migrations`: bersih tanpa galat.
- Uji browser Playwright (`npm run test:browser:verified` dan `npm run test:browser`): lulus.
- Migrasi skema `0001` → `0002` dan seed `v1` + `v2`: lulus dan idempoten.

**Tindak lanjut:**
1. Push perubahan ke GitHub agar **GitHub Actions CI** berjalan.
2. Konfirmasi pencocokan baris `P1–P8` dan halaman cetak 454 pada PDF resmi L04, serta kelengkapan nama pemeriksa pada `SRC-08`–`SRC-12`.
3. Menjalankan `alembic upgrade head` dan `python -m app.db.seed` pada database PostgreSQL produksi sebelum mengaktifkan deployment Render.
