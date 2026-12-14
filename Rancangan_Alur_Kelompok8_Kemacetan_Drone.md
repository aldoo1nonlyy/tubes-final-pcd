# Rancangan Alur Sistem (*End-to-End Pipeline*): Deteksi & Analisis Kemacetan Lalu Lintas dari Drone

**Kelompok 8 — Sistem Transportasi Cerdas (ITS)**  
**Sumber Dataset Lokal:** `VisDrone_Dataset/` ([Kaggle: `banuprasadb/visdrone-dataset`](https://www.kaggle.com/datasets/banuprasadb/visdrone-dataset))  
**Tujuan Akhir:** Mengklasifikasikan kondisi lalu lintas badan jalan menjadi **`Lancar`**, **`Padat Merayap`**, atau **`Macet`** (bukan sekadar menghitung jumlah kendaraan).

---

## Gambaran Alur Kerja (Dari Data Mentah hingga Evaluasi)

Alur sistem Kelompok 8 berjalan berurutan dalam **5 tahap utama**:

1. **Input & Filter Data:** Membaca gambar dan label YOLO dari `VisDrone_Dataset` → menyaring **7 kelas kendaraan bermotor saja** (`ID 3–9`) dan membuang pejalan kaki/sepeda (`ID 0–2`).
2. **Preprocessing & Augmentasi:** Membersihkan label cacat (seperti tinggi kotak `0.0`), menangani foto kosong kendaraan, menyamakan ID ke `0–6`, menyiapkan resolusi `1280×1280` + *Tiling/SAHI* untuk objek kecil, dan memberi augmentasi aman drone.
3. **Pelatihan Model Deteksi:** Melatih **YOLOv11-P2** (ditambah *head P2* untuk kendaraan mini) dengan `max_det=1000` *(opsional ditambah ByteTrack/BoT-SORT jika memakai video)*.
4. **Analisis Kemacetan (Inti Kelompok 8):** Memilih kendaraan di dalam **ROI badan jalan**, menghitung **ROR (% luas jalan tertutup)** dan **jarak antar-mobil ($d_{\text{norm}}$)** *(+ kecepatan jika video)*, lalu menentukan status **`Lancar`**, **`Padat Merayap`**, atau **`Macet`**.
5. **Output Visual & Evaluasi Kinerja:** Menampilkan overlay ROI, kotak kendaraan, *heatmap*, dan panel status di layar, lalu mengevaluasi akurasi detektor (`mAP`, $AP_{\text{small}}$, `FPS`) serta akurasi status kemacetan (`Confusion Matrix`, `Accuracy`, `Macro F1-Score`).

---

## Tahap 1: Pemahaman Data & *Class Filtering* (`VisDrone_Dataset`)

### 1.1 Struktur Aktual Dataset di Workspace
Hasil pemeriksaan langsung pada folder `VisDrone_Dataset` menunjukkan bahwa dataset sudah dikemas dalam format **YOLO 10 kelas** melalui [visdrone.yaml](file:///c:/Users/ADVAN/Documents/Project/tubes-final-pcd/VisDrone_Dataset/visdrone.yaml) (kelas asli VisDrone `ignored regions` dan `others` sudah dihapus oleh pembuat dataset):

| Folder Split | Jumlah Foto | File Label (`.txt`) | Total Kotak Asli | Kotak Kendaraan (`ID 3–9`) | Maks. Kendaraan / Foto | Resolusi Sampel Utama |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `VisDrone2019-DET-train` | **6.471** | 6.471 | 343.205 | **226.329** | **364** | `1360×765`, `960×540` |
| `VisDrone2019-DET-val` | **548** | 548 | 38.759 | **23.503** | 160 | `960×540`, `1360×765`, `1920×1080` |
| `VisDrone2019-DET-test-dev` | **1.610** | 1.610 | 75.102 | **46.418** | 196 | `1360×765`, `1920×1080`, `960×540` |
| `VisDrone2019-DET-test-challenge` | **1.580** | *(tanpa label)* | — | — | — | `1360×765`, `960×540`, `1920×1080` |

### 1.2 Ciri Khas Data yang Terbukti dari Dataset
1. **Dominasi Objek Sangat Kecil:** Sebanyak **62,2%** kotak kendaraan di `train` (`140.723` kotak), **56,8%** di `val`, dan **63,8%** di `test-dev` berukuran sangat kecil (`lebar < 0,025` atau `tinggi < 0,03`).
2. **Kepadatan Sangat Tinggi:** Satu foto di `train` bisa berisi hingga **364 kendaraan** (dan hingga `902` objek total jika digabung pejalan kaki), jauh melampaui batas bawaan detektor YOLO (`300`).
3. **Sudut Pandang & Kondisi Beragam:** Sudut drone bervariasi dari tegak hingga miring (*oblique*), disertai variasi siang/malam, bayangan gedung, dan truk/bus yang menutupi motor/mobil (*occlusion*).

### 1.3 Strategi *Class Filtering* (10 Kelas → 7 Kelas Kendaraan)
Setiap baris pada `labels/*.txt` berformat `<id_kelas> <x_tengah> <y_tengah> <lebar> <tinggi>` bernilai `0–1`. Pada data `train`, sebanyak **116.876 objek (~34%)** adalah pejalan kaki dan sepeda yang tidak membentuk kemacetan kendaraan bermotor, sehingga disaring sebagai berikut:

| ID Asli (`visdrone.yaml`) | Nama Kelas | Jumlah di `Train` | Keputusan | ID Baru (`visdrone_kemacetan.yaml`) | Alasan |
| :---: | :--- | :---: | :---: | :---: | :--- |
| `0` | `pedestrian` | 79.337 | **Dibuang** | — | Pejalan kaki di trotoar/penyeberangan, bukan antrean kendaraan. |
| `1` | `people` | 27.059 | **Dibuang** | — | Orang berdiri/duduk di pinggir jalan. |
| `2` | `bicycle` | 10.480 | **Dibuang** | — | Sepeda kayuh sering di bahu jalan/trotoar. |
| `3` | `car` | **144.867** | **Dipakai** | `0` | Kendaraan utama di jalan raya. |
| `4` | `van` | 24.956 | **Dipakai** | `1` | Kendaraan sedang pengisi ruang lajur. |
| `5` | `truck` | 12.875 | **Dipakai** | `2` | Kendaraan berat berkecepatan rendah. |
| `6` | `tricycle` | 4.812 | **Dipakai** | `3` | Roda tiga terbuka pengisi lajur kota. |
| `7` | `awning-tricycle` | 3.246 | **Dipakai** | `4` | Roda tiga beratap di lalu lintas padat. |
| `8` | `bus` | 5.926 | **Dipakai** | `5` | Angkutan besar (setara 2–3 mobil). |
| `9` | `motor` | 29.647 | **Dipakai** | `6` | Sepeda motor; sangat padat di celah antrean. |

---

## Tahap 2: *Preprocessing* & Augmentasi Data

### 2.1 Pembersihan Label (*Data Cleaning*)
1. **Menyaring Kelas & Memetakan ID Baru:** Hapus semua baris ber-ID `0, 1, 2`, lalu ubah ID `3–9` menjadi `0–6` (`car=0` sampai `motor=6`) dan simpan konfigurasi `visdrone_kemacetan.yaml` (`nc: 7`).
2. **Menghapus Kotak Cacat / Anomali:** Pemeriksaan isi label menemukan anomali nyata di `VisDrone2019-DET-train/labels/9999985_00000_d_0000020.txt` baris 11 (`3 0.437857 0.150476 0.002857 0.000000`, tinggi bernilai `0.0`). Kotak dengan `lebar <= 0`, `tinggi <= 0`, koordinat keluar rentang `[0, 1]`, atau ukuran piksel terlalu kecil (`< 4×4 px`) dibuang agar proses latih tidak error.
3. **Menangani Foto Tanpa Kendaraan:** Setelah kelas `0–2` dibuang, terdapat **176 foto di `train`**, **5 di `val`**, dan **31 di `test-dev`** yang memiliki `0` kendaraan. File `.txt` kosongnya tetap dipertahankan sebagai *negative sample* (latar belakang jalan/pejalan kaki) agar model belajar tidak salah menebak orang atau bayangan sebagai kendaraan.

### 2.2 Pembagian Data (*Train / Val / Test Split*)
- **Train (`6.471` foto):** Untuk melatih bobot model deteksi.
- **Validation (`548` foto):** Untuk memantau akurasi tiap epoch dan menyetel ambang batas.
- **Test-Dev (`1.610` foto):** Untuk menguji akurasi akhir model secara adil karena sudah memiliki label dan lokasi berbeda. *(Folder `test-challenge` berisi `1.580` foto tanpa label hanya dipakai untuk uji visual kualitatif).*
- **Subset Uji Kemacetan:** Dari `val` dan `test-dev`, diambil ~300–500 foto representatif untuk diberi label manual `Lancar`, `Padat Merayap`, dan `Macet` sebagai acuan evaluasi Tahap 4.

### 2.3 Penanganan Objek Kecil (*Small Objects*) & Augmentasi
Karena lebih dari separuh kendaraan berukuran mini (`< 32 px`):
1. **Resolusi Input `1280×1280`:** Melatih pada `imgsz=1280` (alih-alih `640`) menjaga detail motor dan mobil di foto `1360×765` dan `1920×1080` agar tidak buram.
2. ***Image Tiling* & SAHI:** Potong gambar besar menjadi petak `640×640` dengan irisan tumpang tindih (*overlap*) `20%` agar kendaraan tidak terpotong di tepi, lalu gabungkan deteksinya memakai **NMS**.
3. **Augmentasi yang Tepat:**
   - **Dipakai:** *Mosaic* (dimatikan pada 15 epoch terakhir), *Random Scale* (simulasi ketinggian drone), *HSV Color Jitter* (variasi cahaya/bayangan), *Horizontal Flip* (balik kiri-kanan), serta *Copy-Paste* ringan untuk membantu kelas minoritas (`awning-tricycle`, `tricycle`, `bus`).
   - **Dihindari:** *Vertical Flip* (membuat mobil terbalik melawan gravitasi) dan rotasi/kemiringan ekstrem (merusak bentuk kotak pembatas).

---

## Tahap 3: Pemodelan Deteksi Kendaraan (+ Opsional *Tracking*)

### 3.1 Pilihan Model: YOLOv11-P2 (atau YOLOv8-P2)
Model utama yang dipilih adalah **YOLOv11-P2**, yaitu varian YOLO dengan tambahan **P2 Detection Head (*stride* 4)**. Peta fitur P2 berukuran 2× lebih tajam dibanding YOLO standar (P3–P5), sehingga sangat efektif menangkap motor dan mobil kecil yang mendominasi `VisDrone_Dataset`.

| Model | Kelebihan | Kekurangan | Peran |
| :--- | :--- | :--- | :---: |
| **YOLOv11-P2 / YOLOv8-P2** | Tajam membaca objek kecil ($AP_{\text{small}}$ tinggi) dan tetap cepat (*real-time*). | Konsumsi VRAM ~15–20% lebih tinggi dari YOLO standar. | **Model Utama** |
| **YOLO Standar (P3–P5)** | Paling ringan dan paling cepat. | Banyak melewatkan motor/mobil jauh. | Pembanding (*Baseline*) |
| **RT-DETR** | Tanpa NMS, bagus untuk antrean super padat. | Berat di GPU dan butuh waktu latih lebih lama. | Alternatif |
| **Faster R-CNN** | Lokalisasi kotak sangat rapi. | Lambat (FPS rendah), kurang cocok *real-time*. | Kurang cocok |

### 3.2 Alur Pelatihan & Skenario Video
- **Pelatihan (*Training*):** Memakai bobot awal COCO (*transfer learning*), *loss function* **CIoU + DFL** (ketepatan kotak) dan **BCE** (klasifikasi 7 kelas), `imgsz=1280`, `epochs=100–120`, dan **`max_det=1000`** *(wajib dinaikkan dari bawaan 300 karena ada foto berisi 364 kendaraan)*.
- **Opsional Data Video (*VisDrone-VID*):** Jika input berupa video, tambahkan **ByteTrack** (menjaga nomor ID kendaraan saat tertutup kendaraan lain) atau **BoT-SORT** (mengoreksi goyangan kamera drone akibat angin sebelum menghitung kecepatan).

---

## Tahap 4: Logika Analisis Kemacetan (*Congestion Estimation*)

Ini adalah inti topik Kelompok 8: mengubah kumpulan kotak kendaraan menjadi label **`Lancar`**, **`Padat Merayap`**, atau **`Macet`** melalui 5 langkah:

1. **Tentukan Area Badan Jalan (ROI):** Tetapkan poligon area jalan aktif. Hanya kendaraan yang titik bawah-tengahnya berada di dalam ROI yang dihitung, sehingga kendaraan yang parkir di pinggir atau halaman gedung tidak memicu status macet palsu.
2. **Hitung *Road Occupancy Ratio* (ROR):**
   $$\text{ROR} = \frac{\text{Luas Gabungan Kotak Kendaraan di Dalam ROI}}{\text{Luas Total Poligon ROI}} \times 100\%$$
   *(Area kotak yang bertumpuk dihitung sekali saja agar hasil maksimal 100%).*
3. **Hitung Kepadatan & Jarak Antar-Kendaraan ($d_{\text{norm}}$):**
   - Hitung kepadatan berbobot sesuai jenis kendaraan (`motor` kecil, `car` standar, `bus/truck` besar).
   - Ukur jarak rata-rata tiap kendaraan ke tetangga terdekatnya, lalu **bagi dengan panjang rata-rata kendaraan** di dekatnya agar ukurannya tetap konsisten meski drone terbang lebih tinggi atau rendah.
4. **Estimasi Kecepatan & Waktu Diam *(Khusus Video)*:** Hitung laju perpindahan kendaraan per detik ($v_{\text{rel}}$) dan persentase kendaraan yang berhenti/merayap (*Dwell Time*) untuk membedakan jalan **ramai-lancar** vs **macet total**.
5. **Aturan Klasifikasi Status Kemacetan:**

| Status Akhir | Persen Jalan Tertutup (ROR) | Jarak Antar-Mobil ($d_{\text{norm}}$) | Kondisi Video *(Jika Video)* | Gambaran Kondisi Jalan |
| :--- | :---: | :---: | :--- | :--- |
| **Lancar** | `< 20%` | `> 2,4` *(renggang)* | Bergerak cepat, berhenti `< 15%` | Arus bebas, jarak antar-kendaraan luas. |
| **Padat Merayap** | `20% – 42%` | `1,45 – 2,4` *(mulai rapat)* | Melambat, berhenti `15% – 55%` | Jalan mulai penuh, antrean tersendat namun masih bergerak. |
| **Macet** | `> 42%` | `< 1,45` *(sangat rapat)* | Hampir diam, berhenti `> 55%` | Jalan penuh sesak, kendaraan berimpitan tertahan lama. |

*Aturan pengaman: bila hanya ada 0–2 kendaraan di ROI atau ROR $< 8\%$, status otomatis ditetapkan **Lancar**.*

---

## Tahap 5: Visualisasi Hasil (*Output* Sistem)

Sistem menampilkan hasil akhir secara visual dalam 4 lapisan di layar:
1. **Garis Batas ROI:** Poligon biru muda menandai badan jalan yang dievaluasi (kendaraan di luar garis diberi warna abu-abu).
2. **Kotak Kendaraan & Garis Kedekatan:** Kotak deteksi per kelas (+ garis tipis penghubung antar-mobil yang jaraknya rapat).
3. ***Heatmap* Kepadatan:** Warna merah-kuning di titik jalan yang paling padat untuk menyoroti lokasi penumpukan (*bottleneck*).
4. **Panel Status Kemacetan:** Banner status (**Hijau: `LANCAR`**, **Kuning: `PADAT MERAYAP`**, **Merah: `MACET`**), angka **ROR (%)**, rincian jumlah per jenis kendaraan di ROI, serta kecepatan proses (**FPS**).

---

## Tahap 6: Evaluasi Kinerja Model & Sistem

### 6.1 Tabel Metrik Evaluasi (Tahap Deteksi & Tahap Kemacetan)

| Tahap Uji | Metrik | Yang Diukur | Tujuan Pengujian |
| :--- | :--- | :--- | :--- |
| **Deteksi Objek** | **Precision & Recall** | Ketepatan tebakan vs kelengkapan objek ditemukan. | Mencegah bayangan tertebak sebagai mobil dan mencegah mobil terlewat. |
| **Deteksi Objek** | **mAP@0.5 & mAP@0.5:0.95** | Akurasi posisi dan ukuran kotak seluruh 7 kelas. | Menjamin luas kotak kendaraan tepat untuk menghitung ROR. |
| **Deteksi Objek** | **$AP_{\text{small}}$** | Akurasi khusus kendaraan $< 32 \times 32\text{ px}$ (~60% isi data). | Membuktikan manfaat resolusi `1280px`, *Tiling/SAHI*, dan *head* P2. |
| **Kecepatan** | **FPS & Latency (ms)** | Jumlah frame per detik & waktu proses per gambar. | Memastikan sistem mampu berjalan *real-time* ($\ge 25\text{--}30$ FPS tanpa SAHI). |
| **Status Kemacetan** | **Confusion Matrix ($3 \times 3$)** | Tabel perbandingan status prediksi vs label asli. | Melihat ada tidaknya kesalahan fatal (misal `Macet` ditebak `Lancar`). |
| **Status Kemacetan** | **Accuracy & Macro F1-Score** | Ketepatan total dan rata-rata seimbang per kelas status. | Mengukur performa klasifikasi kemacetan secara adil di semua kelas. |

### 6.2 Tantangan Nyata & Cara Mengatasinya
1. **Ketimpangan Kelas di `VisDrone_Dataset`:** `car` berjumlah `144.867` sedangkan `awning-tricycle` hanya `3.246` dan `bus` `5.926`. *Solusi:* Terapkan augmentasi *Copy-Paste* ringan pada kelas minoritas dan gunakan ROR berbasis luas area gabungan.
2. **Oklusi Kendaraan Berat:** Truk/bus menutupi motor saat macet. *Solusi:* Gunakan ambang NMS yang tidak terlalu ketat (`iou=0.55`) dan pelacak **ByteTrack** di video.
3. **Perubahan Ketinggian Drone:** Skala piksel berubah saat drone naik/turun. *Solusi:* Jarak antar-mobil ($d_{\text{norm}}$) dan kecepatan ($v_{\text{rel}}$) dinormalisasi terhadap ukuran panjang mobil di sekitarnya.
4. **Malam Hari & Bayangan Gedung:** *Solusi:* Gunakan augmentasi kecerahan (*HSV Jitter*) dan *head* P2 agar model fokus pada bentuk bodi kendaraan.
