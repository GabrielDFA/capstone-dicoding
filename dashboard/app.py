"""Dasbor Interaktif Capstone: Performa Pemasaran & Konten Digital (Dicoding Batch 16)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st





# ---------------------------------------------------------------------------
# Pengaturan Halaman & Gaya Tampilan
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Dasbor Performa Pemasaran & Konten Digital",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = {
    "primary": "#1F4E79",
    "secondary": "#2E86AB",
    "accent": "#E76F51",
    "success": "#2A9D8F",
    "warning": "#F4A261",
    "muted": "#6C757D",
    "light": "#A8DADC",
}

CHANNEL_COLORS = [
    "#1F4E79",
    "#2E86AB",
    "#2A9D8F",
    "#F4A261",
    "#E76F51",
    "#6C757D",
]

st.markdown(
    """
    <style>
        .main-title {
            font-size: 1.9rem;
            font-weight: 700;
            margin-bottom: 0.15rem;
            color: #1F4E79;
        }
        .subtitle {
            font-size: 0.98rem;
            color: #6C757D;
            margin-bottom: 1.1rem;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(31, 78, 121, 0.04);
            border: 1px solid rgba(31, 78, 121, 0.14);
            border-radius: 10px;
            padding: 14px 16px;
        }
        div[data-testid="stMetric"] label {
            font-size: 0.85rem;
            font-weight: 600;
        }
        .insight-box {
            background-color: rgba(42, 157, 143, 0.08);
            border-left: 4px solid #2A9D8F;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            margin-top: 0.7rem;
            margin-bottom: 0.8rem;
            font-size: 0.93rem;
            line-height: 1.55;
        }
        .warn-box {
            background-color: rgba(231, 111, 81, 0.08);
            border-left: 4px solid #E76F51;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            margin-top: 0.7rem;
            margin-bottom: 0.8rem;
            font-size: 0.93rem;
            line-height: 1.55;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Kamus Label Bahasa Indonesia (Ramah Pengguna Awam)
# ---------------------------------------------------------------------------
CHANNEL_MAP = {
    "Affiliate": "Afiliasi (Mitra)",
    "Display": "Iklan Gambar / Banner",
    "Email": "Email Promosi",
    "Non-Campaign": "Tanpa Kampanye (Organik)",
    "Paid Search": "Iklan Pencarian",
    "Social": "Media Sosial",
}

CATEGORY_MAP = {
    "Beauty": "Kecantikan",
    "Electronics": "Elektronik",
    "Fashion": "Busana",
    "Grocery": "Bahan Pokok",
    "Home": "Rumah Tangga",
    "Sports": "Olahraga",
}

COUNTRY_MAP = {
    "AU": "Australia",
    "BR": "Brasil",
    "CA": "Kanada",
    "DE": "Jerman",
    "IN": "India",
    "UK": "Inggris",
    "US": "Amerika Serikat",
}

LOYALTY_MAP = {
    "Bronze": "Perunggu",
    "Silver": "Perak",
    "Gold": "Emas",
    "Platinum": "Platinum",
}

OBJECTIVE_MAP = {
    "Acquisition": "Menarik Pelanggan Baru",
    "Cross-sell": "Menawarkan Produk Lain",
    "Reactivation": "Mengaktifkan Kembali",
    "Retention": "Mempertahankan Pelanggan",
    "Non-Campaign": "Tanpa Kampanye",
}

SEGMENT_MAP = {
    "All": "Semua Pelanggan",
    "Churn Risk": "Berisiko Berhenti",
    "Deal Seekers": "Pemburu Diskon",
    "High Value": "Belanja Besar",
    "New Customers": "Pelanggan Baru",
    "Non-Campaign": "Tanpa Kampanye",
}

DEVICE_MAP = {
    "Desktop": "Komputer / Laptop",
    "Mobile": "Ponsel",
    "Tablet": "Tablet",
    "Unknown": "Tidak Diketahui",
}

SOURCE_MAP = {
    "Direct": "Akses Langsung",
    "Email": "Email",
    "Organic": "Pencarian Alami",
    "Paid Search": "Iklan Pencarian",
    "Social": "Media Sosial",
}

GROUP_MAP = {
    "Control": "Versi Standar",
    "Variant_A": "Versi Uji A",
    "Variant_B": "Versi Uji B",
}

# ---------------------------------------------------------------------------
# Pemuatan Data & Fungsi Bantu
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data(show_spinner="Memuat data bersih...")
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    tx_path = DATA_DIR / "clean_ecommerce_data.csv"
    ev_path = DATA_DIR / "events_summary.csv"

    tx = pd.read_csv(tx_path)
    ev = pd.read_csv(ev_path)

    tx["year"] = tx["year_month"].str[:4].astype(int)
    tx["month"] = tx["year_month"].str[5:7].astype(int)
    tx["is_campaign"] = tx["is_campaign"].astype(bool)
    tx["campaign_type"] = np.where(tx["is_campaign"], "Dengan Kampanye", "Tanpa Kampanye")
    tx["premium_label"] = np.where(tx["is_premium"] == 1, "Premium", "Reguler")

    tx["channel_id_label"] = tx["channel"].map(CHANNEL_MAP).fillna(tx["channel"])
    tx["category_label"] = tx["category"].map(CATEGORY_MAP).fillna(tx["category"])
    tx["country_label"] = tx["country"].map(COUNTRY_MAP).fillna(tx["country"])
    tx["loyalty_label"] = tx["loyalty_tier"].map(LOYALTY_MAP).fillna(tx["loyalty_tier"])
    tx["objective_label"] = tx["objective"].map(OBJECTIVE_MAP).fillna(tx["objective"])
    tx["segment_label"] = tx["target_segment"].map(SEGMENT_MAP).fillna(tx["target_segment"])

    ev["year"] = ev["year_month"].str[:4].astype(int)
    ev["is_campaign"] = ev["is_campaign"].astype(bool)
    ev["campaign_type"] = np.where(ev["is_campaign"], "Dengan Kampanye", "Tanpa Kampanye")
    ev["device_label"] = ev["device_type"].map(DEVICE_MAP).fillna(ev["device_type"])
    ev["source_label"] = ev["traffic_source"].map(SOURCE_MAP).fillna(ev["traffic_source"])
    ev["group_label"] = ev["experiment_group"].map(GROUP_MAP).fillna(ev["experiment_group"])

    return tx, ev


def two_prop_ztest(
    success_a: float, n_a: float, success_b: float, n_b: float
) -> tuple[float, float, float]:
    """Uji beda proporsi dua sisi (two-proportion z-test) tanpa dependensi SciPy."""
    if n_a <= 0 or n_b <= 0:
        return 0.0, 1.0, 0.0
    p_a = success_a / n_a
    p_b = success_b / n_b
    p_pool = (success_a + success_b) / (n_a + n_b)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    if se == 0:
        return 0.0, 1.0, 0.0
    z_stat = (p_b - p_a) / se
    p_value = math.erfc(abs(z_stat) / math.sqrt(2))
    rel_lift = ((p_b - p_a) / p_a * 100) if p_a > 0 else 0.0
    return z_stat, p_value, rel_lift


def compute_funnel_table(df: pd.DataFrame, group_col: str | list[str]) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    pt = df.pivot_table(
        index=group_col,
        columns="event_type",
        values="event_count",
        aggfunc="sum",
        fill_value=0,
    )
    for col in ["view", "click", "add_to_cart", "purchase", "bounce"]:
        if col not in pt.columns:
            pt[col] = 0
    pt = pt[["view", "click", "add_to_cart", "purchase", "bounce"]].copy()
    pt["view_to_click_%"] = np.where(pt["view"] > 0, pt["click"] / pt["view"] * 100, 0)
    pt["click_to_cart_%"] = np.where(
        pt["click"] > 0, pt["add_to_cart"] / pt["click"] * 100, 0
    )
    pt["cart_to_purchase_%"] = np.where(
        pt["add_to_cart"] > 0, pt["purchase"] / pt["add_to_cart"] * 100, 0
    )
    pt["overall_conv_%"] = np.where(
        pt["view"] > 0, pt["purchase"] / pt["view"] * 100, 0
    )
    total_events = pt[["view", "click", "add_to_cart", "purchase", "bounce"]].sum(axis=1)
    pt["bounce_rate_%"] = np.where(
        total_events > 0, pt["bounce"] / total_events * 100, 0
    )
    return pt.reset_index()


def fmt_usd(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"${val / 1_000_000:,.2f} jt"
    if abs(val) >= 1_000:
        return f"${val / 1_000:,.1f} rb"
    return f"${val:,.2f}"


def fmt_p_value(p: float) -> str:
    if p < 0.0001:
        return "< 0,0001"
    return f"{p:.4f}".replace(".", ",")


def style_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=48, b=20),
        font=dict(size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
    )
    return fig


# ---------------------------------------------------------------------------
# Muat Data
# ---------------------------------------------------------------------------
try:
    tx_raw, ev_raw = load_data()
except FileNotFoundError as exc:
    st.error(
        f"Data bersih tidak ditemukan: `{exc}`. "
        "Pastikan berkas data hasil pengolahan sudah tersedia di folder `data/`."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Penyaring Data di Panel Samping (Sidebar)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎛️ Penyaring Data")
    st.caption("Pilih kategori di bawah untuk menyesuaikan angka dan grafik secara langsung.")

    all_years = sorted(tx_raw["year"].unique().tolist())
    sel_years = st.multiselect(
        "Tahun",
        options=all_years,
        default=all_years,
    )

    st.markdown("---")
    st.caption("**Penyaring Transaksi Penjualan**")
    all_channels = sorted(tx_raw["channel_id_label"].unique().tolist())
    sel_channels = st.multiselect(
        "Saluran Pemasaran",
        options=all_channels,
        default=all_channels,
    )

    all_categories = sorted(tx_raw["category_label"].dropna().unique().tolist())
    sel_categories = st.multiselect(
        "Kategori Produk",
        options=all_categories,
        default=all_categories,
    )

    all_countries = sorted(tx_raw["country_label"].dropna().unique().tolist())
    sel_countries = st.multiselect(
        "Negara Pelanggan",
        options=all_countries,
        default=all_countries,
    )

    st.markdown("---")
    st.caption("**Penyaring Aktivitas Situs**")
    all_devices = sorted(ev_raw["device_label"].unique().tolist())
    sel_devices = st.multiselect(
        "Perangkat Pengunjung",
        options=all_devices,
        default=all_devices,
    )

    all_sources = sorted(ev_raw["source_label"].unique().tolist())
    sel_sources = st.multiselect(
        "Asal Pengunjung",
        options=all_sources,
        default=all_sources,
    )

    st.markdown("---")
    st.caption(
        "📌 **Catatan:** *Perangkat Pengunjung* dan *Asal Pengunjung* mengatur "
        "data aktivitas situs (alur belanja dan pengujian A/B), sedangkan "
        "*Saluran Pemasaran*, *Kategori Produk*, dan *Negara Pelanggan* "
        "mengatur data transaksi penjualan."
    )

# Terapkan penyaring
tx_f = tx_raw[
    tx_raw["year"].isin(sel_years)
    & tx_raw["channel_id_label"].isin(sel_channels)
    & tx_raw["category_label"].isin(sel_categories)
    & tx_raw["country_label"].isin(sel_countries)
].copy()

ev_f = ev_raw[
    ev_raw["year"].isin(sel_years)
    & ev_raw["device_label"].isin(sel_devices)
    & ev_raw["source_label"].isin(sel_sources)
].copy()

with st.sidebar:
    with st.expander("⬇️ Unduh Data Terfilter"):
        st.download_button(
            label="Unduh Data Transaksi (CSV)",
            data=tx_f.to_csv(index=False).encode("utf-8"),
            file_name="transaksi_terfilter.csv",
            mime="text/csv",
            disabled=tx_f.empty,
            use_container_width=True,
        )
        st.download_button(
            label="Unduh Ringkasan Aktivitas (CSV)",
            data=ev_f.to_csv(index=False).encode("utf-8"),
            file_name="aktivitas_situs_terfilter.csv",
            mime="text/csv",
            disabled=ev_f.empty,
            use_container_width=True,
        )

# ---------------------------------------------------------------------------
# Judul Utama
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="main-title">📊 Analisis Performa Pemasaran & Konten Digital E-Commerce</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">'
    "Proyek Akhir Analisis Data — Dicoding Bootcamp Batch 16 &nbsp;|&nbsp; "
    f"Periode Aktif: <b>{', '.join(map(str, sel_years)) if sel_years else '-'}</b> &nbsp;|&nbsp; "
    f"Transaksi Ditampilkan: <b>{len(tx_f):,}</b> &nbsp;|&nbsp; "
    f"Aktivitas Situs: <b>{int(ev_f['event_count'].sum()):,}</b>"
    "</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Kartu Ringkasan Angka Utama (KPI)
# ---------------------------------------------------------------------------
net_revenue = tx_f["gross_revenue"].sum()
total_tx = len(tx_f)
completed_tx = tx_f[tx_f["refund_flag"] == 0]
refund_tx = tx_f[tx_f["refund_flag"] == 1]
aov_completed = completed_tx["gross_revenue"].mean() if len(completed_tx) > 0 else 0.0
refund_rate = (len(refund_tx) / total_tx * 100) if total_tx > 0 else 0.0

ev_totals = ev_f.groupby("event_type")["event_count"].sum()
total_views = int(ev_totals.get("view", 0))
total_purchases = int(ev_totals.get("purchase", 0))
total_bounces = int(ev_totals.get("bounce", 0))
total_ev = int(ev_f["event_count"].sum())
overall_conv = (total_purchases / total_views * 100) if total_views > 0 else 0.0
bounce_rate = (total_bounces / total_ev * 100) if total_ev > 0 else 0.0

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Pendapatan Bersih", fmt_usd(net_revenue), f"{tx_f['customer_id'].nunique():,} pelanggan")
k2.metric("Total Transaksi", f"{total_tx:,}", f"{len(completed_tx):,} berhasil")
k3.metric("Rata-rata Belanja", f"${aov_completed:,.2f}", "per transaksi berhasil")
k4.metric("Tingkat Pengembalian", f"{refund_rate:.2f}%", f"{len(refund_tx):,} dikembalikan", delta_color="inverse")
k5.metric("Tingkat Pembelian", f"{overall_conv:.2f}%", "dari lihat ke beli")
k6.metric("Langsung Keluar", f"{bounce_rate:.2f}%", f"{total_bounces:,} kunjungan", delta_color="inverse")

st.markdown("")

# ---------------------------------------------------------------------------
# Tab Analisis (5 Tab)
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📈 Ringkasan & Tren",
        "📣 Kampanye & Saluran",
        "🔽 Alur Belanja & Aktivitas Situs",
        "🛍️ Produk, Pelanggan & Diskon",
        "🧪 Pengujian A/B",
    ]
)

