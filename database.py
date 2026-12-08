import os
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "brimo_sentiment.db")


def get_connection():
    """Membuka koneksi ke database SQLite dengan dukungan foreign key dan Row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """
    Menginisialisasi struktur tabel sesuai rancangan LRS (Bab 3.2.3 Gambar 3.5):
    - Admin(id_admin, username, password, nama)
    - Ulasan(id_ulasan, id_admin, isi_ulasan, rating, tanggal_ulasan, label_aktual)
    - Hasil_Analisis(id_hasil, id_ulasan, sentimen, tanggal_analisis, ...)
    Ditambah tabel Evaluasi_Model untuk menyimpan riwayat pengujian Confusion Matrix.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Admin (
            id_admin INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            nama TEXT NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Ulasan (
            id_ulasan INTEGER PRIMARY KEY AUTOINCREMENT,
            id_admin INTEGER NOT NULL,
            nama_pengguna TEXT DEFAULT 'Pengguna Google Play',
            isi_ulasan TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            tanggal_ulasan TEXT NOT NULL,
            label_aktual TEXT CHECK(label_aktual IN ('Positif', 'Negatif')),
            FOREIGN KEY (id_admin) REFERENCES Admin(id_admin) ON DELETE CASCADE
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Hasil_Analisis (
            id_hasil INTEGER PRIMARY KEY AUTOINCREMENT,
            id_ulasan INTEGER NOT NULL UNIQUE,
            sentimen TEXT NOT NULL CHECK(sentimen IN ('Positif', 'Negatif')),
            prob_positif REAL NOT NULL DEFAULT 0.0,
            prob_negatif REAL NOT NULL DEFAULT 0.0,
            hasil_case_folding TEXT DEFAULT '',
            hasil_tokenizing TEXT DEFAULT '',
            hasil_filtering TEXT DEFAULT '',
            hasil_normalisasi TEXT DEFAULT '',
            hasil_stemming TEXT DEFAULT '',
            tanggal_analisis TEXT NOT NULL,
            FOREIGN KEY (id_ulasan) REFERENCES Ulasan(id_ulasan) ON DELETE CASCADE
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Evaluasi_Model (
            id_evaluasi INTEGER PRIMARY KEY AUTOINCREMENT,
            total_data INTEGER NOT NULL,
            jumlah_latih INTEGER NOT NULL,
            jumlah_uji INTEGER NOT NULL,
            rasio_latih REAL NOT NULL,
            tp INTEGER NOT NULL,
            tn INTEGER NOT NULL,
            fp INTEGER NOT NULL,
            fn INTEGER NOT NULL,
            accuracy REAL NOT NULL,
            precision_score REAL NOT NULL,
            recall_score REAL NOT NULL,
            f1_score REAL NOT NULL,
            jumlah_fitur_tfidf INTEGER NOT NULL,
            top_kata_positif TEXT DEFAULT '[]',
            top_kata_negatif TEXT DEFAULT '[]',
            tanggal_evaluasi TEXT NOT NULL
        );
    """)

    conn.commit()
    conn.close()


def _sample_reviews():
    """
    Dataset awal ulasan pengguna aplikasi mobile banking BRImo dari Google Play Store
    (Bahasa Indonesia dengan variasi gaya penulisan formal, informal, dan singkatan)
    beserta rating dan label aktual Positif/Negatif.
    """
    positives = [
        ("Aplikasi BRImo sangat membantu untuk transaksi sehari-hari, transfer cepat dan tampilan mudah dipahami.", 5),
        ("Fitur QRIS di BRImo mantap banget, bayar di mana saja jadi praktis tanpa bawa uang tunai.", 5),
        ("Sangat puas pakai BRImo, buka rekening dan cek mutasi gampang tidak perlu antre ke bank.", 5),
        ("Tampilan barunya keren dan ringan, proses login pakai sidik jari juga cepat sekali.", 5),
        ("Top up e-wallet dan beli pulsa lewat BRImo lancar jaya, admin murah dan langsung masuk.", 5),
        ("Alhamdulillah aplikasi mobile banking BRI ini mempermudah pekerjaan saya, fitur lengkap dan aman.", 5),
        ("Bagus sekali aplikasinya, transfer antar bank pakai BI Fast cuma dua ribu lima ratus dan instan.", 5),
        ("Sangat recommended! Bayar tagihan listrik, air, dan internet bisa dari rumah dalam hitungan detik.", 5),
        ("Saya suka fitur catatan keuangan di BRImo, pengeluaran bulanan jadi lebih terkontrol.", 4),
        ("Aplikasi perbankan digital terbaik menurut saya, jarang kendala dan cs responsif.", 5),
        ("Mudah digunakan oleh orang tua sekalipun, menunya jelas dan tidak membingungkan.", 5),
        ("Tarik tunai tanpa kartu sangat membantu saat lupa bawa dompet, prosesnya cepat.", 5),
        ("Update terbaru membuat aplikasi semakin stabil dan cepat saat membuka riwayat transaksi.", 4),
        ("Layanan BRImo sangat memuaskan, setor dan tarik tunai lewat agen atau ATM jadi simpel.", 5),
        ("Keamanan berlapis bikin tenang bertransaksi, notifikasi masuk real time setiap ada mutasi.", 5),
        ("Keren banget BRImo sekarang ada fitur investasi emas dan reksadana, lengkap dalam satu genggaman.", 5),
        ("Pengalaman pakai BRImo sejauh ini mantap, transaksi luar negeri dan valas juga mudah.", 4),
        ("Terima kasih BRI, aplikasi sangat membantu UMKM untuk menerima pembayaran QRIS dengan cepat.", 5),
        ("Proses registrasi akun baru di HP lancar tanpa harus datang ke kantor cabang.", 5),
        ("Sangat efisien dan hemat waktu, semua kebutuhan perbankan beres pakai satu aplikasi.", 5),
        ("Aplikasinya ringan, tidak boros kuota, dan respon menunya sangat cepat.", 4),
        ("Fitur debit virtual dan pengajuan pinjaman sangat memudahkan nasabah.", 5),
        ("Sudah bertahun-tahun pakai BRImo, selalu puas dengan kecepatan transfer dan keandalannya.", 5),
        ("Tampilan UI modern, bersih, dan nyaman dilihat mata. Good job tim pengembang!", 5),
        ("Pembayaran BPJS dan pajak kendaraan lewat BRImo berhasil tanpa hambatan.", 5),
        ("Mantap, sekarang bisa pantau saldo tabungan dan deposito kapan saja dengan praktis.", 4),
        ("Aplikasi yang sangat bagus, memudahkan saya kirim uang ke keluarga di kampung.", 5),
        ("Fitur scan QRIS langsung terbaca cepat meski kamera HP kurang terang.", 4),
        ("Sangat terbantu dengan adanya bukti transaksi yang mudah dibagikan ke WhatsApp.", 5),
        ("Pelayanan digital BRI makin maju, BRImo benar-benar solutif untuk transaksi harian.", 5),
        ("Login face recognition berfungsi mulus, tidak perlu ketik password panjang lagi.", 5),
        ("Cocok banget buat anak muda maupun pekerja, transaksi serba cepat dan aman.", 5),
        ("Beli tiket kereta dan pembayaran e-commerce lewat BRIVA langsung terverifikasi otomatis.", 5),
        ("Aplikasi mudah digunakan dan fiturnya selalu berkembang sesuai kebutuhan nasabah.", 5),
        ("Jarang sekali bermasalah, koneksi lancar meski pakai jaringan seluler biasa.", 4),
        ("Top banget, fitur fast menu di halaman depan mempercepat saat mau bayar QRIS.", 5),
        ("Sangat membantu dalam mengelola keuangan bisnis kecil saya setiap hari.", 5),
        ("Mutasi rekening bisa diunduh dalam bentuk PDF, sangat berguna untuk keperluan administrasi.", 5),
        ("Proses ganti perangkat di BRImo sekarang lebih jelas petunjuknya dan berhasil cepat.", 4),
        ("Aplikasi terbaik, transaksi tengah malam pun tetap lancar dan langsung masuk ke penerima.", 5),
        ("Sangat puas, biaya admin jelas dan tidak ada potongan aneh-aneh.", 5),
        ("Kemudahan cek saldo dan transfer bikin saya tidak pernah telat bayar tagihan.", 4),
        ("Tampilannya rapi, ikon fitur mudah dikenali, pengguna baru pasti langsung paham.", 5),
        ("BRImo membantu sekali waktu darurat butuh transfer cepat ke rumah sakit.", 5),
        ("Fitur auto debit dan pengingat tagihan sangat bermanfaat untuk bayar cicilan tepat waktu.", 4),
        ("Kinerja aplikasi makin oke setelah pembaruan versi terbaru, loading jauh lebih ngebut.", 5),
        ("Praktis banget buat bayar belanjaan di minimarket pakai QRIS BRImo.", 5),
        ("Sangat bagus dan terpercaya, sudah menjadi aplikasi andalan untuk urusan finansial.", 5),
        ("Proses pengaduan transaksi di pusat bantuan aplikasi cepat ditanggapi.", 4),
        ("Aplikasi perbankan paling lengkap fiturnya, dari transfer sampai bayar kartu kredit ada.", 5),
        ("Senang pakai BRImo karena promo cashback QRIS sering muncul dan lumayan menghemat.", 5),
        ("Lancar banget buat top up saldo DANA, GoPay, dan ShopeePay tanpa kendala.", 5),
        ("Keamanan pin dan OTP sangat terjaga, saya merasa aman menyimpan tabungan di BRI.", 5),
        ("Sangat mudah dipelajari, fitur transfer terjadwal membantu kirim uang rutin bulanan.", 4),
        ("Aplikasi ini benar-benar memudahkan hidup di era digital, salut buat BRI.", 5),
        ("Cepat, aman, dan terpercaya. Semoga ke depannya performa tetap dipertahankan.", 5),
        ("Suka sama fitur personalisasi menu utama, fitur favorit bisa ditaruh paling atas.", 4),
        ("Transaksi BRIVA lancar terus setiap bayar belanja online, langsung lunas.", 5),
        ("Tidak perlu antre panjang di bank lagi karena hampir semua layanan sudah ada di BRImo.", 5),
        ("Aplikasi sangat stabil, tidak pernah force close di HP saya.", 5),
        ("Kualitas layanan mobile banking BRI semakin bagus dan memanjakan nasabah.", 5),
        ("Sangat memudahkan transaksi antar bank tanpa biaya mahal berkat BI Fast.", 5),
        ("Bagus banget, tarik tunai di Indomaret dan ATM BRI tanpa kartu sukses terus.", 5),
        ("Informatif dan user friendly, cocok untuk kebutuhan transaksi pribadi maupun usaha.", 4),
        ("Mantap jaya BRImo, transfer pagi siang malam selalu masuk tepat waktu.", 5),
        ("Aplikasi hebat, membantu sekali saat berbelanja di pasar yang sudah pakai QRIS.", 5),
        ("Fitur cetak resi dan riwayat sangat rapi, memudahkan pembukuan harian saya.", 4),
        ("Pelayanan BRImo memuaskan, kecepatan proses transaksi patut diacungi jempol.", 5),
        ("Saya sangat merekomendasikan BRImo karena stabilitas dan kelengkapan fiturnya.", 5),
        ("Mudah dipakai, responsif, dan sangat membantu aktivitas keuangan keluarga.", 5),
        ("Pembaruan kali ini sangat terasa perbedaannya, buka aplikasi langsung masuk tanpa lemot.", 5),
        ("Semua transaksi berjalan mulus, kode OTP masuk dalam hitungan detik.", 5),
        ("Aplikasi mobile banking yang paling sering saya pakai karena praktis dan tidak ribet.", 5),
        ("Terima kasih, fitur pembelian paket data sangat membantu saat kuota habis mendadak.", 4),
        ("Keren dan modern, fitur valas dan transfer internasionalnya juga sangat membantu.", 5),
    ]

    negatives = [
        ("Aplikasi sering error dan force close setiap mau buka menu transfer, sangat mengganggu.", 1),
        ("Kecewa banget setelah update malah sering gangguan koneksi padahal sinyal internet bagus.", 1),
        ("Proses login sangat lambat dan sering muncul keterangan sesi habis padahal baru masuk.", 2),
        ("Susah sekali verifikasi wajah dan OTP tidak masuk-masuk saat mau aktivasi ulang.", 1),
        ("Kenapa BRImo sering maintenance di jam sibuk? Mau bayar belanjaan jadi gagal terus.", 1),
        ("Aplikasi lemot banget saat buka riwayat mutasi, muter-muter terus tidak muncul.", 2),
        ("Saldo sudah terpotong tapi transfer gagal dan uang belum kembali sampai sekarang, tolong perbaiki!", 1),
        ("Scan QRIS sering gagal membaca kode dan kamera buram di versi terbaru.", 2),
        ("Parah, akun tiba-tiba terblokir padahal tidak salah memasukkan PIN maupun password.", 1),
        ("Ukuran aplikasi terlalu besar dan bikin HP terasa berat serta panas saat dibuka.", 2),
        ("Setiap kali ganti HP proses verifikasi sangat ribet, harus ke kantor cabang segala.", 2),
        ("Sering muncul pesan maaf sistem sedang sibuk saat gajian, sangat menyulitkan nasabah.", 1),
        ("Notifikasi transaksi masuk sering telat atau bahkan tidak muncul sama sekali.", 2),
        ("Tombol login sidik jari sering error setelah pembaruan, harus ketik password berulang kali.", 2),
        ("Kecewa dengan layanan CS di aplikasi yang responnya lama dan jawabannya berbelit.", 1),
        ("Gagal terus saat mau top up e-wallet, keterangannya transaksi tidak dapat diproses.", 1),
        ("Aplikasi berat dan sering macet di halaman utama, tolong optimalkan performanya.", 2),
        ("Kode OTP SMS makan pulsa banyak tapi tetap gagal verifikasi terus menerus.", 1),
        ("Mengapa biaya admin dan potongan terasa membingungkan, riwayatnya tidak jelas.", 2),
        ("Baru buka aplikasi langsung keluar sendiri, sudah install ulang tetap saja crash.", 1),
        ("Menu BI Fast sering tidak bisa dipilih dan muncul pesan error jaringan tidak stabil.", 2),
        ("Tampilan baru justru membingungkan, letak menu penting berubah-ubah dan sulit dicari.", 2),
        ("Sangat buruk pengalaman hari ini, mau tarik tunai tanpa kartu kode tidak muncul.", 1),
        ("Aplikasi tidak bisa dibuka setelah update sistem operasi, mohon segera diperbaiki bug ini.", 1),
        ("Loading lama sekali saat cek saldo, padahal aplikasi lain lancar-lancar saja.", 2),
        ("Transaksi QRIS gagal tapi saldo langsung berkurang, proses pengembalian dana lama.", 1),
        ("Sering logout sendiri tanpa sebab yang jelas, sangat merepotkan saat buru-buru.", 2),
        ("Fitur catatan keuangan sering menampilkan angka yang tidak sesuai dengan mutasi asli.", 2),
        ("Susah banget daftar akun baru, foto KTP selalu ditolak sistem padahal sudah jelas.", 1),
        ("Aplikasi sering hang ketika mau konfirmasi PIN transaksi, bikin takut salah pencet.", 1),
        ("Tolong perbaiki servernya, hampir tiap akhir bulan aplikasi tidak bisa diakses sama sekali.", 1),
        ("Pembayaran tagihan listrik gagal berulang kali dengan kode kesalahan yang tidak jelas.", 2),
        ("Tidak ramah pengguna setelah update, terlalu banyak banner iklan mengganggu di beranda.", 2),
        ("Proses unggah dokumen dan verifikasi video call sering terputus di tengah jalan.", 1),
        ("Sangat mengecewakan, butuh transfer mendadak malah aplikasi error terus dari pagi.", 1),
        ("Kenapa sekarang aplikasi makin lemot dan boros baterai dibanding versi lama?", 2),
        ("Bukti transfer sering tidak bisa disimpan ke galeri HP setelah pembaruan.", 2),
        ("Password dinyatakan salah terus padahal sudah dicatat dengan benar, bikin akun terkunci.", 1),
        ("Sering error saat memilih bank tujuan transfer, daftar bank tidak mau muncul.", 2),
        ("Aplikasi sering mengalami bug di halaman login, layar putih kosong saja.", 1),
        ("Keamanan memang penting tapi verifikasi berulang kali ini terlalu menyulitkan nasabah.", 2),
        ("Sinyal penuh 4G tetap dibilang koneksi terputus, server BRImo sepertinya bermasalah.", 1),
        ("Sangat lambat responnya saat membuka menu BRIVA, bikin transaksi jadi kedaluwarsa.", 2),
        ("Tolong dengarkan keluhan pengguna, aplikasi sering lag dan tidak responsif.", 2),
        ("Gagal melakukan pembelian pulsa tapi saldo terdebet, sangat merugikan pengguna.", 1),
        ("Tampilan loading terlalu lama membuat saya sering beralih ke bank lain saat darurat.", 2),
        ("Fitur login biometrik tiba-tiba nonaktif sendiri setiap habis ada update kecil.", 2),
        ("Aplikasi kacau setelah pembaruan, banyak tombol yang tidak berfungsi saat diklik.", 1),
        ("Pesan error muncul terus menerus saat ingin mengunduh e-statement rekening.", 2),
        ("Sering terjadi gangguan mendadak tanpa pemberitahuan sebelumnya kepada nasabah.", 1),
        ("Perlu perbaikan besar pada kestabilan server dan kecepatan respon aplikasi BRImo.", 2),
        ("Sangat menyusahkan kalau mau transaksi cepat tapi aplikasinya malah error melulu.", 1),
        ("Sudah coba hapus cache dan install ulang tetap saja gagal masuk ke beranda.", 1),
        ("Sangat kecewa, proses pengembalian dana transaksi gagal memakan waktu berminggu-minggu.", 1),
        ("Aplikasi sering crash di tengah proses pembayaran sehingga harus mengulang dari awal.", 2),
        ("Kamera scan QRIS tidak fokus dan sering tertutup sendiri saat diarahkan ke barcode.", 2),
        ("Layanan sering down di tanggal muda, sangat mengganggu aktivitas pembayaran tagihan.", 1),
        ("Sistem verifikasi perangkat baru sangat menyulitkan bagi pengguna yang ganti HP.", 2),
        ("Menu riwayat transaksi hanya muncul beberapa hari saja, sisanya gagal dimuat.", 2),
        ("Banyak bug mengganggu, mohon tim developer segera merilis perbaikan yang stabil.", 2),
        ("Aplikasi sering error saat digunakan pada jam istirahat siang.", 2),
        ("Proses pembukaan rekening gagal di tahap akhir padahal data sudah terisi lengkap.", 1),
        ("Tidak bisa masuk aplikasi karena error server internal, sangat menghambat pekerjaan.", 1),
        ("Kinerja aplikasi menurun drastis, sering macet dan lambat merespon sentuhan.", 2),
        ("Sangat frustrasi pakai aplikasi ini kalau lagi butuh transfer cepat malah gangguan.", 1),
        ("Kode token dan OTP sering kedaluwarsa sebelum SMS diterima karena server lambat.", 1),
        ("Tolong perbaiki fitur mutasi agar tidak selalu gagal memuat data bulan lalu.", 2),
        ("Aplikasi sering macet dan memaksa pengguna keluar dari sesi login secara tiba-tiba.", 1),
        ("Sangat buruk performa update kali ini, banyak keluhan belum juga diselesaikan.", 1),
        ("Gagal bayar QRIS berulang kali padahal saldo mencukupi dan jaringan lancar.", 1),
        ("Aplikasi BRImo sering error, lambat, dan susah login saat dibutuhkan mendadak.", 1),
        ("Fitur transfer terjadwal kadang tidak berjalan dan tidak ada notifikasi kegagalan.", 2),
        ("Layar sering freeze di halaman konfirmasi pembayaran, sangat mengkhawatirkan.", 1),
        ("Kecewa berat karena aplikasi terus meminta update padahal memori HP terbatas dan tetap error.", 2),
        ("Sulit digunakan saat jaringan agak lambat, langsung muncul pesan kesalahan sistem.", 2),
    ]

    names = [
        "Rizky Pratama", "Siti Nurhaliza", "Budi Santoso", "Dewi Lestari", "Andi Wijaya",
        "Putri Maharani", "Fajar Nugroho", "Nadia Kusuma", "Hendro Saputra", "Ayu Wulandari",
        "Dimas Saputro", "Fitri Handayani", "Bagas Kurniawan", "Lina Marlina", "Reza Pahlevi",
        "Tari Anggraini", "Yusuf Hidayat", "Maya Sari", "Ilham Ramadhan", "Rina Oktaviani",
        "Agus Setiawan", "Wulan Dari", "Hafiz Maulana", "Citra Kirana", "Arif Rahman",
        "Melati Putri", "Dedi Suryadi", "Indah Permata", "Taufik Hidayat", "Nia Rahmawati"
    ]

    combined = []
    # Interleave positives and negatives across recent dates in 2026
    base_date = datetime(2026, 6, 1)
    max_len = max(len(positives), len(negatives))
    idx = 0
    for i in range(max_len):
        if i < len(positives):
            text, rating = positives[i]
            dt = (base_date + timedelta(days=idx % 160)).strftime("%Y-%m-%d")
            combined.append({
                "nama_pengguna": names[idx % len(names)],
                "isi_ulasan": text,
                "rating": rating,
                "tanggal_ulasan": dt,
                "label_aktual": "Positif",
            })
            idx += 1
        if i < len(negatives):
            text, rating = negatives[i]
            dt = (base_date + timedelta(days=idx % 160)).strftime("%Y-%m-%d")
            combined.append({
                "nama_pengguna": names[idx % len(names)],
                "isi_ulasan": text,
                "rating": rating,
                "tanggal_ulasan": dt,
                "label_aktual": "Negatif",
            })
            idx += 1

    return combined


def seed_initial_data():
    """Mengisi akun admin default dan dataset awal ulasan BRImo jika database masih kosong."""
    init_db()
    conn = get_connection()
    cur = conn.cursor()

    # Pastikan akun admin default tersedia
    cur.execute("SELECT id_admin FROM Admin WHERE username = ?", ("admin",))
    admin_row = cur.fetchone()
    if not admin_row:
        cur.execute(
            "INSERT INTO Admin (username, password, nama) VALUES (?, ?, ?)",
            ("admin", generate_password_hash("admin123"), "Adrian & Afansyah (Admin)"),
        )
        admin_id = cur.lastrowid
    else:
        admin_id = admin_row["id_admin"]

    # Seed dataset ulasan jika tabel Ulasan masih kosong
    cur.execute("SELECT COUNT(*) AS cnt FROM Ulasan")
    count = cur.fetchone()["cnt"]
    if count == 0:
        reviews = _sample_reviews()
        cur.executemany(
            """
            INSERT INTO Ulasan (id_admin, nama_pengguna, isi_ulasan, rating, tanggal_ulasan, label_aktual)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    admin_id,
                    r["nama_pengguna"],
                    r["isi_ulasan"],
                    r["rating"],
                    r["tanggal_ulasan"],
                    r["label_aktual"],
                )
                for r in reviews
            ],
        )

    conn.commit()
    conn.close()
