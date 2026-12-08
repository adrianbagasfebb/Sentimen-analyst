# Analisis Sentimen Ulasan Aplikasi Mobile Banking BRImo Menggunakan Algoritma Naïve Bayes

Website ini dibangun sesuai rancangan penelitian:
- **Judul**: Analisis Sentimen Ulasan Aplikasi Mobile Banking BRImo Menggunakan Algoritma Naïve Bayes
- **Penyusun**: Adrian Bagas Febbyanto (241011401951) & Muhammad Afansyah (241011402306)
- **Institusi**: Program Studi Teknik Informatika S-1, Fakultas Ilmu Komputer, Universitas Pamulang (2026)

## Fitur Utama
1. **Dashboard Publik (`/`)**: Ringkasan total ulasan, distribusi sentimen Positif & Negatif, grafik rating vs sentimen, tren bulanan, kerangka CRISP-DM, serta ringkasan Confusion Matrix.
2. **Data Ulasan & Hasil Sentimen (`/ulasan`)**: Pencarian dan filter berdasarkan sentimen & rating bintang, lengkap dengan modal rincian **5 tahapan preprocessing** (*Case Folding, Tokenizing, Filtering/Stopword Removal, Normalisasi, Stemming*).
3. **Evaluasi Model & Simulasi (`/evaluasi`)**: Visualisasi **Confusion Matrix** (TP, TN, FP, FN), metrik **Accuracy, Precision, Recall, F1-Score**, kata dominan TF-IDF, dan **Simulasi Uji Kalimat Live** (termasuk sampel D1 & D2 dari Bab 3.5.1).
4. **Login & Dashboard Admin (`/login`, `/admin`)**: Autentikasi admin, CRUD ulasan, import dataset CSV, ekspor hasil ke CSV, dan eksekusi ulang pipeline TF-IDF + Naïve Bayes dengan pilihan rasio data latih/uji.

## Cara Menjalankan
```powershell
python app.py
```
Lalu buka browser ke `http://127.0.0.1:5000`.

### Akun Admin Default
- **Username**: `admin`
- **Password**: `admin123`
