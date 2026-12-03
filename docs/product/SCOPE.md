# Scope produk

## Tujuan dan batas

Pengguna memilih gejala tanaman tomat yang diamati dan tingkat keyakinan pengamatannya. Sistem menghitung dukungan CF positif untuk tiap hama atau penyakit pembanding yang memiliki aturan terverifikasi atau, dalam mode demo, aturan sintetis yang diberi label jelas. Keluaran berupa dugaan berperingkat, detail perhitungan, informasi hama/penyakit, dan sumber yang tersedia. Hasil tidak memastikan penyebab dan tidak menilai akurasi sistem.

**Cakupan kelas (D-25):** mode verified membandingkan **10 kelas** dari L04: 5 hama (Nematoda Akar, Penggerek Daun, Lalat Buah, Ulat Grayak, Ulat Tanah) dan 5 penyakit pembanding (Busuk, Bercak, Layu Bakteri, Kapang Daun, Tomato Mozaik Virus). Sistem **bukan** pembanding seluruh penyakit tomat. Kekurangan nutrisi, Kepik Tomat (P11, ditahan karena sumber menilainya terutama predator, D-19), penyakit L04 lain (P3, P5, P7), dan penyakit di luar L04 tetap di luar cakupan. Nilai CF tetap bukan akurasi, probabilitas terkalibrasi, atau diagnosis pasti (D-06). Aturan AND pada L04 tetap diuraikan per gejala (D-12) dan relasi negatif tidak dihitung (D-11).

MVP mencakup beranda, daftar gejala, formulir konsultasi, perhitungan CF, peringkat dan hasil seri, trace, informasi hama/penyakit serta sumber, penanda mode, versi pengetahuan, dan kategori kelas, serta penanganan input salah dan hasil tanpa dukungan.

Di luar MVP: foto/CNN, chatbot, IoT, training ML, login, dashboard admin, database, dan riwayat permanen. Penyimpanan pengetahuan awal direncanakan sebagai JSON. Tidak ada klaim kelayakan penggunaan lapangan sebelum verifikasi pengetahuan dan evaluasi kasus berlabel pakar.

**Pengembangan pasca-MVP (D-23/D-24):** mode verified dapat membaca snapshot berversi dari PostgreSQL dan mencatat input/hasil konsultasi anonim. Tidak ada endpoint riwayat publik atau fitur admin. Pengujian/operasi Neon dan Render terpisah dari MVP semula; daftar tugas ada pada Sprint 4. Masa simpan catatan konsultasi, kapasitas, dan penghapusan rutin perlu ditetapkan sebelum membuka layanan untuk penggunaan umum.

## Status dan batas data

Target awal 3–5 hama serta 10–20 gejala hanyalah perkiraan scope. Snapshot L04 yang diperiksa manusia pada 2026-11-08 (`l04-2026-11-08-v1`) memuat lima hama, 10 gejala, dan 11 relasi positif. Snapshot aktif `l04-2026-12-03-v2` menambah lima penyakit pembanding sehingga memuat 10 kelas, 24 gejala, dan 27 relasi positif (D-25 sampai D-28). Status `verified` berarti sumber dan locator diperiksa menurut D-17; ini adaptasi CF positif dari L04, bukan validasi pakar. Penanganan tidak tersedia. Kasus berlabel pakar, evaluasi akurasi lapangan, dan bukti kelayakan penggunaan lapangan belum tersedia; lihat [register sumber](../knowledge/SOURCE_REGISTER.md) dan [catatan penambahan penyakit](../knowledge/L04_DISEASE_ADDITION_2026-12-03.md).
