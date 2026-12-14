"""
Skrip Generator Diagram Alur Sederhana — Kelompok 8 (VisDrone Traffic Congestion).

Menghasilkan diagram pipeline end-to-end yang ringkas, linear, dan mudah dipahami
dalam resolusi tinggi (300 DPI) untuk laporan Word/PDF maupun slide presentasi.

Keluaran:
    pipeline_kemacetan_kelompok8.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


# =============================================================================
# PALET WARNA BERSIH & KONTRAS TINGGI
# =============================================================================
PALETTE = {
    "bg": "#F8FAFC",
    "title": "#0F172A",
    "subtitle": "#475569",
    "sg1": {"fill": "#EFF6FF", "edge": "#2563EB", "badge": "#1D4ED8", "node_edge": "#3B82F6"},
    "sg2": {"fill": "#ECFDF5", "edge": "#059669", "badge": "#047857", "node_edge": "#10B981"},
    "sg3": {"fill": "#FFF7ED", "edge": "#EA580C", "badge": "#C2410C", "node_edge": "#F97316"},
    "sg4": {"fill": "#FAF5FF", "edge": "#7C3AED", "badge": "#6D28D9", "node_edge": "#8B5CF6"},
    "sg5": {"fill": "#F1F5F9", "edge": "#334155", "badge": "#1E293B", "node_edge": "#475569"},
    "lancar": {"fill": "#DCFCE7", "edge": "#15803D", "title": "#14532D"},
    "padat": {"fill": "#FEF3C7", "edge": "#D97706", "title": "#78350F"},
    "macet": {"fill": "#FEE2E2", "edge": "#DC2626", "title": "#7F1D1D"},
    "arrow": "#334155",
}


# =============================================================================
# HELPER PENGGAMBARAN KOMPONEN
# =============================================================================
def draw_subgraph(ax, x, y, w, h, title, theme):
    """Menggambar kotak kelompok tahap dengan label badge di sudut kiri atas."""
    container = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=1.1",
        facecolor=theme["fill"],
        edgecolor=theme["edge"],
        linewidth=1.8,
        zorder=1,
    )
    ax.add_patch(container)

    badge_w = max(18.0, len(title) * 0.70 + 3.2)
    badge_h = 2.4
    badge = FancyBboxPatch(
        (x + 1.5, y + h - badge_h - 0.7),
        badge_w,
        badge_h,
        boxstyle="round,pad=0.0,rounding_size=0.5",
        facecolor=theme["badge"],
        edgecolor="none",
        zorder=2,
    )
    ax.add_patch(badge)
    ax.text(
        x + 1.5 + badge_w / 2.0,
        y + h - badge_h / 2.0 - 0.7,
        title,
        ha="center",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color="#FFFFFF",
        family="DejaVu Sans",
        zorder=3,
    )


def draw_node(ax, cx, cy, w, h, title, subtitle="", fill="#FFFFFF", edge="#3B82F6", title_color="#0F172A"):
    """Menggambar kotak langkah proses dengan teks judul dan keterangan singkat."""
    shadow = FancyBboxPatch(
        (cx - w / 2.0 + 0.35, cy - h / 2.0 - 0.35),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.7",
        facecolor="#CBD5E1",
        edgecolor="none",
        alpha=0.45,
        zorder=2,
    )
    ax.add_patch(shadow)

    box = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.7",
        facecolor=fill,
        edgecolor=edge,
        linewidth=1.5,
        zorder=3,
    )
    ax.add_patch(box)

    if subtitle:
        ax.text(
            cx,
            cy + h * 0.17,
            title,
            ha="center",
            va="center",
            fontsize=9.6,
            fontweight="bold",
            color=title_color,
            family="DejaVu Sans",
            zorder=4,
        )
        ax.text(
            cx,
            cy - h * 0.21,
            subtitle,
            ha="center",
            va="center",
            fontsize=8.2,
            color="#334155",
            family="DejaVu Sans",
            zorder=4,
        )
    else:
        ax.text(
            cx,
            cy,
            title,
            ha="center",
            va="center",
            fontsize=9.6,
            fontweight="bold",
            color=title_color,
            family="DejaVu Sans",
            zorder=4,
        )


def draw_arrow(ax, start, end):
    """Menggambar panah lurus antar-langkah."""
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>,head_length=5.5,head_width=3.2",
        linewidth=1.6,
        color=PALETTE["arrow"],
        zorder=5,
    )
    ax.add_patch(arrow)


def draw_polyline(ax, points, with_arrow=True):
    """Menggambar garis siku penghubung cabang."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if with_arrow and len(points) >= 2:
        if len(points) > 2:
            ax.plot(xs[:-1], ys[:-1], linewidth=1.6, color=PALETTE["arrow"], solid_capstyle="round", zorder=5)
        draw_arrow(ax, points[-2], points[-1])
    else:
        ax.plot(xs, ys, linewidth=1.6, color=PALETTE["arrow"], solid_capstyle="round", zorder=5)


