# Analisis Performa Pemasaran & Konten Digital E-Commerce

**Capstone Project Data Analytics — Dicoding Bootcamp Batch 16**

Proyek ini menganalisis performa saluran pemasaran digital, alur konversi belanja (*funnel analysis*), efektivitas diskon dan segmentasi pelanggan, serta evaluasi pengujian A/B (*A/B testing*) pada data e-commerce periode **2021–2023**. Hasil analisis disajikan dalam bentuk **dasbor interaktif berbasis Streamlit** berbahasa Indonesia yang dirancang agar mudah dipahami oleh audiens bisnis maupun non-teknis.

> **Live Dashboard:** `[Tambahkan tautan Streamlit Community Cloud setelah proses deploy]`

---

## Ringkasan Temuan Utama

| Aspek | Temuan Utama (Data 2021–2023) |
| :--- | :--- |
| **Ringkasan Global** | **92.678** transaksi valid (`60.091` pelanggan unik), pendapatan bersih **$8,37 juta** (`-$256,3 rb` pengembalian / `2,92%`), rata-rata belanja **$95,92**, tingkat pembelian keseluruhan **`9,88%`**, dan tingkat langsung keluar (*bounce rate*) **`9,50%`**. |
| **Tren & Musiman** | Lonjakan pendapatan konsisten terjadi setiap **November–Desember** (`$281 rb – $294 rb/bulan`) dibanding rata-rata bulan normal (`$221,6 rb/bulan`), sementara tingkat pengembalian tetap stabil di kisaran **`~2,9%`**. |
| **Kampanye & Saluran** | **79,8%** pendapatan berasal dari transaksi dengan kampanye, dengan kontribusi terbesar dari **Afiliasi (Mitra)** (`$1,61 jt`) dan **Iklan Pencarian** (`$1,53 jt`). |
| **Alur Belanja** | Penurunan terbesar terjadi pada tahap **Tambah Keranjang → Selesai Beli**: pengunjung **Dengan Kampanye** mencapai **`59,92%`**, sedangkan **Tanpa Kampanye** hanya **`14,23%`** (terendah pada akses langsung dan pencarian alami). |
| **Produk & Diskon** | Produk **Premium** menopang **77,04%** pendapatan bersih (`$6,45 jt`), dipimpin kategori **Elektronik** dan **Rumah Tangga**. Diskon tinggi (`15%–20%`) tidak menambah jumlah barang per transaksi (`~1,38`), tetapi menurunkan rata-rata nilai belanja. |
| **Pengujian A/B** | **Versi Uji B** unggul secara statistik dibanding **Versi Standar** ($p < 0{,}001$, $z = 42{,}16$) dengan tingkat pembelian **`12,23%`** (**+35,21%** dibanding standar `9,04%`) dan tingkat langsung keluar lebih rendah (`9,29%`). |

---

## Struktur Repositori

```text
├── data/
│   ├── clean_ecommerce_data.csv      # Data transaksi bersih hasil penggabungan (92.678 × 29)
│   └── events_summary.csv            # Ringkasan agregasi aktivitas situs (48.116 × 11)
├── notebooks/
│   ├── data_wrangling.ipynb          # Gathering, assessing, cleaning, merging & agregasi
│   └── eda_funnel_analysis.ipynb     # Analisis eksploratif, funnel, dan uji statistik A/B
├── dashboard/
│   └── app.py                        # Aplikasi dasbor interaktif Streamlit (5 tab)
├── requirements.txt                  # Daftar pustaka Python
├── .gitignore                        # Mengabaikan data mentah archive/ & venv/
└── README.md                         # Dokumentasi proyek
```

> **Catatan Data Mentah:** Folder `archive/` (berisi 5 file CSV mentah dari Kaggle, termasuk `events.csv` berukuran ~179 MB) diabaikan oleh `.gitignore` agar repositori tetap ringan dan memenuhi batas ukuran file GitHub.

---

## Sumber Dataset

