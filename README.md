# tubes-final-pcd — Deteksi & Analisis Kemacetan Lalu Lintas dari Drone (Kelompok 8)

Repositori rancangan alur (*end-to-end pipeline*) pengolahan data hingga evaluasi kinerja model untuk topik **Deteksi dan Analisis Kemacetan Lalu Lintas dari Citra/Video Drone** menggunakan dataset **VisDrone**.

![Diagram Pipeline Kelompok 8](pipeline_kemacetan_kelompok8.png)

## Isi Repositori

| Berkas | Deskripsi |
| :--- | :--- |
| `Rancangan_Alur_Kelompok8_Kemacetan_Drone.pdf` | Laporan lengkap (6 halaman A4) siap baca dan cetak. |
| `Rancangan_Alur_Kelompok8_Kemacetan_Drone.tex` | Sumber LaTeX laporan beserta tabel dan gambar tersemat. |
| `Rancangan_Alur_Kelompok8_Kemacetan_Drone.md` | Versi Markdown ringkas untuk pratinjau cepat di GitHub. |
| `flowchart_pipeline.mmd` | Kode diagram alur sistem berbasis Mermaid.js (`flowchart TD`). |
| `generate_flowchart_png.py` | Skrip Python (`matplotlib`) untuk merender diagram ke PNG 300 DPI. |
| `pipeline_kemacetan_kelompok8.png` | Gambar diagram alur pipeline beresolusi tinggi (`3610 × 4270` px). |

## Setup Dataset Lokal (`VisDrone_Dataset/`)

Folder `VisDrone_Dataset/` (~2,16 GB) dikecualikan dari repositori Git melalui `.gitignore`. Rekan kelompok dapat mengunduhnya dari Kaggle:

1. Unduh dataset VisDrone: [`banuprasadb/visdrone-dataset`](https://www.kaggle.com/datasets/banuprasadb/visdrone-dataset)
2. Ekstrak ke dalam root folder proyek sehingga strukturnya menjadi `VisDrone_Dataset/` (berisi `VisDrone2019-DET-train`, `VisDrone2019-DET-val`, `VisDrone2019-DET-test-dev`, `VisDrone2019-DET-test-challenge`, dan `visdrone.yaml`).

## Regenerasi Diagram & PDF

- **Render ulang diagram PNG:**
  ```powershell
  python generate_flowchart_png.py
  ```
- **Kompilasi ulang PDF (MiKTeX / TeX Live):**
  ```powershell
  pdflatex -interaction=nonstopmode Rancangan_Alur_Kelompok8_Kemacetan_Drone.tex
  ```