# ---------------------------------------------------------------------------
# TAB 1: Ringkasan & Tren Bulanan
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Tren Penjualan Bulanan & Kesehatan Transaksi")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk pilihan penyaring saat ini.")
    else:
        monthly = (
            tx_f.groupby("year_month", as_index=False)
            .agg(
                net_revenue=("gross_revenue", "sum"),
                tx_count=("transaction_id", "count"),
                refund_count=("refund_flag", "sum"),
                unique_customers=("customer_id", "nunique"),
            )
            .sort_values("year_month")
        )
        monthly["refund_rate"] = monthly["refund_count"] / monthly["tx_count"] * 100
        monthly["month_num"] = monthly["year_month"].str[5:7].astype(int)
        monthly["season"] = np.where(
            monthly["month_num"].isin([11, 12]), "Puncak (Nov–Des)", "Normal"
        )

        col_l, col_r = st.columns([1.6, 1])

        with col_l:
            fig_rev = px.bar(
                monthly,
                x="year_month",
                y="net_revenue",
                color="season",
                title="Pendapatan Bersih Bulanan (Sorotan Musim Puncak Nov–Des)",
                labels={
                    "year_month": "Bulan",
                    "net_revenue": "Pendapatan Bersih (USD)",
                    "season": "Periode",
                },
                color_discrete_map={
                    "Puncak (Nov–Des)": PALETTE["accent"],
                    "Normal": PALETTE["primary"],
                },
            )
            fig_rev.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(style_plotly(fig_rev, height=400), width="stretch")

        with col_r:
            fig_ref = go.Figure()
            fig_ref.add_trace(
                go.Scatter(
                    x=monthly["year_month"],
                    y=monthly["refund_rate"],
                    mode="lines+markers",
                    name="Tingkat Pengembalian (%)",
                    line=dict(color=PALETTE["accent"], width=2.5),
                    marker=dict(size=6),
                )
            )
            avg_ref = monthly["refund_rate"].mean()
            fig_ref.add_hline(
                y=avg_ref,
                line_dash="dash",
                line_color=PALETTE["muted"],
                annotation_text=f"Rata-rata: {avg_ref:.2f}%",
                annotation_position="top left",
            )
            fig_ref.update_layout(
                title="Stabilitas Tingkat Pengembalian Bulanan (%)",
                xaxis_title="Bulan",
                yaxis_title="Tingkat Pengembalian (%)",
                xaxis_tickangle=-45,
            )
            st.plotly_chart(style_plotly(fig_ref, height=400), width="stretch")

        # Insight & Rekomendasi Tab 1
        peak_df = monthly[monthly["month_num"].isin([11, 12])]
        reg_df = monthly[~monthly["month_num"].isin([11, 12])]
        if not peak_df.empty and not reg_df.empty:
            peak_avg = peak_df["net_revenue"].mean()
            reg_avg = reg_df["net_revenue"].mean()
            uplift_peak = (peak_avg - reg_avg) / reg_avg * 100
            st.markdown(
                f'<div class="insight-box">'
                f"<b>Temuan Utama & Saran:</b><br>"
                f"• Rata-rata pendapatan bersih pada bulan puncak <b>November–Desember</b> mencapai "
                f"<b>{fmt_usd(peak_avg)}/bulan</b>, atau <b>+{uplift_peak:.1f}% lebih tinggi</b> "
                f"dibanding bulan normal ({fmt_usd(reg_avg)}/bulan).<br>"
                f"• Tingkat pengembalian barang relatif stabil di kisaran <b>{avg_ref:.2f}%</b>, "
                f"sehingga lonjakan penjualan tidak menurunkan kualitas transaksi.<br>"
                f"• <b>Saran:</b> Siapkan stok barang dan tingkatkan anggaran promosi beberapa minggu "
                f"sebelum memasuki bulan November–Desember agar peluang puncak penjualan tergarap maksimal."
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="insight-box">'
                f"<b>Temuan Utama:</b> Rata-rata pendapatan bersih pada periode terpilih adalah "
                f"<b>{fmt_usd(monthly['net_revenue'].mean())}/bulan</b> dengan tingkat pengembalian "
                f"rata-rata <b>{avg_ref:.2f}%</b>."
                f"</div>",
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# TAB 2: Kampanye & Saluran Pemasaran
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Efektivitas Saluran Pemasaran & Kampanye")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk pilihan penyaring saat ini.")
    else:
        ch_perf = (
            tx_f.groupby("channel_id_label", as_index=False)
            .agg(
                net_revenue=("gross_revenue", "sum"),
                tx_count=("transaction_id", "count"),
                refund_count=("refund_flag", "sum"),
                unique_customers=("customer_id", "nunique"),
            )
            .sort_values("net_revenue", ascending=True)
        )
        ch_perf["refund_rate"] = ch_perf["refund_count"] / ch_perf["tx_count"] * 100
        ch_perf["rev_share"] = ch_perf["net_revenue"] / ch_perf["net_revenue"].sum() * 100

        c1, c2 = st.columns([1.3, 1])
        with c1:
            fig_ch = px.bar(
                ch_perf,
                x="net_revenue",
                y="channel_id_label",
                orientation="h",
                color="channel_id_label",
                title="Kontribusi Pendapatan Bersih per Saluran Pemasaran",
                labels={
                    "net_revenue": "Pendapatan Bersih (USD)",
                    "channel_id_label": "Saluran Pemasaran",
                },
                color_discrete_sequence=CHANNEL_COLORS,
                text_auto=".3s",
            )
            fig_ch.update_layout(showlegend=False)
            st.plotly_chart(style_plotly(fig_ch, height=380), width="stretch")

        with c2:
            camp_split = (
                tx_f.groupby("campaign_type", as_index=False)
                .agg(net_revenue=("gross_revenue", "sum"), tx_count=("transaction_id", "count"))
            )
            fig_pie = px.pie(
                camp_split,
                values="net_revenue",
                names="campaign_type",
                hole=0.52,
                title="Perbandingan Pendapatan: Dengan vs Tanpa Kampanye",
                color="campaign_type",
                color_discrete_map={
                    "Dengan Kampanye": PALETTE["primary"],
                    "Tanpa Kampanye": PALETTE["warning"],
                },
            )
            fig_pie.update_traces(textinfo="percent+label")
            st.plotly_chart(style_plotly(fig_pie, height=380), width="stretch")

        # Analisis per kampanye aktif
        active_camps = tx_f[tx_f["campaign_id"] != 0].copy()
        if active_camps.empty:
            st.info("Pilihan penyaring saat ini hanya mencakup transaksi Tanpa Kampanye.")
        else:
            camp_perf = (
                active_camps.groupby(
                    ["campaign_id", "channel_id_label", "objective_label", "segment_label", "expected_uplift"],
                    as_index=False,
                )
                .agg(
                    net_revenue=("gross_revenue", "sum"),
                    tx_count=("transaction_id", "count"),
                    refund_count=("refund_flag", "sum"),
                )
            )
            camp_perf["refund_rate"] = camp_perf["refund_count"] / camp_perf["tx_count"] * 100

            st.markdown("#### Hubungan Target Kenaikan vs Realisasi Kampanye")
            col_s1, col_s2 = st.columns([1.4, 1])

            with col_s1:
                fig_sc = px.scatter(
                    camp_perf,
                    x="expected_uplift",
                    y="net_revenue",
                    size="tx_count",
                    color="channel_id_label",
                    hover_data={
                        "campaign_id": True,
                        "channel_id_label": True,
                        "objective_label": True,
                        "segment_label": True,
                        "tx_count": True,
                        "refund_rate": ":.2f",
                    },
                    title="Target Kenaikan vs Pendapatan Bersih per Kampanye",
                    labels={
                        "expected_uplift": "Target Kenaikan Kampanye",
                        "net_revenue": "Pendapatan Bersih (USD)",
                        "channel_id_label": "Saluran Pemasaran",
                        "campaign_id": "ID Kampanye",
                        "objective_label": "Tujuan",
                        "segment_label": "Target Pelanggan",
                        "tx_count": "Jumlah Transaksi",
                        "refund_rate": "Pengembalian (%)",
                    },
                    color_discrete_sequence=CHANNEL_COLORS,
                )
                st.plotly_chart(style_plotly(fig_sc, height=380), width="stretch")

            with col_s2:
                corr_tx = camp_perf["expected_uplift"].corr(camp_perf["tx_count"])
                corr_rev = camp_perf["expected_uplift"].corr(camp_perf["net_revenue"])
                st.markdown("**Ringkasan Kampanye Aktif**")
                st.metric("Jumlah Kampanye Aktif", f"{len(camp_perf):,}")
                st.metric("Kesesuaian Target vs Transaksi", f"{corr_tx:.3f}" if pd.notna(corr_tx) else "-")
                st.metric("Kesesuaian Target vs Pendapatan", f"{corr_rev:.3f}" if pd.notna(corr_rev) else "-")
                st.markdown(
                    '<div class="warn-box">'
                    "<b>Catatan Pembacaan:</b> Nilai kesesuaian yang sangat dekat dengan 1,0 "
                    "menunjukkan target dan hasil bergerak hampir sejalan. Hal ini perlu dicermati "
                    "karena bisa saja dipengaruhi sifat data publik yang berupa data simulasi."
                    "</div>",
                    unsafe_allow_html=True,
                )

            top_n = st.radio(
                "Tampilkan peringkat kampanye berdasarkan pendapatan bersih:",
                options=["10 Kampanye Tertinggi", "10 Kampanye Terendah"],
                horizontal=True,
            )
            ranked = (
                camp_perf.sort_values("net_revenue", ascending=(top_n.endswith("Terendah")))
                .head(10)
            )
            st.dataframe(
                ranked[
                    [
                        "campaign_id",
                        "channel_id_label",
                        "objective_label",
                        "segment_label",
                        "expected_uplift",
                        "tx_count",
                        "net_revenue",
                        "refund_rate",
                    ]
                ].rename(
                    columns={
                        "campaign_id": "ID",
                        "channel_id_label": "Saluran",
                        "objective_label": "Tujuan Kampanye",
                        "segment_label": "Target Pelanggan",
                        "expected_uplift": "Target Kenaikan",
                        "tx_count": "Jumlah Transaksi",
                        "net_revenue": "Pendapatan Bersih ($)",
                        "refund_rate": "Pengembalian (%)",
                    }
                ).style.format(
                    {
                        "Target Kenaikan": "{:.2f}",
                        "Pendapatan Bersih ($)": "${:,.2f}",
                        "Pengembalian (%)": "{:.2f}%",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        # Insight & Rekomendasi Tab 2
        top_channels = ch_perf[
            ch_perf["channel_id_label"] != "Tanpa Kampanye (Organik)"
        ].sort_values("net_revenue", ascending=False)
        camp_share_row = camp_split[camp_split["campaign_type"] == "Dengan Kampanye"]
        camp_share_pct = (
            camp_share_row["net_revenue"].iloc[0] / camp_split["net_revenue"].sum() * 100
            if not camp_share_row.empty and camp_split["net_revenue"].sum() > 0
            else 0.0
        )
        top_ch_text = (
            ", ".join(
                f"<b>{r['channel_id_label']}</b> ({fmt_usd(r['net_revenue'])})"
                for _, r in top_channels.head(2).iterrows()
            )
            if not top_channels.empty
            else "-"
        )
        st.markdown(
            f'<div class="insight-box">'
            f"<b>Temuan Utama & Saran:</b><br>"
            f"• Transaksi <b>Dengan Kampanye</b> menyumbang <b>{camp_share_pct:.1f}%</b> dari total "
            f"pendapatan bersih pada data yang ditampilkan.<br>"
            f"• Saluran kampanye dengan kontribusi terbesar saat ini: {top_ch_text}.<br>"
            f"• <b>Saran:</b> Prioritaskan anggaran promosi pada saluran dengan kontribusi tertinggi "
            f"serta evaluasi ulang kampanye di daftar 10 terendah sebelum mengalokasikan biaya lebih besar."
            f"</div>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 3: Alur Belanja & Aktivitas Situs
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Alur Belanja Pengunjung & Aktivitas Situs")

    if ev_f.empty:
        st.warning("Tidak ada data aktivitas situs untuk pilihan penyaring saat ini.")
    else:
        f_camp = compute_funnel_table(ev_f, "campaign_type")
        f_src = compute_funnel_table(ev_f, "source_label").sort_values(
            "cart_to_purchase_%", ascending=False
        )
        f_dev = compute_funnel_table(ev_f, "device_label").sort_values(
            "overall_conv_%", ascending=False
        )

        c1, c2 = st.columns([1.15, 1.15])
        with c1:
            stages = ["view", "click", "add_to_cart", "purchase"]
            stage_labels = ["Lihat Produk", "Klik Produk", "Tambah Keranjang", "Selesai Beli"]

            camp_row = f_camp[f_camp["campaign_type"] == "Dengan Kampanye"]
            non_row = f_camp[f_camp["campaign_type"] == "Tanpa Kampanye"]

            camp_vals = [int(camp_row[s].iloc[0]) if not camp_row.empty else 0 for s in stages]
            non_vals = [int(non_row[s].iloc[0]) if not non_row.empty else 0 for s in stages]

            def pct_prev_list(vals: list[int]) -> list[float]:
                out = [100.0]
                for i in range(1, len(vals)):
                    out.append((vals[i] / vals[i - 1] * 100.0) if vals[i - 1] > 0 else 0.0)
                return out

            def fmt_rb(v: int) -> str:
                return f"{v / 1000:,.1f} rb" if v >= 1000 else f"{v:,}"

            camp_pct = pct_prev_list(camp_vals)
            non_pct = pct_prev_list(non_vals)

            max_val = max(camp_vals + non_vals + [1])
            axis_lim = max_val * 1.52

            fig_fun = go.Figure()
            fig_fun.add_trace(
                go.Bar(
                    name="Dengan Kampanye",
                    y=stage_labels,
                    x=[-v for v in camp_vals],
                    orientation="h",
                    marker=dict(color=PALETTE["primary"]),
                    hovertemplate="Dengan Kampanye - %{y}: %{customdata}<extra></extra>",
                    customdata=[f"{fmt_rb(v)} ({p:.0f}%)" for v, p in zip(camp_vals, camp_pct)],
                )
            )
            fig_fun.add_trace(
                go.Bar(
                    name="Tanpa Kampanye",
                    y=stage_labels,
                    x=non_vals,
                    orientation="h",
                    marker=dict(color=PALETTE["warning"]),
                    hovertemplate="Tanpa Kampanye - %{y}: %{customdata}<extra></extra>",
                    customdata=[f"{fmt_rb(v)} ({p:.0f}%)" for v, p in zip(non_vals, non_pct)],
                )
            )

            annotations = []
            for y_lbl, v_c, p_c, v_n, p_n in zip(
                stage_labels, camp_vals, camp_pct, non_vals, non_pct
            ):
                annotations.append(
                    dict(
                        x=-v_c - max_val * 0.03,
                        y=y_lbl,
                        text=f"{fmt_rb(v_c)} ({p_c:.0f}%)",
                        xanchor="right",
                        yanchor="middle",
                        showarrow=False,
                        font=dict(size=11),
                    )
                )
                annotations.append(
                    dict(
                        x=v_n + max_val * 0.03,
                        y=y_lbl,
                        text=f"{fmt_rb(v_n)} ({p_n:.0f}%)",
                        xanchor="left",
                        yanchor="middle",
                        showarrow=False,
                        font=dict(size=11),
                    )
                )

            fig_fun.update_layout(
                title="Alur Belanja: Dengan Kampanye vs Tanpa Kampanye",
                barmode="overlay",
                yaxis=dict(categoryorder="array", categoryarray=list(reversed(stage_labels))),
                xaxis=dict(
                    range=[-axis_lim, axis_lim],
                    showticklabels=False,
                    showgrid=False,
                    zeroline=True,
                    zerolinecolor="rgba(150,150,150,0.4)",
                ),
                annotations=annotations,
            )
            fig_fun = style_plotly(fig_fun, height=420)
            fig_fun.update_layout(
                margin=dict(l=110, r=95, t=75, b=25),
                legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="right", x=1),
            )
            st.plotly_chart(fig_fun, width="stretch")

        with c2:
            src_melt = f_src.melt(
                id_vars="source_label",
                value_vars=["view_to_click_%", "click_to_cart_%", "cart_to_purchase_%", "overall_conv_%"],
                var_name="Tahap",
                value_name="Persentase (%)",
            )
            stage_name_map = {
                "view_to_click_%": "Lihat → Klik",
                "click_to_cart_%": "Klik → Keranjang",
                "cart_to_purchase_%": "Keranjang → Beli",
                "overall_conv_%": "Keseluruhan (Lihat → Beli)",
            }
            src_melt["Tahap"] = src_melt["Tahap"].map(stage_name_map)
            fig_src = px.bar(
                src_melt,
                x="source_label",
                y="Persentase (%)",
                color="Tahap",
                barmode="group",
                title="Persentase Lanjut Belanja per Asal Pengunjung",
                labels={"source_label": "Asal Pengunjung", "Persentase (%)": "Persentase (%)"},
                color_discrete_sequence=[
                    PALETTE["light"],
                    PALETTE["secondary"],
                    PALETTE["accent"],
                    PALETTE["primary"],
                ],
            )
            st.plotly_chart(style_plotly(fig_src, height=400), width="stretch")

        col_t1, col_t2 = st.columns([1.3, 1])
        with col_t1:
            st.markdown("#### Rincian Alur Belanja per Asal Pengunjung")
            st.dataframe(
                f_src[
                    [
                        "source_label",
                        "view",
                        "click",
                        "add_to_cart",
                        "purchase",
                        "cart_to_purchase_%",
                        "overall_conv_%",
                        "bounce_rate_%",
                    ]
                ].rename(
                    columns={
                        "source_label": "Asal Pengunjung",
                        "view": "Lihat Produk",
                        "click": "Klik Produk",
                        "add_to_cart": "Tambah Keranjang",
                        "purchase": "Selesai Beli",
                        "cart_to_purchase_%": "Keranjang→Beli (%)",
                        "overall_conv_%": "Tingkat Beli (%)",
                        "bounce_rate_%": "Langsung Keluar (%)",
                    }
                ).style.format(
                    {
                        "Keranjang→Beli (%)": "{:.2f}%",
                        "Tingkat Beli (%)": "{:.2f}%",
                        "Langsung Keluar (%)": "{:.2f}%",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        with col_t2:
            st.markdown("#### Kinerja per Perangkat Pengunjung")
            dev_melt = f_dev.melt(
                id_vars="device_label",
                value_vars=["overall_conv_%", "bounce_rate_%"],
                var_name="Metrik",
                value_name="Persentase (%)",
            )
            dev_melt["Metrik"] = dev_melt["Metrik"].map(
                {
                    "overall_conv_%": "Tingkat Pembelian (%)",
                    "bounce_rate_%": "Langsung Keluar (%)",
                }
            )
            fig_dev = px.bar(
                dev_melt,
                x="device_label",
                y="Persentase (%)",
                color="Metrik",
                barmode="group",
                title="Tingkat Pembelian vs Langsung Keluar",
                labels={
                    "device_label": "Perangkat",
                    "Persentase (%)": "Persentase (%)",
                },
                color_discrete_map={
                    "Tingkat Pembelian (%)": PALETTE["success"],
                    "Langsung Keluar (%)": PALETTE["accent"],
                },
            )
            st.plotly_chart(style_plotly(fig_dev, height=320), width="stretch")

        # Insight & Rekomendasi Tab 3
        c_rate = float(camp_row["cart_to_purchase_%"].iloc[0]) if not camp_row.empty else 0.0
        n_rate = float(non_row["cart_to_purchase_%"].iloc[0]) if not non_row.empty else 0.0
        low_src = f_src.iloc[-1] if not f_src.empty else None
        low_src_text = (
            f"<b>{low_src['source_label']}</b> ({low_src['cart_to_purchase_%']:.2f}%)"
            if low_src is not None
            else "-"
        )
        st.markdown(
            f'<div class="warn-box">'
            f"<b>Temuan Utama & Saran:</b><br>"
            f"• Penurunan terbesar terjadi pada tahap <b>Tambah Keranjang → Selesai Beli</b>: "
            f"pengunjung <b>Dengan Kampanye</b> mencapai <b>{c_rate:.2f}%</b>, sedangkan pengunjung "
            f"<b>Tanpa Kampanye</b> hanya <b>{n_rate:.2f}%</b> (terendah pada asal pengunjung {low_src_text}).<br>"
            f"• <b>Saran:</b> Kirim pengingat otomatis untuk keranjang yang ditinggalkan, sederhanakan "
            f"langkah pembayaran, dan tampilkan perkiraan ongkos kirim sejak awal agar calon pembeli tidak batal di tahap akhir."
            f"</div>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 4: Produk, Pelanggan & Dampak Diskon
# ---------------------------------------------------------------------------
with tab4:
    st.subheader("Segmentasi Produk, Pelanggan & Dampak Diskon")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk pilihan penyaring saat ini.")
    else:
        c1, c2 = st.columns([1.2, 1])
        with c1:
            cat_prem = (
                tx_f.groupby(["category_label", "premium_label"], as_index=False)["gross_revenue"]
                .sum()
            )
            cat_order = (
                cat_prem.groupby("category_label")["gross_revenue"]
                .sum()
                .sort_values(ascending=True)
                .index.tolist()
            )
            fig_cat = px.bar(
                cat_prem,
                x="gross_revenue",
                y="category_label",
                color="premium_label",
                orientation="h",
                category_orders={"category_label": cat_order},
                title="Pendapatan Bersih per Kategori (Premium vs Reguler)",
                labels={
                    "gross_revenue": "Pendapatan Bersih (USD)",
                    "category_label": "Kategori Produk",
                    "premium_label": "Kelas Produk",
                },
                color_discrete_map={
                    "Premium": PALETTE["primary"],
                    "Reguler": PALETTE["light"],
                },
            )
            st.plotly_chart(style_plotly(fig_cat, height=370), width="stretch")

        with c2:
            ctry = (
                tx_f.groupby("country_label", as_index=False)
                .agg(net_revenue=("gross_revenue", "sum"), tx_count=("transaction_id", "count"))
                .sort_values("net_revenue", ascending=False)
            )
            fig_ctry = px.bar(
                ctry,
                x="country_label",
                y="net_revenue",
                text_auto=".3s",
                title="Pendapatan Bersih per Negara Pelanggan",
                labels={"country_label": "Negara", "net_revenue": "Pendapatan Bersih (USD)"},
                color_discrete_sequence=[PALETTE["secondary"]],
            )
            st.plotly_chart(style_plotly(fig_ctry, height=370), width="stretch")

        st.markdown("---")
        c3, c4 = st.columns([1, 1.25])
        with c3:
            tier_order = ["Perunggu", "Perak", "Emas", "Platinum"]
            existing_tiers = [t for t in tier_order if t in tx_f["loyalty_label"].unique()]
            loy = (
                tx_f.groupby("loyalty_label", as_index=False)
                .agg(
                    net_revenue=("gross_revenue", "sum"),
                    aov=("gross_revenue", "mean"),
                    customers=("customer_id", "nunique"),
                )
            )
            fig_loy = px.bar(
                loy,
                x="loyalty_label",
                y="net_revenue",
                category_orders={"loyalty_label": existing_tiers},
                text_auto=".3s",
                title="Pendapatan Bersih per Tingkat Loyalitas",
                labels={"loyalty_label": "Tingkat Loyalitas", "net_revenue": "Pendapatan Bersih (USD)"},
                color_discrete_sequence=[PALETTE["success"]],
            )
            st.plotly_chart(style_plotly(fig_loy, height=350), width="stretch")

        with c4:
            disc_df = tx_f[tx_f["refund_flag"] == 0].copy()
            disc_df["disc_pct"] = (disc_df["discount_applied"] * 100).round(0).astype(int)
            disc_agg = (
                disc_df.groupby("disc_pct", as_index=False)
                .agg(
                    aov=("gross_revenue", "mean"),
                    avg_qty=("quantity", "mean"),
                    tx_count=("transaction_id", "count"),
                )
                .sort_values("disc_pct")
            )
            fig_disc = go.Figure()
            fig_disc.add_trace(
                go.Bar(
                    x=disc_agg["disc_pct"].astype(str) + "%",
                    y=disc_agg["aov"],
                    name="Rata-rata Belanja ($)",
                    marker_color=PALETTE["primary"],
                    yaxis="y",
                )
            )
            fig_disc.add_trace(
                go.Scatter(
                    x=disc_agg["disc_pct"].astype(str) + "%",
                    y=disc_agg["avg_qty"],
                    name="Rata-rata Jumlah Barang",
                    mode="lines+markers",
                    line=dict(color=PALETTE["accent"], width=2.5),
                    marker=dict(size=8),
                    yaxis="y2",
                )
            )
            fig_disc.update_layout(
                title="Dampak Diskon terhadap Nilai Belanja & Jumlah Barang",
                xaxis_title="Besaran Diskon (%)",
                yaxis=dict(title="Rata-rata Belanja (USD)"),
                yaxis2=dict(
                    title="Rata-rata Barang / Transaksi",
                    overlaying="y",
                    side="right",
                    range=[0, 2.5],
                ),
            )
            st.plotly_chart(style_plotly(fig_disc, height=350), width="stretch")

        # Insight & Rekomendasi Tab 4
        prem_rev = tx_f[tx_f["is_premium"] == 1]["gross_revenue"].sum()
        prem_share = (prem_rev / net_revenue * 100) if net_revenue > 0 else 0.0
        top_cat = cat_prem.groupby("category_label")["gross_revenue"].sum().idxmax()
        st.markdown(
            f'<div class="insight-box">'
            f"<b>Temuan Utama & Saran:</b><br>"
            f"• Produk <b>Premium</b> menopang <b>{prem_share:.1f}%</b> dari total pendapatan bersih "
            f"({fmt_usd(prem_rev)}), dengan kategori penyumbang terbesar yaitu <b>{top_cat}</b>.<br>"
            f"• Diskon yang lebih tinggi tidak otomatis membuat pelanggan membeli lebih banyak barang "
            f"per transaksi, tetapi justru menurunkan rata-rata nilai belanja.<br>"
            f"• <b>Saran:</b> Kurangi diskon merata yang terlalu besar. Ganti dengan penawaran paket "
            f"(bundling), syarat minimal belanja, atau keuntungan khusus bagi pelanggan dengan tingkat loyalitas tinggi."
            f"</div>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 5: Pengujian A/B (Tab Terakhir)
# ---------------------------------------------------------------------------
with tab5:
    st.subheader("Evaluasi Pengujian Dua Versi Situs (Pengujian A/B)")

    st.markdown(
        "Pengujian A/B membandingkan kinerja tampilan standar situs (**Versi Standar**) "
        "dengan dua versi percobaan (**Versi Uji A** dan **Versi Uji B**) pada kelompok "
        "pengunjung yang berbeda untuk melihat versi mana yang paling mendorong pembelian."
    )
    g1, g2, g3 = st.columns(3)
    with g1:
        st.info(
            "**Versi Standar (Patokan Awal)**\n\n"
            "Kelompok pembanding yang menerima tampilan dan alur belanja normal saat ini. "
            "Digunakan sebagai dasar untuk mengukur apakah versi baru lebih baik."
        )
    with g2:
        st.info(
            "**Versi Uji A (Percobaan 1)**\n\n"
            "Kelompok pengunjung yang menerima perubahan pertama pada tampilan atau alur situs, "
            "lalu dibandingkan tingkat pembelian dan kunjungan yang langsung keluar."
        )
    with g3:
        st.info(
            "**Versi Uji B (Percobaan 2)**\n\n"
            "Kelompok pengunjung yang menerima perubahan alternatif kedua. "
            "Pada data ini, keunggulan utamanya tampak paling jelas pada tahap penyelesaian pembelian."
        )
    st.caption(
        "ℹ️ **Catatan Keterbatasan Data:** Sumber data publik ini tidak memuat rincian bagian "
        "tampilan, tombol, atau kalimat spesifik yang diubah pada masing-masing versi. Karena itu, "
        "perbandingan dilakukan murni berdasarkan hasil perilaku pengunjung."
    )

    if ev_f.empty:
        st.warning("Tidak ada data aktivitas situs untuk pilihan penyaring saat ini.")
    else:
        ab_df = compute_funnel_table(ev_f, "group_label")
        if "Versi Standar" not in ab_df["group_label"].values:
            st.warning("Data Versi Standar tidak tersedia pada pilihan penyaring saat ini.")
        else:
            ctrl = ab_df[ab_df["group_label"] == "Versi Standar"].iloc[0]
            ctrl_total_ev = ctrl[["view", "click", "add_to_cart", "purchase", "bounce"]].sum()

            results = []
            for _, row in ab_df.iterrows():
                grp = row["group_label"]
                row_total_ev = row[["view", "click", "add_to_cart", "purchase", "bounce"]].sum()
                if grp == "Versi Standar":
                    results.append(
                        {
                            "Versi Situs": grp,
                            "Jumlah Lihat": int(row["view"]),
                            "Jumlah Beli": int(row["purchase"]),
                            "Tingkat Pembelian (%)": row["overall_conv_%"],
                            "Selisih vs Standar (%)": 0.0,
                            "Skor Uji (z)": 0.0,
                            "Peluang Kebetulan": "-",
                            "Terbukti Berbeda?": "Patokan Awal",
                            "Keranjang → Beli (%)": row["cart_to_purchase_%"],
                            "Langsung Keluar (%)": row["bounce_rate_%"],
                            "p_raw": 1.0,
                        }
                    )
                else:
                    z_conv, p_conv, lift_conv = two_prop_ztest(
                        ctrl["purchase"], ctrl["view"], row["purchase"], row["view"]
                    )
                    results.append(
                        {
                            "Versi Situs": grp,
                            "Jumlah Lihat": int(row["view"]),
                            "Jumlah Beli": int(row["purchase"]),
                            "Tingkat Pembelian (%)": row["overall_conv_%"],
                            "Selisih vs Standar (%)": lift_conv,
                            "Skor Uji (z)": z_conv,
                            "Peluang Kebetulan": fmt_p_value(p_conv),
                            "Terbukti Berbeda?": "Ya ✅" if p_conv < 0.05 else "Tidak",
                            "Keranjang → Beli (%)": row["cart_to_purchase_%"],
                            "Langsung Keluar (%)": row["bounce_rate_%"],
                            "p_raw": p_conv,
                        }
                    )

            res_df = pd.DataFrame(results).sort_values("Tingkat Pembelian (%)", ascending=False)

            # Kartu perbandingan tiap versi
            cols = st.columns(len(res_df))
            for idx, (_, r) in enumerate(res_df.iterrows()):
                delta_str = (
                    "Patokan Awal"
                    if r["Versi Situs"] == "Versi Standar"
                    else f"{r['Selisih vs Standar (%)']:+.2f}% dibanding standar"
                )
                cols[idx].metric(
                    r["Versi Situs"],
                    f"{r['Tingkat Pembelian (%)']:.2f}%",
                    delta_str,
                )

            c1, c2 = st.columns([1.2, 1])
            with c1:
                ab_melt = res_df.melt(
                    id_vars="Versi Situs",
                    value_vars=["Tingkat Pembelian (%)", "Keranjang → Beli (%)", "Langsung Keluar (%)"],
                    var_name="Ukuran Kinerja",
                    value_name="Nilai (%)",
                )
                fig_ab = px.bar(
                    ab_melt,
                    x="Ukuran Kinerja",
                    y="Nilai (%)",
                    color="Versi Situs",
                    barmode="group",
                    text_auto=".2f",
                    title="Perbandingan Kinerja Utama per Versi Situs",
                    color_discrete_map={
                        "Versi Standar": PALETTE["muted"],
                        "Versi Uji A": PALETTE["secondary"],
                        "Versi Uji B": PALETTE["success"],
                    },
                )
                st.plotly_chart(style_plotly(fig_ab, height=380), width="stretch")

            with c2:
                st.markdown("#### Ringkasan Hasil Uji Statistik")
                st.dataframe(
                    res_df[
                        [
                            "Versi Situs",
                            "Jumlah Lihat",
                            "Jumlah Beli",
                            "Tingkat Pembelian (%)",
                            "Selisih vs Standar (%)",
                            "Skor Uji (z)",
                            "Peluang Kebetulan",
                            "Terbukti Berbeda?",
                        ]
                    ].style.format(
                        {
                            "Tingkat Pembelian (%)": "{:.2f}%",
                            "Selisih vs Standar (%)": "{:+.2f}%",
                            "Skor Uji (z)": "{:.2f}",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )
                st.caption(
                    "Metode: uji beda proporsi dua sisi terhadap **Versi Standar**. "
                    "Perbedaan dianggap **terbukti nyata** bila peluang kebetulan di bawah 0,05 (5%). "
                    "Seluruh angka dihitung ulang mengikuti penyaring Tahun, Perangkat, dan Asal Pengunjung."
                )

            # Pemeriksaan konsistensi per perangkat
            with st.expander("Cek Konsistensi Hasil per Perangkat Pengunjung"):
                st.caption(
                    "Pemeriksaan ini memastikan versi pemenang tetap unggul di semua jenis perangkat, "
                    "bukan hanya terlihat bagus saat digabung."
                )
                seg = compute_funnel_table(ev_f, ["device_label", "group_label"])
                if not seg.empty:
                    fig_seg = px.bar(
                        seg,
                        x="device_label",
                        y="overall_conv_%",
                        color="group_label",
                        barmode="group",
                        text_auto=".2f",
                        title="Tingkat Pembelian per Perangkat & Versi Situs",
                        labels={
                            "device_label": "Perangkat",
                            "overall_conv_%": "Tingkat Pembelian (%)",
                            "group_label": "Versi Situs",
                        },
                        color_discrete_map={
                            "Versi Standar": PALETTE["muted"],
                            "Versi Uji A": PALETTE["secondary"],
                            "Versi Uji B": PALETTE["success"],
                        },
                    )
                    st.plotly_chart(style_plotly(fig_seg, height=340), width="stretch")

            # Insight & Rekomendasi Tab 5
            winner = res_df.iloc[0]
            if winner["Versi Situs"] != "Versi Standar" and winner["p_raw"] < 0.05:
                st.markdown(
                    f'<div class="insight-box">'
                    f"<b>Temuan Utama & Saran:</b><br>"
                    f"• <b>{winner['Versi Situs']}</b> mencatat tingkat pembelian tertinggi sebesar "
                    f"<b>{winner['Tingkat Pembelian (%)']:.2f}%</b> "
                    f"(<b>{winner['Selisih vs Standar (%)']:+.2f}%</b> dibanding Versi Standar) "
                    f"dengan tingkat kunjungan langsung keluar <b>{winner['Langsung Keluar (%)']:.2f}%</b>.<br>"
                    f"• Secara statistik, perbedaan ini <b>terbukti nyata</b> (bukan faktor kebetulan).<br>"
                    f"• <b>Saran:</b> Terapkan <b>{winner['Versi Situs']}</b> sebagai tampilan utama situs "
                    f"secara bertahap sambil terus memantau kinerjanya di komputer, ponsel, dan tablet."
                    f"</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="insight-box">'
                    "<b>Temuan Utama & Saran:</b> Pada kombinasi penyaring saat ini belum ada versi uji "
                    "yang terbukti unggul secara statistik dibanding Versi Standar. Pertahankan Versi Standar "
                    "dan kumpulkan data pengujian tambahan."
                    "</div>",
                    unsafe_allow_html=True,
                )

st.markdown("---")
st.caption(
    "Proyek Akhir Analisis Data — Dicoding Bootcamp Batch 16 | "
    "Sumber data: Kaggle *Marketing and E-Commerce Analytics Dataset* (2021–2023)."
)