Dataset bersumber dari Kaggle: [Marketing and E-Commerce Analytics Dataset](https://www.kaggle.com/datasets/geethasagarbonthu/marketing-and-e-commerce-analytics-dataset) oleh Geetha Sagar Bonthu, terdiri dari 5 tabel relasional:

1. `customers.csv` (100.000 baris) — demografi, negara, dan tingkat loyalitas pelanggan.
2. `products.csv` (2.000 baris) — katalog produk, kategori, harga dasar, dan label produk premium.
3. `campaigns.csv` (50 baris) — detail kampanye, saluran, tujuan, target pelanggan, dan target kenaikan.
4. `transactions.csv` (103.127 baris mentah → **92.678 valid** setelah pembersihan) — catatan transaksi dan pengembalian dana.
5. `events.csv` (>1,5 juta baris log mentah → diringkas menjadi `events_summary.csv`) — interaksi pengunjung situs dan kelompok pengujian A/B.

---

## Fitur Dasbor Interaktif (`dashboard/app.py`)

Dasbor dirancang sepenuhnya dalam **Bahasa Indonesia yang ramah pengguna awam** dengan **penyaring dinamis di panel samping** (*Tahun, Saluran Pemasaran, Kategori Produk, Negara Pelanggan, Perangkat Pengunjung, dan Asal Pengunjung*), tombol unduh data terfilter (CSV), serta kotak **Temuan Utama & Saran** di setiap tab:

1. **Ringkasan & Tren** — grafik pendapatan bersih bulanan (sorotan musim puncak Nov–Des) dan stabilitas tingkat pengembalian.
2. **Kampanye & Saluran** — kontribusi per saluran, perbandingan dengan vs tanpa kampanye, hubungan target kenaikan vs realisasi, dan tabel 10 kampanye tertinggi/terendah.
3. **Alur Belanja & Aktivitas Situs** — perbandingan *funnel* dengan vs tanpa kampanye, persentase lanjut belanja per asal pengunjung, rincian tabel, dan kinerja per perangkat.
4. **Produk, Pelanggan & Diskon** — kontribusi kategori (Premium vs Reguler), pendapatan per negara, tingkat loyalitas, serta dampak besaran diskon terhadap rata-rata belanja dan jumlah barang.
5. **Pengujian A/B** — perbandingan **Versi Standar**, **Versi Uji A**, dan **Versi Uji B** menggunakan uji beda proporsi dua sisi (*two-proportion z-test*, tanpa dependensi SciPy), dilengkapi pemeriksaan konsistensi per perangkat dan catatan keterbatasan data.

---

## Cara Menjalankan Secara Lokal

1. **Clone repositori**
   ```bash
   git clone <url-repositori-anda>
   cd <nama-folder-repositori>
   ```

2. **Buat dan aktifkan *virtual environment***
   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Instal dependensi**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan dasbor Streamlit**
   ```bash
   streamlit run dashboard/app.py
   ```

5. *(Opsional)* Jika ingin menjalankan ulang notebook pengolahan data dari awal (`notebooks/data_wrangling.ipynb`), unduh 5 file CSV dari tautan Kaggle di atas dan letakkan di dalam folder `archive/`.

---

## Teknologi yang Digunakan

- **Bahasa Pemrograman:** Python 3.11+
- **Pengolahan & Analisis Data:** Pandas, NumPy
- **Visualisasi & Dasbor:** Plotly, Matplotlib, Seaborn, Streamlit
- **Dokumentasi & Kolaborasi:** Jupyter Notebook, Git, GitHub
- **Publikasi Dasbor:** Streamlit Community Cloud

---

## Keterbatasan Data

- Dataset ini merupakan **dataset publik/sintetis** dari Kaggle periode 2021–2023 sehingga pola tertentu (seperti korelasi sangat tinggi antara target kenaikan dan realisasi kampanye) perlu divalidasi ulang pada data operasional riil.
- Label pengujian A/B (`Control`, `Variant_A`, `Variant_B`) tidak disertai metadata detail perubahan UI/fitur spesifik di tiap varian, sehingga evaluasi didasarkan secara objektif pada metrik perilaku pengunjung.