# =============================================================================
# PEMBANGUNAN DIAGRAM PIPELINE SEDERHANA
# =============================================================================
def build_pipeline_diagram(output_path: Path) -> None:
    """Merender diagram alur sederhana 5 tahap ke berkas PNG resolusi tinggi."""
    fig, ax = plt.subplots(figsize=(12.0, 14.2), dpi=300)
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["bg"])
    ax.set_xlim(0, 100)
    ax.set_ylim(5.0, 118.5)
    ax.axis("off")

    # Header
    ax.text(
        50,
        116.0,
        "PIPELINE SEDERHANA: DETEKSI & ANALISIS KEMACETAN DARI DRONE",
        ha="center",
        va="center",
        fontsize=13.5,
        fontweight="bold",
        color=PALETTE["title"],
        family="DejaVu Sans",
    )
    ax.text(
        50,
        113.7,
        "Kelompok 8 (ITS)  •  Dataset VisDrone  •  Dari Data Mentah hingga Status Jalan (Lancar / Padat / Macet)",
        ha="center",
        va="center",
        fontsize=9.3,
        color=PALETTE["subtitle"],
        family="DejaVu Sans",
    )

    # -------------------------------------------------------------------------
    # 1. DATA INPUT & FILTERING (y: 95.5 .. 111.5)
    # -------------------------------------------------------------------------
    s1 = PALETTE["sg1"]
    draw_subgraph(ax, 6.0, 95.5, 88.0, 16.0, "1. DATA INPUT & FILTERING", s1)
    draw_node(
        ax, 50.0, 105.5, 74.0, 4.1,
        "1. Input VisDrone_Dataset (Format YOLO 10 Kelas)",
        "Train 6.471 | Val 548 | Test-Dev 1.610 (berlabel) + Test-Challenge 1.580 (tanpa label)",
        edge=s1["node_edge"],
    )
    draw_node(
        ax, 50.0, 99.2, 74.0, 4.1,
        "2. Filter Kelas: Ambil 7 Kendaraan (ID 3-9) & Buang ID 0-2",
        "Pakai: car, van, truck, bus, motor, tricycle, awning-tricycle  |  Buang: pedestrian, people, bicycle",
        edge=s1["node_edge"],
    )
    draw_arrow(ax, (50.0, 103.45), (50.0, 101.25))

    # -------------------------------------------------------------------------
    # 2. PREPROCESSING (y: 77.0 .. 93.0)
    # -------------------------------------------------------------------------
    s2 = PALETTE["sg2"]
    draw_subgraph(ax, 6.0, 77.0, 88.0, 16.0, "2. PREPROCESSING", s2)
    draw_node(
        ax, 50.0, 87.0, 74.0, 4.1,
        "3. Bersihkan Label & Remap ID Baru (0 - 6)",
        "Hapus kotak rusak (tinggi = 0 / noise), ubah ID 3-9 ke 0-6, simpan 176 label kosong sbg background",
        edge=s2["node_edge"],
    )
    draw_node(
        ax, 50.0, 80.7, 74.0, 4.1,
        "4. Atasi Objek Kecil (~62% Data) & Augmentasi Aman",
        "Resolusi latih 1280x1280 + Potong Gambar (Tiling/SAHI) + Mosaic, HSV Jitter, H-Flip (Tanpa V-Flip)",
        edge=s2["node_edge"],
    )
    draw_arrow(ax, (50.0, 97.15), (50.0, 89.05))
    draw_arrow(ax, (50.0, 84.95), (50.0, 82.75))

    # -------------------------------------------------------------------------
    # 3. OBJECT DETECTION MODEL (y: 58.5 .. 74.5)
    # -------------------------------------------------------------------------
    s3 = PALETTE["sg3"]
    draw_subgraph(ax, 6.0, 58.5, 88.0, 16.0, "3. OBJECT DETECTION MODEL", s3)
    draw_node(
        ax, 50.0, 68.5, 74.0, 4.1,
        "5. Deteksi Kendaraan dengan YOLOv11-P2",
        "Tambahan head P2 peka objek kecil + max_det = 1000 (karena ada foto berisi 364 kendaraan)",
        edge=s3["node_edge"],
    )
    draw_node(
        ax, 50.0, 62.2, 74.0, 4.1,
        "6. Opsional Video: Pelacakan dengan ByteTrack / BoT-SORT",
        "Memberi nomor ID & mencatat kecepatan gerak kendaraan (dilewati jika input berupa foto statis)",
        edge=s3["node_edge"],
    )
    draw_arrow(ax, (50.0, 78.65), (50.0, 70.55))
    draw_arrow(ax, (50.0, 66.45), (50.0, 64.25))

    # -------------------------------------------------------------------------
    # 4. CONGESTION ANALYSIS ENGINE (y: 29.0 .. 56.0)
    # -------------------------------------------------------------------------
    s4 = PALETTE["sg4"]
    draw_subgraph(ax, 6.0, 29.0, 88.0, 27.0, "4. CONGESTION ANALYSIS ENGINE", s4)
    draw_node(
        ax, 50.0, 50.0, 74.0, 4.1,
        "7. Tandai Area Badan Jalan (Region of Interest / ROI)",
        "Hanya kendaraan di atas badan jalan yang dihitung — mobil parkir di pinggir diabaikan",
        edge=s4["node_edge"],
    )
    draw_node(
        ax, 50.0, 43.3, 74.0, 4.2,
        "8. Hitung ROR (% Jalan Tertutup), Kepadatan & Jarak Mobil",
        "Gabungkan nilai ROR, jarak relatif antar-kendaraan d_norm (+ kecepatan gerak jika input video)",
        edge=s4["node_edge"],
    )

    # 3 Status Hasil Kemacetan
    draw_node(
        ax, 21.5, 34.0, 25.0, 4.6,
        "LANCAR",
        "ROR < 20%  |  Jarak lega",
        fill=PALETTE["lancar"]["fill"], edge=PALETTE["lancar"]["edge"], title_color=PALETTE["lancar"]["title"],
    )
    draw_node(
        ax, 50.0, 34.0, 25.0, 4.6,
        "PADAT MERAYAP",
        "ROR 20% - 42%  |  Melambat",
        fill=PALETTE["padat"]["fill"], edge=PALETTE["padat"]["edge"], title_color=PALETTE["padat"]["title"],
    )
    draw_node(
        ax, 78.5, 34.0, 25.0, 4.6,
        "MACET",
        "ROR > 42%  |  Berimpitan / Diam",
        fill=PALETTE["macet"]["fill"], edge=PALETTE["macet"]["edge"], title_color=PALETTE["macet"]["title"],
    )

    draw_arrow(ax, (50.0, 60.15), (50.0, 52.05))
    draw_arrow(ax, (50.0, 47.95), (50.0, 45.40))

    # Percabangan rapi ke 3 status
    draw_polyline(ax, [(50.0, 41.2), (50.0, 38.8), (21.5, 38.8), (21.5, 36.3)], with_arrow=True)
    draw_arrow(ax, (50.0, 41.2), (50.0, 36.3))
    draw_polyline(ax, [(50.0, 41.2), (50.0, 38.8), (78.5, 38.8), (78.5, 36.3)], with_arrow=True)

    # -------------------------------------------------------------------------
    # 5. OUTPUT & EVALUATION (y: 7.0 .. 26.2)
    # -------------------------------------------------------------------------
    s5 = PALETTE["sg5"]
    draw_subgraph(ax, 6.0, 7.0, 88.0, 19.2, "5. OUTPUT & EVALUATION", s5)
    draw_node(
        ax, 50.0, 20.1, 74.0, 4.2,
        "9. Tampilan Output Visual di Layar",
        "Garis batas ROI  |  Kotak kendaraan & garis kedekatan  |  Heatmap kepadatan  |  Panel status & ROR",
        edge=s5["node_edge"],
    )
    draw_node(
        ax, 50.0, 12.2, 74.0, 4.4,
        "10. Evaluasi Kinerja Sistem (Deteksi & Kemacetan)",
        "Deteksi: Precision, Recall, mAP@0.5, AP_small, FPS  |  Kemacetan: Confusion Matrix, Accuracy, Macro F1",
        edge=s5["node_edge"],
    )

    # Penggabungan rapi 3 status -> 1 jalur masuk ke Stage 5 (bebas dari badge Stage 5)
    draw_polyline(ax, [(21.5, 31.7), (21.5, 27.6), (78.5, 27.6), (78.5, 31.7)], with_arrow=False)
    draw_arrow(ax, (50.0, 31.7), (50.0, 22.2))
    draw_arrow(ax, (50.0, 18.0), (50.0, 14.4))

    plt.tight_layout(pad=0.6)
    fig.savefig(output_path, dpi=300, bbox_inches="tight", facecolor=PALETTE["bg"])
    plt.close(fig)


if __name__ == "__main__":
    out_file = Path(__file__).resolve().parent / "pipeline_kemacetan_kelompok8.png"
    build_pipeline_diagram(out_file)
    print(f"Diagram pipeline sederhana berhasil dibuat: {out_file}")
