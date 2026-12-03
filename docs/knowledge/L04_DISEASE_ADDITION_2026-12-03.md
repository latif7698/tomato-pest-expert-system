# Penambahan lima penyakit pembanding L04, 2026-12-03

Snapshot `l04-2026-12-03-v2` menambah lima penyakit pembanding ke lima hama pada `l04-2026-11-08-v1`. Dasar keputusan: D-25 sampai D-28 di [DECISION_LOG](../decisions/DECISION_LOG.md). Status `reviewed`/`verified` mengikuti D-17: sumber diperiksa manusia, bukan validasi pakar, diagnosis pasti, atau bukti akurasi lapangan.

Pemeriksa: pengguna (D-21). Persetujuan atas draf dan tujuh keputusan diberikan 2026-12-03.

## Jejak versi

| Artefak | SHA-256 | Keterangan |
| --- | --- | --- |
| [Snapshot v1 (arsip)](../../data/verified/archive/knowledge_verified_l04-2026-11-08-v1.json) | `45d775c29a7fa02c594cf988d1c6cca7a2169e1ee98dc3bb45538e43c9f8d1a5` | Salinan byte-identik dari berkas yang diaudit 2026-11-08; dijaga oleh tes. Digest kanonis DB: `196f15bd42adc6608f38af66692880961ac72afc0c5e7939a33de919d5e5e75f`. |
| [Snapshot v2 (aktif)](../../data/verified/knowledge_verified.json) | `bc748f6593d2208b44c4bbe43a828f2c56e07329612a9d4dd703e90c9a1c84b5` | Digest kanonis DB: `fe8ba1b7e93358a3108002a2143368d80a65e14ed3dbdee93575c40edc341bb8`. |
| [Draf penyakit](../../data/review/l04_disease_candidates_2026-12-03.json) | `fa46806d138e803aeb2735fc16f2c69a4c02779dee65c6fb39d9755ef8e715a9` | Jejak draf; angka MB/MD dan kandidat sumber. |

## Isi tambahan

| Penyakit | Gejala (CF pakar = MB−MD) | Sumber deskripsi |
| --- | --- | --- |
| P1 Busuk (*Phytophthora infestans*) | G1 0.8, G2 0.2, G3 0.4 | SRC-08 |
| P2 Bercak (*Alternaria solani*, sumber: *A. linariae*) | G3 0.6, G4 0.4, G5 0.2 | SRC-09 |
| P4 Layu Bakteri (*Ralstonia solanacearum*) | G8 0.8, G9 0.4, G10 0.4, G11 0.2 | SRC-10 |
| P6 Kapang Daun (*Fulvia fulva*, sumber: *Passalora fulva*) | G15 0.6, G16 0.6, G17 0.2 | SRC-11 |
| P8 Tomato Mozaik Virus (TMV) | G21 0.8, G22 0.6, G23 0.2 | SRC-12 |

Total snapshot v2: 10 hama dan penyakit, 24 gejala, 27 relasi positif, 11 sumber. Lima hama, 10 gejala, 11 relasi, dan sumber SRC-01 sampai SRC-07 tidak berubah. Penanganan (`handling`) kosong untuk semua entri; solusi P1 pada Tabel V L04 tidak dimasukkan.

## Sumber baru

| ID | Sumber | Locator yang dibaca |
| --- | --- | --- |
| SRC-08 | [Late Blight, Cornell Vegetables](https://www.vegetables.cornell.edu/crops/tomatoes/late-blight/) | Introduction, Causal Agent, Symptoms, How the pathogen spreads |
| SRC-09 | [Early Blight of Tomato, NC State Extension](https://content.ces.ncsu.edu/early-blight-of-tomato) (rev. 2025-04-24) | Pathogen, Host Parts Affected, Identification, Favorable Environmental Conditions |
| SRC-10 | [Bacterial Wilt of Tomato, NC State Extension](https://content.ces.ncsu.edu/bacterial-wilt-of-tomatoes) (rev. 2025-04-24) | Pathogen, Distribution and Host Range, Symptoms |
| SRC-11 | [Tomato, Leaf Mold, UMass Extension](https://www.umass.edu/agriculture-food-environment/vegetable/fact-sheets/tomato-leaf-mold) (2013-01-14) | Pendahuluan, Identification, Life Cycle |
| SRC-12 | [Tobamoviruses that affect tomato, NC State Extension](https://content.ces.ncsu.edu/tobamoviruses-that-affect-tomato-tmv-tomv-tobrfv) (2024-01-10) | General Information, Pathogen, Host Plants, Symptoms and Signs, Disease Cycle |

Halaman leaf mold UMN mengembalikan 403 dan tidak dipakai. Deskripsi adalah parafrasa ringkas dalam bahasa Indonesia dan dibaca dari halaman pada 2026-12-03. Sumber ini tidak mengonfirmasi hubungan gejala–penyakit maupun bobot L04.

## Keputusan pemeriksa atas tujuh temuan (D-26)

| No | Temuan | Keputusan | Dimuat di |
| --- | --- | --- | --- |
| 1 | Nama P8: TMV pada sumber berarti *tobacco* mosaic virus; *tomato* mosaic virus = ToMV | Nama Tabel I L04 dipakai; perbedaan dijelaskan | Deskripsi P8 |
| 2 | P2–G5 bertentangan dengan SRC-09 (early blight terutama pada daun bawah) | Dipertahankan menurut Tabel IV; konflik dicatat | Deskripsi P2, D-26 |
| 3 | P1–G2 dan P1–G3 tidak disebut SRC-08 | Dipertahankan; bersandar pada L04 saja | Deskripsi P1, D-26 |
| 4 | P4–G11 tidak disebut SRC-10 | Dipertahankan; bersandar pada L04 saja | Deskripsi P4, D-26 |
| 5 | P6–G16: Tabel II "ungu kehijauan" vs sumber "hijau zaitun" | Label tetap menurut Tabel II (D-14); deskripsi mengikuti sumber | Label G16, deskripsi P6 |
| 6 | Ejaan G3 "konsektrik" | Diperbaiki menjadi "konsentrik"; teks asli dicatat | Label G3, `source_locator` P1–G3 dan P2–G3 |
| 7 | P6 menekankan rumah kaca berkelembapan tinggi | P6 tetap masuk; batas ditulis (pola D-20) | Deskripsi P6 |

## Butir yang masih terbuka

- 16 angka MB/MD baru dicocokkan secara mekanis dengan teks konversi `jurnal_l04.md` (16 diperiksa, 0 selisih). Pencocokan manusia ke PDF resmi untuk P1, P2, P4, P6, P8 dan label G1–G22 belum tercatat.
- Locator "hal. cetak 454" untuk aturan P1–P8 disimpulkan dari urutan baris Tabel IV. Hal. 454 untuk P9 dan P10 sudah diaudit 2026-11-08; baris P1–P8 berada sebelum keduanya, tetapi nomor halaman pada PDF belum dikonfirmasi.
- Kesetaraan nama (L04 "A. solani", "Fulvia fuva", "Rolstonia", "Mozaik") dengan nama pada sumber berbahasa Inggris tidak dibuktikan sumber.
- Skala keyakinan pengguna belum divalidasi. Belum ada kasus berlabel pakar atau evaluasi akurasi (B-12). Klarifikasi penulis L04 ditunda (D-16).
- P3, P5, P7 tidak dimasukkan karena pengguna memilih lima penyakit. Hanya P3 yang memuat relasi negatif (G6); relasi P5 dan P7 semuanya positif.
