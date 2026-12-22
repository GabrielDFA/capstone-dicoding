# Catatan Proyek Capstone: Marketing & Content Performance
**Dicoding Bootcamp Batch 16 — Learning Path: Data Analytics**

Dokumen ini merangkum seluruh hasil perbincangan, perencanaan proyek, analisis dataset, dan panduan langkah kerja untuk pelaksanaan Capstone Project.

---

## 1. Identitas Proyek

* **Program**: Dicoding Bootcamp Batch 16
* **Learning Path**: Data Analytics
* **Tema Pilihan**: Marketing & Content Performance
* **Tipe Pengerjaan**: Individu (Mandiri)
* **ID Tim / Peserta**: `[Masukkan ID Peserta Anda]`
* **Nama Peserta**: `[Masukkan Nama Lengkap Anda]`
* **Judul Proyek**: 
  > **Analisis Performa Pemasaran dan Konten Digital E-Commerce untuk Optimalisasi Kampanye dan Konversi Pengguna Berbasis Dasbor Interaktif**

---

## 2. Ringkasan & Struktur Dataset

Dataset bersumber dari Kaggle: [Marketing and E-Commerce Analytics Dataset](https://www.kaggle.com/datasets/geethasagarbonthu/marketing-and-e-commerce-analytics-dataset) oleh Geetha Sagar Bonthu, tersimpan di folder `archive/`:

| Nama File | Jumlah Data | Kolom Utama | Deskripsi & Peran |
| :--- | :--- | :--- | :--- |
| **`customers.csv`** | 100.000 baris | `customer_id`, `signup_date`, `country`, `age`, `gender`, `loyalty_tier`, `acquisition_channel` | Data demografi & tingkat loyalitas pelanggan. |
| **`products.csv`** | 2.000 baris | `product_id`, `category`, `brand`, `base_price`, `launch_date`, `is_premium` | Katalog produk, harga, dan kategori barang. |
| **`campaigns.csv`** | 50 baris | `campaign_id`, `channel`, `objective`, `start_date`, `end_date`, `target_segment`, `expected_uplift` | Detail 50 kampanye promosi dan target saluran. |
| **`transactions.csv`** | 103.127 baris | `transaction_id`, `timestamp`, `customer_id`, `product_id`, `quantity`, `discount_applied`, `gross_revenue`, `campaign_id`, `refund_flag` | Data transaksi riil belanja (>8,37 juta USD). |
| **`events.csv`** | >1,5 juta baris (~179 MB) | `event_id`, `timestamp`, `customer_id`, `session_id`, `event_type`, `product_id`, `device_type`, `traffic_source`, `campaign_id`, `page_category`, `session_duration_sec`, `experiment_group` | Log interaksi web (view, click, add to cart, purchase, bounce) dan A/B testing. |

### Mengapa Dataset Terpisah Ini Sangat Layak (Applicable)?
1. **Memenuhi Syarat Wajib Dicoding (*Data Wrangling*)**: Menghubungkan tabel (*relational merge*) membuktikan kemampuan teknis pengolahan data mentah, sesuai rubrik kelulusan.
2. **Kunci Relasi 100% Cocok**:
   * `transactions.csv` terhubung ke `customers.csv` via `customer_id` (100% match).
   * `transactions.csv` terhubung ke `campaigns.csv` via `campaign_id` (100% match).
   * `transactions.csv` terhubung ke `products.csv` via `product_id` (~90% match).
3. **Strategi Efisiensi `events.csv`**: File log aktivitas web tidak perlu digabung baris-per-baris dengan transaksi, melainkan diolah menggunakan teknik **agregasi ringkas** (misal: total aktivitas per corong belanja, per tipe perangkat, dan per kelompok eksperimen A/B test) sehingga aplikasi dasbor Streamlit tetap ringan dan cepat.

---

## 3. Isi Dokumen Project Plan Final

### A. Ringkasan Eksekutif (626 Karakter)
> Persaingan e-commerce menuntut efisiensi alokasi anggaran promosi dan optimalisasi alur interaksi pengguna di situs web. Masalah utama yang sering terjadi adalah ketidakmerataan efektivitas saluran pemasaran serta tingginya angka *drop-off* calon pembeli sebelum menyelesaikan pembayaran.
>
> Proyek ini menganalisis efektivitas kampanye promosi, corong konversi belanja (*funnel analysis*), dan perilaku transaksi pelanggan menggunakan dataset e-commerce. Hasil analisis disajikan melalui dasbor interaktif Streamlit untuk memberikan rekomendasi berbasis data bagi tim bisnis dalam mengoptimalkan biaya pemasaran dan meningkatkan rasio konversi.

---

### B. Ruang Lingkup Proyek & Pembagian Tugas

#### 1. Apa yang Akan Dibuat
Proyek ini berfokus pada pengembangan analisis data komprehensif dan dasbor analitik interaktif untuk mengevaluasi efektivitas saluran pemasaran digital, menelusuri corong konversi belanja (*funnel analysis*) pada konten web, serta memetakan pola transaksi dan segmentasi loyalitas pelanggan e-commerce.

#### 2. Fitur atau Output yang Dikembangkan
Output yang dikembangkan mencakup dataset bersih siap pakai, dokumen notebook analisis data terstruktur beserta visualisasi grafik tren performa, rekomendasi bisnis strategis berbasis data, aplikasi dasbor interaktif berbasis Streamlit dengan filter dinamis, serta repositori GitHub publik yang terdokumentasi lengkap.

#### 3. Siapa Mengerjakan Apa (Pengerjaan Mandiri)
Dikerjakan secara mandiri oleh satu orang peserta sebagai **Data Analyst**, mencakup:
* **Perumusan Masalah**: Menentukan topik, tujuan, dan pertanyaan bisnis yang relevan.
* **Pengolahan Data (Data Wrangling)**: Mengumpulkan, menilai kelayakan, membersihkan nilai kosong atau kesalahan format, dan menggabungkan data transaksi, pelanggan, serta kampanye.
* **Analisis Data & Visualisasi (EDA)**: Mengeksplorasi data, menganalisis corong konversi belanja, menyusun grafik informatif, dan menarik kesimpulan bisnis.
* **Pembuatan Dasbor**: Merancang tata letak dan membangun aplikasi dasbor analitik interaktif berbasis web menggunakan Streamlit.
* **Penyusunan Laporan & Dokumentasi**: Merumuskan rekomendasi bisnis, merapikan repositori GitHub, serta menyiapkan materi presentasi akhir.

#### 4. Batasan Proyek
Proyek ini menggunakan dataset sekunder e-commerce dari Kaggle periode 2021 hingga 2023, dengan fokus analisis terbatas pada evaluasi saluran pemasaran, alur konversi halaman web, dan pola transaksi belanja yang tercatat pada data. Aplikasi dasbor analitik dikembangkan berbasis peramban web menggunakan Streamlit yang dioptimalkan untuk perangkat komputer atau laptop, serta seluruh rangkaian proyek diselesaikan dalam rentang waktu empat minggu sesuai jadwal resmi bootcamp.

---

### C. Timeline & Target Pengerjaan (4 Minggu)

| Minggu | Kegiatan | Target Penyelesaian | PIC |
| :--- | :--- | :--- | :---: |
| **Minggu 1** | Merumuskan masalah dan pertanyaan analisis, menentukan sumber data, serta mengumpulkan dan membersihkan dataset. | Rumusan masalah yang jelas dan dataset bersih yang siap dianalisis. | [Nama Anda] |
| **Minggu 2** | Melakukan eksplorasi data (EDA) untuk menganalisis performa saluran pemasaran, alur konversi halaman web, dan perilaku belanja pelanggan. | Hasil analisis awal beserta grafik visualisasi dan temuan pola data. | [Nama Anda] |
| **Minggu 3** | Membangun dasbor interaktif berbasis web serta menyusun wawasan utama dan rekomendasi praktis berdasarkan hasil analisis. | Dasbor interaktif berfungsi dengan baik beserta draf rekomendasi bisnis. | [Nama Anda] |
| **Minggu 4** | Memeriksa ketepatan perhitungan, menguji tampilan dasbor, merapikan dokumentasi proyek di GitHub, dan menyiapkan materi presentasi. | Dasbor final terpublikasi, dokumentasi lengkap, dan materi presentasi siap dikumpulkan. | [Nama Anda] |

---

### D. Tools & Resource yang Digunakan

1. **Python (Pandas, NumPy)**: Membersihkan, mengolah, dan menganalisis dataset.
2. **Jupyter Notebook / Google Colab / VS Code**: Menulis kode analisis bertahap dan dokumentasi alur kerja.
3. **Matplotlib / Seaborn / Plotly**: Membuat grafik visualisasi eksplorasi data dan tren performa.
4. **Streamlit & Streamlit Cloud**: Membangun dasbor analitik interaktif dan mempublikasikannya secara online.
5. **Git & GitHub**: Menyimpan kode program, melacak perubahan, dan menyusun dokumentasi proyek.
6. **Dataset Kaggle**: *Marketing and E-Commerce Analytics* sebagai sumber data utama.
7. **Playbook Capstone & Dokumentasi Resmi**: Panduan teknis dan rubrik kelulusan Dicoding.

---

### E. Risiko Proyek & Strategi Mitigasi

* **Volume Data Cukup Besar**:
  * *Kendala*: Jumlah baris data aktivitas pengguna berpotensi memperlambat proses pengolahan dan visualisasi.
  * *Mitigasi*: Memilih kolom yang relevan dan menggunakan data ringkasan (agregasi) agar dasbor berjalan lancar.
* **Kualitas dan Kebersihan Data**:
  * *Kendala*: Adanya data yang tidak lengkap, perbedaan penulisan huruf, atau nilai kosong pada dataset.
  * *Mitigasi*: Melakukan pemeriksaan awal secara teliti dan pembersihan data menyeluruh sebelum tahap analisis.
* **Manajemen Waktu Pengerjaan Mandiri**:
  * *Kendala*: Waktu pengerjaan yang terbatas dapat menjadi hambatan jika cakupan analisis terlalu luas.
  * *Mitigasi*: Menyusun target mingguan realistis, memprioritaskan tugas wajib terlebih dahulu, dan memantau jadwal secara berkala.
* **Kendala Teknis Pembuatan Dasbor**:
  * *Kendala*: Potensi kesulitan mengatur tampilan grafik atau saat mengunggah dasbor ke platform online.
  * *Mitigasi*: Merancang antarmuka sederhana dan fungsional, menguji fungsi bertahap, serta memanfaatkan dokumentasi resmi dan bimbingan mentor.

---

## 4. Berkas yang Telah Siap di Folder Ini

1. **`Project_Plan_Marketing_and_Content_Performance.html`**
   * Antarmuka web interaktif yang dapat dibuka di Google Chrome/Edge.
   * Dilengkapi tombol salin teks per bagian atau salin seluruh isi dokumen.
   * Tersedia fitur langsung cetak / simpan ke PDF.
2. **`[Dicoding Bootcamp Batch 16] Project Plan - Marketing & Content Performance.docx`**
   * Berkas Word rapi siap edit (Inter 12pt, Spasi 1.15) sesuai format resmi Dicoding.
   * Tinggal melengkapi ID Peserta dan Nama, lalu diekspor ke PDF dengan format:
     `Project Plan - [ID Grup/Peserta].pdf`.
3. **`CATATAN_PROYEK_CAPSTONE.md`** *(Berkas ini)*
   * Berkas dokumentasi dan panduan langkah kerja untuk referensi kelanjutan proyek.

---

## 5. Rencana Langkah Selanjutnya (Next Actions)

1. **Pengumpulan Project Plan**:
   * Buka file `.docx`, isi ID Peserta & Nama Anda.
   * Simpan/Export sebagai file PDF (`Project Plan - [ID Peserta].pdf`).
   * Submit ke formulir pengumpulan Project Plan Dicoding sebelum batas waktu berakhir.
2. **Memulai Minggu 1 (Data Wrangling)**:
   * Menyiapkan folder repositori proyek: `data/`, `notebooks/`, `dashboard/`.
   * Membuat notebook `data_wrangling.ipynb` untuk menjalankan:
     - *Gathering*: Membaca 5 file CSV dari folder `archive/`.
     - *Assessing*: Mengecek info data, missing values, duplikasi, dan inkonsistensi string pada `traffic_source`.
     - *Cleaning*: Menangani nilai null pada `device_type`, standardisasi teks kategori, dan perbaikan tipe data tanggal (`timestamp`).
     - *Merging*: Menggabungkan data transaksi dengan pelanggan, produk, dan kampanye.
     - Menyimpan dataset bersih (`clean_ecommerce_data.csv`).
3. **Melanjutkan ke Minggu 2 (EDA & Funnel Analysis)** saat data bersih sudah siap.

---

## 6. Log Progres Sesi (8 Desember 2026)

### Hal yang Sudah Diselesaikan
1. **Struktur Folder Proyek**: Folder `data/`, `notebooks/`, dan `dashboard/` sudah dibuat.
2. **Inisialisasi Git & `.gitignore`**:
   * Repositori Git lokal telah diinisialisasi pada branch `main` (`git init -b main`).
   * File `.gitignore` dibuat untuk mengabaikan `archive/` (karena `events.csv` ~179 MB melebihi batas 100 MB GitHub), `venv/`, `.ipynb_checkpoints/`, `.streamlit/secrets.toml`, `.env`, serta file cache/IDE/OS.
3. **Virtual Environment & Dependensi**:
   * `requirements.txt` dibuat (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `jupyter`, `ipykernel`).
   * Virtual environment `venv/` dibuat dan seluruh paket berhasil diinstal menggunakan Python 3.11.1.
4. **Kerangka Notebook Minggu 1**:
   * File `notebooks/data_wrangling.ipynb` dibuat dengan tahapan *Gathering*, *Assessing*, *Cleaning*, *Merging & Aggregation*, dan *Export*.

### Rencana Lanjutan Saat Sesi Berikutnya (8 Desember 2026)
1. ~~Menjalankan tahap **Gathering & Assessing** di `notebooks/data_wrangling.ipynb` menggunakan kernel `venv` untuk memeriksa kondisi aktual 5 CSV di `archive/`.~~ *(Selesai & diaudit ulang pada 9 Desember 2026)*
2. ~~Menyesuaikan dan menjalankan tahap **Cleaning**, **Merging**, serta **Aggregation** untuk menghasilkan `data/clean_ecommerce_data.csv` dan `data/events_summary.csv`.~~ *(Selesai pada 9 Desember 2026)*
3. Melakukan *initial commit* ke Git setelah progres Minggu 1 siap.

---

## 7. Log Progres Sesi (9 Desember 2026)

### Hal yang Sudah Diselesaikan
1. **Audit Mendalam 5 Dataset Mentah**:
   * Ditemukan **10.449 baris (10,13%)** pada `transactions.csv` memiliki `product_id` dan `gross_revenue` kosong secara bersamaan (bersifat acak / *MCAR*, proporsi refund ~3% konsisten).
   * Ditemukan **2.704 baris** `gross_revenue` bernilai negatif yang 100% berkorespondensi dengan `refund_flag == 1`.
   * Ditemukan **`campaign_id == 0`** (~20,3% di `transactions.csv` dan ~50,0% di `events.csv`) yang merepresentasikan aktivitas **Non-Kampanye (Organik)**.
   * Ditemukan **`product_id` kosong** pada `events.csv` sebanyak `200.371` baris, di mana `189.922` di antaranya berasal dari *event* `bounce` (wajar dan harus dipertahankan untuk analisis *funnel* & *bounce rate*).
2. **Pembaruan & Eksekusi Ulang `notebooks/data_wrangling.ipynb`**:
   * Menambahkan tahap *Assessing* lanjutan (statistik numerik `describe()`, audit *missing values*, validasi nilai refund, serta uji integritas relasi antar tabel).
   * Menghapus 10.449 baris transaksi tanpa `product_id` & `gross_revenue` (tersisa **92.678 transaksi valid**), mengubah `product_id` ke `int64`, serta menambahkan kolom `transaction_status` (`Completed` / `Refunded`), `is_campaign`, dan `year_month`.
   * Mengisi nilai kosong atribut kampanye untuk `campaign_id == 0` dengan `'Non-Campaign'` (dan `expected_uplift = 0.0`).
   * Menstandarkan `device_type` (mengisi `40.300` baris kosong dengan `'Unknown'`) dan `traffic_source` ke **Title Case** agar konsisten dengan `campaigns.channel` dan `customers.acquisition_channel`.
   * Menambahkan dimensi `year_month`, `is_campaign`, dan `total_session_duration_sec` ke tabel agregasi `events_summary.csv`.
3. **Dataset Bersih Terbaru Terverifikasi**:
   * `data/clean_ecommerce_data.csv`: **92.678 baris x 29 kolom** (~18,43 MB).
   * `data/events_summary.csv`: **48.116 baris x 11 kolom** (~3,25 MB), **0 missing values**.

### Rencana Lanjutan Berikutnya
1. ~~Melakukan **initial commit** ke Git untuk mengunci pencapaian **Minggu 1 (100% selesai)**.~~ *(Disimpan pada commit awal branch `main`, 9 Desember 2026)*
2. ~~Memulai **Minggu 2 (EDA & Funnel Analysis)** dengan membuat notebook baru (misalnya `notebooks/eda_funnel_analysis.ipynb`).~~ *(Selesai pada 12 Desember 2026)*

---

## 8. Log Progres Sesi (12 Desember 2026)

### Hal yang Sudah Diselesaikan
1. **Keputusan Arsitektur Pipeline**: Notebook *Data Wrangling* (`notebooks/data_wrangling.ipynb`) dan *EDA* (`notebooks/eda_funnel_analysis.ipynb`) dipisah agar analisis tetap modular, cepat dijalankan ulang, dan tidak bergantung pada folder `archive/` yang di-*.gitignore*.
2. **Pembuatan & Eksekusi `notebooks/eda_funnel_analysis.ipynb`** (seluruh sel dan grafik berhasil dijalankan via kernel `venv`):
   * **KPI Global (2021–2023)**: `92.678` transaksi valid (`60.091` pelanggan unik), *Net Revenue* **`$8.373.966,36`** (setelah *refund* `-$256.302,95` / `2,92%`), AOV transaksi *Completed* **`$95,92`**, serta `2.000.000` *web events* dengan *overall conversion* (`purchase/view`) **`9,88%`** dan *bounce rate* **`9,50%`**.
   * **Q1 (Tren & Musiman)**: Lonjakan *net revenue* konsisten setiap **November–Desember** (`$281K–$294K/bulan`) dibanding rata-rata bulan non-peak (`$221.593/bulan`), sementara *refund rate* tetap stabil (`~2,9%`).
   * **Q2 (Saluran & Kampanye)**: `79,7%` transaksi (`$6,68M`) berasal dari kampanye aktif dengan **Affiliate** (`$1,61M`) dan **Paid Search** (`$1,53M`) sebagai saluran teratas. Korelasi `expected_uplift` terhadap realisasi transaksi sangat tinggi (**`r = 0,996`**) dan terhadap *net revenue* (**`r = 0,987`**).
   * **Q3 (Funnel & Drop-off Kritis)**: Titik *drop-off* terbesar terjadi pada tahap **`add_to_cart → purchase`** untuk trafik **Non-Campaign/Organik (`14,23%`)** dan **Direct (`14,30%`)**, kontras dengan trafik **Campaign (`59,92%`)**, khususnya **Email (`65,09%`)** dan **Paid Search (`61,69%`)**.
   * **Q4 (A/B Testing)**: Uji *two-proportion z-test* membuktikan **`Variant_B`** unggul signifikan ($p < 0,001$, $z = 42,16$) dengan *overall conversion* **`12,23%`** (*relative lift* **+35,21%** vs *Control* `9,04%`) dan *checkout conversion* **`44,76%`** (vs *Control* `33,27%`), sekaligus menekan *bounce rate* ke `9,29%`.
   * **Q5 (Produk, Pelanggan & Diskon)**: Produk `is_premium == 1` menghasilkan **77,04% *net revenue*** (`$6,45M`, AOV `$138,71`) dengan **Electronics** (`$3,45M`) dan **Home** (`$2,00M`) sebagai kategori utama. Diskon tinggi (`15%–20%`) tidak menaikkan jumlah item per transaksi (`~1,38`), melainkan menurunkan nilai pesanan rata-rata (`$93,93 → $74,36`).
3. **Rekomendasi Awal & Cetak Biru Dasbor (untuk Minggu 3)**:
   * *Fokus Rekomendasi*: Optimalisasi alur *abandoned cart* pada trafik Organik/Direct, *rollout* penuh `Variant_B`, prioritas saluran **Affiliate / Paid Search / Email**, serta pengalihan diskon *blanket* tinggi ke promosi terarah produk Premium menjelang puncak **Nov–Des**.
   * *Rencana Komponen Dasbor Streamlit* (`dashboard/app.py`): KPI Cards, Tren Bulanan, *Conversion Funnel* (`Campaign` vs `Non-Campaign` & `traffic_source`), Panel A/B Testing, Performa Top/Bottom Kampanye, Segmentasi Produk/Negara/Loyalitas, serta filter global (`year`, `channel`, `category`, `country`, `device_type`).

### Status Repositori & Rencana Sesi Berikutnya
* **Progres Keseluruhan**: **50% (Minggu 1 & Minggu 2 tuntas)**.
* **Status Git saat jeda**: Perubahan Minggu 2 telah di-*commit* ke branch `main` (`ccf657a`).
* **Agenda Sesi Berikutnya**:
  1. ~~Melakukan *commit* progres Minggu 2 ke Git.~~ *(Selesai pada commit `ccf657a`)*
  2. ~~Memulai **Minggu 3**: membangun aplikasi dasbor interaktif Streamlit di `dashboard/` dan menyusun narasi rekomendasi bisnis final.~~ *(Selesai pada 22 Desember 2026)*

---

## 9. Log Progres Sesi (22 Desember 2026)

### Hal yang Sudah Diselesaikan
1. **Sinkronisasi Dokumentasi**: Menyesuaikan periode dataset pada bagian Batasan Proyek menjadi **2021–2023** agar konsisten dengan hasil aktual notebook dan dasbor.
2. **Pembuatan Aplikasi Dasbor Interaktif (`dashboard/app.py`)**:
   * Menggunakan **Streamlit 1.68.0**, **Plotly 7.2.0**, dan **Pandas 3.1.2** dengan `@st.cache_data` serta *path* relatif agar siap di-*deploy* ke **Streamlit Cloud**.
   * **Filter Global Sidebar**: `Tahun`, `Saluran Kampanye`, `Kategori Produk`, `Negara Pelanggan`, `Tipe Perangkat`, dan `Sumber Trafik` (dengan label jelas mana yang memengaruhi Transaksi vs Web Events).
   * **6 KPI Cards Global** terverifikasi 100% cocok dengan `eda_funnel_analysis.ipynb`: Net Revenue `$8.37M`, Transaksi Valid `92,678`, AOV Completed `$95.92`, Refund Rate `2.92%`, Overall Conversion `9.88%`, Bounce Rate `9.50%`.
   * **6 Tab Analitik Terstruktur**:
     1. *Ringkasan & Tren*: Net revenue bulanan (sorotan puncak Nov–Des) & stabilitas refund rate.
     2. *Kampanye & Saluran*: Kontribusi per `channel`, proporsi Campaign vs Non-Campaign, scatter korelasi `expected_uplift`, dan tabel Top/Bottom 10 kampanye.
     3. *Funnel & Web Events*: Funnel chart `Campaign` vs `Non-Campaign`, rasio konversi per `traffic_source`, dan metrik per `device_type`.
     4. *A/B Testing*: Uji statistik *two-proportion z-test* dinamis (`math.erfc`, tanpa dependensi SciPy) + cek konsistensi per `device_type` (*Simpson's Paradox check*).
     5. *Produk, Pelanggan & Diskon*: Kontribusi kategori & segmen Premium, distribusi negara, `loyalty_tier`, dan dampak diskon terhadap AOV vs rata-rata jumlah item.
     6. *Rekomendasi Bisnis*: 4 rekomendasi strategis berbasis data + tombol unduh CSV sesuai filter aktif.
3. **Pengujian Otomatis (`streamlit.testing.v1.AppTest`)**:
   * Uji muat awal: **0 exception, 0 error, 0 warning**.
   * Uji filter dinamis (`2023 + Non-Campaign`) & *edge case* filter kosong: **0 exception, 0 error** (ditangani aman dengan pesan peringatan).

### Status Repositori & Rencana Sesi Berikutnya
* **Progres Keseluruhan**: **~75% (Minggu 1, Minggu 2, dan inti Minggu 3 tuntas)**.
* **Agenda Berikutnya**:
  1. Menjalankan & mengecek tampilan visual dasbor secara langsung di browser (`venv\Scripts\streamlit.exe run dashboard/app.py`).
  2. Melakukan *commit* perubahan Minggu 3 dengan pesan deskriptif dan *push* ke GitHub.
  3. **Minggu 4**: Deploy ke Streamlit Cloud, rapikan `README.md`, dan siapkan materi presentasi akhir.
