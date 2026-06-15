# Tugas Besar Jaringan Komputer: Sistem Client-Proxy-Server Berbasis Python

Repositori ini berisi implementasi Tugas Besar Mata Kuliah Jaringan Komputer (S1 Informatika, Universitas Telkom). Proyek ini mengimplementasikan sistem komunikasi jaringan _webserver_ menggunakan _socket programming_ murni pada Python untuk mengevaluasi kinerja protokol TCP (HTTP) dan UDP (Quality of Service).

## Arsitektur Sistem

Sistem ini menggunakan arsitektur perantara terpusat yang terbagi menjadi tiga komponen utama:

1. **Client (`client.py`)**: Bertindak sebagai peminta layanan. Klien menggunakan TCP untuk meminta dokumen web melalui proksi, dan UDP untuk mengirim paket pengujian langsung ke peladen.
2. **Proxy Server (`proxy.py`)**: Berjalan pada port `8080`. Berfungsi sebagai _forwarder_ permintaan HTTP dari klien ke peladen utama. Proksi ini dilengkapi dengan sistem penyimpanan sementara (_Caching_) untuk mengoptimalkan waktu respons.
3. **Web Server (`webserver.py`)**: Berjalan ganda pada port TCP `8000` (untuk melayani file statis HTTP) dan port UDP `9000` (sebagai _Echo Server_ untuk membalas _ping_ QoS).

## Fitur Utama

- **Multithreading Konkuren**: Menerapkan model _Thread-per-Connection_ pada Web Server dan Proxy untuk melayani banyak klien secara bersamaan tanpa _blocking_.
- **HTTP Forwarding & Caching**: Proksi secara cerdas menyimpan salinan berkas di direktori `cache_data/`. Jika terjadi _Cache HIT_, respons diberikan seketika (latensi ~10ms). Jika _Cache MISS_, proksi meneruskan ke server (latensi ~1000ms).
- **Evaluasi Quality of Service (QoS)**: Modul klien dilengkapi penghitung statistik UDP untuk mengukur _Round Trip Time_ (RTT), persentase _Packet Loss_, _Jitter_, dan _Throughput_.
- **Fault Injection & Error Handling**: Simulasi galat buatan untuk memicu status HTTP `404 Not Found`, `500 Internal Server Error`, `502 Bad Gateway`, dan `504 Gateway Timeout`.

## Struktur Berkas

- `webserver.py` : Skrip peladen utama (TCP & UDP).
- `proxy.py` : Skrip peladen proksi dan algoritma _caching_.
- `client.py` : Skrip klien tunggal dengan parameter `-mode tcp` atau `-mode udp`.
- `tester.py` : Skrip pengujian otomatis yang menjalankan 5 klien konkuren secara paralel untuk menguji beban sistem.

## Cara Penggunaan dan Eksekusi

### 1. Prasyarat

- Python 3.14.3 terinstal di sistem Anda.
- Pustaka standar Python (tidak memerlukan instalasi pip tambahan).

_Catatan: Jika dijalankan di perangkat/laptop yang berbeda, pastikan untuk mengubah variabel `SERVER_HOST` dan `PROXY_HOST` di dalam kode sumber sesuai dengan IP Address perangkat Anda._

### 2. Langkah Eksekusi

Buka terminal/Command Prompt (disarankan menggunakan lebih dari satu jendela terminal) dan jalankan secara berurutan:

**Terminal 1: Jalankan Web Server**

```bash
python webserver.py
```

**Terminal 2: Jalankan Proxy Server**

```bash
python proxy.py
```

**Terminal 3: Pengujian Beban (Tester)**
Skrip tester.py akan menyimulasikan 5 klien yang menembakkan permintaan secara serentak.

```bash
python tester.py
```

### 3. Pencatatan Log

Setiap komponen akan menghasilkan file rekam jejaknya masing-masing secara otomatis di dalam direktori proyek:

- `log_webserver.txt`
- `log_proxy.txt`
- `log_client.txt`

## 👥 Tim Pengembang

**Kelompok 3 - IF-48-06**

- **Farrel Malik Pirade** (103012400068)
- **Hamam Nashiruddin** (103012400118)
- **Ghifari Nurwafi Yoga** (103012400020)

---

_Dibuat untuk memenuhi kriteria penilaian Tugas Besar Jaringan Komputer 2026._
