<div align="center">

# 📊 THE DATA FEED ANALYTIC (TDFA) - Executive Edition

**Sistem Analisis Intelijen Berita Berbasis AI Lokal (AI Frontier)**
*Mengubah Data Mentah Menjadi Keputusan Strategis*

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green)
![AI](https://img.shields.io/badge/AI-Local%20LLM%20(Ollama)-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)

</div>

---

## 🚀 Tentang TDFA
**The Data Feed Analytic (TDFA)** adalah aplikasi desktop modern yang dirancang untuk melakukan *scraping*, *analisis*, dan *visualisasi* data berita secara real-time. Dilengkapi dengan **AI Frontier (LLM Lokal)** untuk mengatasi masalah *clickbait* dan melakukan klasifikasi kategori berbasis konteks semantik, bukan sekadar kata kunci.

---

## ✨ Fitur Unggulan
- 🎛️ **GUI Modern & Profesional** dengan Dashboard KPI.
- ⚙️ **Dynamic Source Manager**: Ubah `sources.json` langsung dari GUI tanpa coding.
- 🤖 **AI Frontier Prediction**: Integrasi Ollama untuk memahami konteks judul (Anti-Clickbait).
- 📈 **Visualisasi Akurat**: Grafik Bar dan Pie Chart interaktif.
- 📊 **Analisis Sentimen & Kata Kunci** otomatis (TF-IDF + Rule Based).
- 📑 **Ekspor Multi-Format**: Excel, CSV, dan Laporan PDF Eksekutif.

---

## 🧭 Status Proyek & Roadmap Pengembangan

> **Catatan Penting:** Tagline *"Mengubah Data Mentah Menjadi Keputusan Strategis"* adalah **Visi Jangka Panjang** dari TDFA. Saat ini, sistem telah berhasil membangun fondasi yang kuat sebagai **Data Collection & Classification Engine** (Mesin Pengumpul & Klasifikasi Data).

### ✅ Tahap Saat Ini (Selesai)
- **Pengumpulan Data Real-Time** dari berbagai RSS Feed (Lokal & Internasional).
- **Manajemen Sumber Dinamis** melalui GUI (tanpa perlu mengedit file JSON manual).
- **Klasifikasi Konten Berbasis AI** untuk menembus *clickbait* dan memahami konteks semantik.
- **Analisis Deskriptif**: Sentimen, Kata Kunci, dan Distribusi Kategori.
- **Ekspor Multi-Format** (Excel, CSV, dan PDF).

### 🚀 Roadmap Menuju *Decision Intelligence*
| Fase | Fitur | Deskripsi |
|------|-------|-----------|
| **Fase 1** | *Anomaly & Trend Detection* | Mendeteksi lonjakan (spike) berita secara otomatis untuk memberikan peringatan dini. |
| **Fase 2** | *Executive Summarization* | AI merangkum kondisi keseluruhan dalam 3 poin penting secara otomatis. |
| **Fase 3** | *Prescriptive Analytics* | AI memberikan rekomendasi taktis dan strategis berdasarkan data yang terkumpul. |

Dengan fondasi data yang sudah bersih dan terklasifikasi, TDFA siap berkembang menjadi *Strategic Decision Engine* yang sesungguhnya.

---


## 🖼️ Preview Aplikasi
![Screenshot Utama](assets/screenshot.png)
*Tampilan Dashboard Eksekutif TDFA*

![Kelola Sumber](assets/kelola_sumber.png)
*Dialog Pengaturan Sumber Feed (sources.json) via GUI*

![Log Proses AI](assets/log.png)
*Log Proses Analisis & Prediksi AI Lokal*

---

## 📂 Struktur Proyek
```text
tdfa/
├── assets/                       # 📂 Dokumentasi & Output (Screenshot, CSV, PDF)
├── config/
│   └── sources.json              # Daftar URL RSS Feed & Kategori
├── data/
│   ├── raw/                      # Data mentah backup
│   └── processed/                # Data siap saji (Excel)
├── src/
│   ├── __init__.py
│   ├── fetcher.py                # Penarik data feed (Anti-Stuck + Retry)
│   ├── analyzer.py               # Analisis sentimen, kata kunci, dan integrasi AI
│   └── local_ai.py               # Koneksi ke AI Lokal (Ollama)
├── .gitignore
├── main.py                       # 🚀 Skrip Utama (One-Click Run)
├── README.md
├── requirements.txt
└── struktur.md
```

---

## 🛠️ Instalasi & Persiapan

### 1. Prasyarat
- Python 3.10 atau lebih baru.
- **Ollama** (untuk fitur AI Frontier). Unduh di [ollama.com](https://ollama.com) dan pastikan berjalan.

### 2. Install Dependensi
Buka terminal di folder proyek, lalu jalankan:
```bash
pip install -r requirements.txt
```

### 3. Siapkan Model AI Lokal
Aktifkan AI untuk klasifikasi kategori dengan menarik model (contoh: Qwen 2.5 7B):
```bash
ollama pull qwen2.5:7b-instruct
```
*(Jika RAM/VRAM terbatas, gunakan `qwen2.5:3b-instruct`)*

### 4. Menjalankan Aplikasi
```bash
python main.py
```

---

## 📖 Panduan Pengguna (User Guide)

1. **Kelola Sumber Feed**: Klik tombol `⚙️ Kelola Sumber Feed` di pojok kanan atas untuk menambah, mengubah, atau menghapus URL RSS sesuai kebutuhan Emen. Klik Simpan.
2. **Ambil Data**: Klik tombol `🚀 Ambil & Olah Data`. Proses akan berjalan di background dengan progress bar anti-stuck.
3. **Analisis AI**: Sistem akan otomatis meminta AI lokal mengklasifikasikan konten berdasarkan konteks (bukan hanya feed asal).
4. **Generate Laporan**: Klik `📝 Generate Report & Charts` untuk menampilkan analisis tren, sentimen, dan bukti tekstual di panel kanan.
5. **Ekspor Hasil**:
   - Klik `📊 Ekspor Excel` untuk data mentah + hasil AI.
   - Klik `📄 Ekspor CSV` untuk kebutuhan olah data lainnya.
   - Klik `📑 Ekspor PDF` untuk laporan eksekutif siap cetak.

---

## 📝 Review & Dokumentasi Hasil

Berdasarkan pengujian pada `log.png` dan file di `assets/`, TDFA berhasil memproses **55 matriks informasi** tanpa crash. 

Keunggulan **AI Frontier** terlihat jelas pada hasil prediksi:
- ❌ **Feed Politik** memuat judul *"Spesifikasi KRI Gajah Mada, kapal induk baru TNI AL dari Italia"*.
- ✅ **AI TDFA** dengan cerdas memprediksi: **⚠️ [AI Memprediksi: Militer]**.
- ❌ **Feed Ekonomi** memuat judul *"'My parents won't lend me £10k...'"*.
- ✅ **AI TDFA** memprediksi: **⚠️ [AI Memprediksi: Sosial Budaya]**.

Ini membuktikan TDFA mampu menembus *clickbait* dan memberikan analisis konteks yang akurat. (Lihat output `assets/tdfa.csv`, `assets/tdfa.xlsx`, dan `assets/tdfa.pdf`).

---

## 🧠 Teknologi yang Digunakan
- **PyQt6** : Antarmuka Desktop Modern.
- **Feedparser & Requests** : Pengambilan Feed RSS.
- **Pandas & Scikit-learn** : Analisis Data & Ekstraksi Kata Kunci.
- **Ollama (Qwen 2.5)** : Klasifikasi Semantik AI Lokal.
- **Matplotlib** : Visualisasi Grafik.
- **FPDF2** : Generasi Laporan PDF.

---

<div align="center">

Dibuat dengan ❤️ oleh **YourSelf** & **DeepSeek + Adik mode Ai (google mode ai)**  
**© 2026 TDFA**

</div>

---