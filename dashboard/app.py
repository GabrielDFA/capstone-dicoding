"""Dasbor Interaktif Capstone: Marketing & Content Performance (Dicoding Batch 16)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Marketing & Content Performance Dashboard",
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
            margin-top: 0.5rem;
            margin-bottom: 0.8rem;
            font-size: 0.92rem;
        }
        .warn-box {
            background-color: rgba(231, 111, 81, 0.08);
            border-left: 4px solid #E76F51;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            margin-top: 0.5rem;
            margin-bottom: 0.8rem;
            font-size: 0.92rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Data Loading & Helper Functions
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data(show_spinner="Memuat dataset bersih...")
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    tx_path = DATA_DIR / "clean_ecommerce_data.csv"
    ev_path = DATA_DIR / "events_summary.csv"

    tx = pd.read_csv(tx_path)
    ev = pd.read_csv(ev_path)

    tx["year"] = tx["year_month"].str[:4].astype(int)
    tx["month"] = tx["year_month"].str[5:7].astype(int)
    tx["is_campaign"] = tx["is_campaign"].astype(bool)
    tx["campaign_type"] = np.where(tx["is_campaign"], "Campaign", "Non-Campaign")
    tx["premium_label"] = np.where(tx["is_premium"] == 1, "Premium", "Reguler")

    ev["year"] = ev["year_month"].str[:4].astype(int)
    ev["is_campaign"] = ev["is_campaign"].astype(bool)
    ev["campaign_type"] = np.where(ev["is_campaign"], "Campaign", "Non-Campaign")

    return tx, ev


def two_prop_ztest(
    success_a: float, n_a: float, success_b: float, n_b: float
) -> tuple[float, float, float]:
    """Two-sided two-proportion z-test using math.erfc (no SciPy dependency)."""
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


def compute_funnel_table(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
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
        return f"${val / 1_000_000:,.2f}M"
    if abs(val) >= 1_000:
        return f"${val / 1_000:,.1f}K"
    return f"${val:,.2f}"


def fmt_p_value(p: float) -> str:
    if p < 0.0001:
        return "< 0.0001"
    return f"{p:.4f}"


def style_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=45, b=20),
        font=dict(size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
    )
    return fig


# ---------------------------------------------------------------------------
# Load Data
# ---------------------------------------------------------------------------
try:
    tx_raw, ev_raw = load_data()
except FileNotFoundError as exc:
    st.error(
        f"Dataset bersih tidak ditemukan: `{exc}`. "
        "Pastikan file `data/clean_ecommerce_data.csv` dan `data/events_summary.csv` tersedia."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar Global Filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎛️ Filter Global")
    st.caption("Filter berlaku dinamis pada grafik dan KPI yang relevan.")

    all_years = sorted(tx_raw["year"].unique().tolist())
    sel_years = st.multiselect(
        "Tahun (Transaksi & Events)",
        options=all_years,
        default=all_years,
    )

    st.markdown("---")
    st.caption("**Filter Transaksi**")
    all_channels = sorted(tx_raw["channel"].unique().tolist())
    sel_channels = st.multiselect(
        "Saluran Kampanye (Channel)",
        options=all_channels,
        default=all_channels,
    )

    all_categories = sorted(tx_raw["category"].dropna().unique().tolist())
    sel_categories = st.multiselect(
        "Kategori Produk",
        options=all_categories,
        default=all_categories,
    )

    all_countries = sorted(tx_raw["country"].dropna().unique().tolist())
    sel_countries = st.multiselect(
        "Negara Pelanggan",
        options=all_countries,
        default=all_countries,
    )

    st.markdown("---")
    st.caption("**Filter Web Events (Funnel & A/B)**")
    all_devices = sorted(ev_raw["device_type"].unique().tolist())
    sel_devices = st.multiselect(
        "Tipe Perangkat (Device)",
        options=all_devices,
        default=all_devices,
    )

    all_sources = sorted(ev_raw["traffic_source"].unique().tolist())
    sel_sources = st.multiselect(
        "Sumber Trafik (Traffic Source)",
        options=all_sources,
        default=all_sources,
    )

    st.markdown("---")
    st.caption(
        "📌 **Catatan:** `device_type` dan `traffic_source` berasal dari log web "
        "(`events_summary.csv`), sedangkan `channel`, `category`, dan `country` "
        "berasal dari data transaksi (`clean_ecommerce_data.csv`)."
    )

# Apply filters
tx_f = tx_raw[
    tx_raw["year"].isin(sel_years)
    & tx_raw["channel"].isin(sel_channels)
    & tx_raw["category"].isin(sel_categories)
    & tx_raw["country"].isin(sel_countries)
].copy()

ev_f = ev_raw[
    ev_raw["year"].isin(sel_years)
    & ev_raw["device_type"].isin(sel_devices)
    & ev_raw["traffic_source"].isin(sel_sources)
].copy()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="main-title">📊 Analisis Performa Pemasaran & Konten Digital E-Commerce</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">'
    "Capstone Project Data Analytics — Dicoding Bootcamp Batch 16 &nbsp;|&nbsp; "
    f"Periode Aktif: <b>{', '.join(map(str, sel_years)) if sel_years else '-'}</b> &nbsp;|&nbsp; "
    f"Transaksi Terfilter: <b>{len(tx_f):,}</b> &nbsp;|&nbsp; "
    f"Web Events Terfilter: <b>{int(ev_f['event_count'].sum()):,}</b>"
    "</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Global KPI Row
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
k1.metric("Net Revenue", fmt_usd(net_revenue), f"{tx_f['customer_id'].nunique():,} pelanggan")
k2.metric("Transaksi Valid", f"{total_tx:,}", f"{len(completed_tx):,} completed")
k3.metric("AOV (Completed)", f"${aov_completed:,.2f}")
k4.metric("Refund Rate", f"{refund_rate:.2f}%", f"{len(refund_tx):,} refund", delta_color="inverse")
k5.metric("Overall Conversion", f"{overall_conv:.2f}%", "purchase / view")
k6.metric("Bounce Rate", f"{bounce_rate:.2f}%", f"{total_bounces:,} bounce", delta_color="inverse")

st.markdown("")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "📈 Ringkasan & Tren",
        "📣 Kampanye & Saluran",
        "🔽 Funnel & Web Events",
        "🧪 A/B Testing",
        "🛍️ Produk, Pelanggan & Diskon",
        "💡 Rekomendasi Bisnis",
    ]
)

# ---------------------------------------------------------------------------
# TAB 1: Executive Overview & Monthly Trends
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Tren Penjualan Bulanan & Kesehatan Transaksi")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk kombinasi filter saat ini.")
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
            monthly["month_num"].isin([11, 12]), "Peak (Nov–Des)", "Regular"
        )

        col_l, col_r = st.columns([1.6, 1])

        with col_l:
            fig_rev = px.bar(
                monthly,
                x="year_month",
                y="net_revenue",
                color="season",
                title="Net Revenue Bulanan (Sorotan Musim Puncak Nov–Des)",
                labels={"year_month": "Bulan", "net_revenue": "Net Revenue (USD)", "season": "Periode"},
                color_discrete_map={
                    "Peak (Nov–Des)": PALETTE["accent"],
                    "Regular": PALETTE["primary"],
                },
            )
            fig_rev.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(style_plotly(fig_rev, height=390), width="stretch")

        with col_r:
            fig_ref = go.Figure()
            fig_ref.add_trace(
                go.Scatter(
                    x=monthly["year_month"],
                    y=monthly["refund_rate"],
                    mode="lines+markers",
                    name="Refund Rate (%)",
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
                title="Stabilitas Refund Rate Bulanan (%)",
                xaxis_title="Bulan",
                yaxis_title="Refund Rate (%)",
                xaxis_tickangle=-45,
            )
            st.plotly_chart(style_plotly(fig_ref, height=390), width="stretch")

        peak_df = monthly[monthly["month_num"].isin([11, 12])]
        reg_df = monthly[~monthly["month_num"].isin([11, 12])]
        if not peak_df.empty and not reg_df.empty:
            peak_avg = peak_df["net_revenue"].mean()
            reg_avg = reg_df["net_revenue"].mean()
            uplift_peak = (peak_avg - reg_avg) / reg_avg * 100
            st.markdown(
                f'<div class="insight-box">'
                f"<b>Temuan Musiman:</b> Rata-rata <i>net revenue</i> pada bulan puncak <b>Nov–Des</b> "
                f"mencapai <b>{fmt_usd(peak_avg)}/bulan</b>, atau <b>+{uplift_peak:.1f}% lebih tinggi</b> "
                f"dibanding bulan reguler ({fmt_usd(reg_avg)}/bulan), sementara <i>refund rate</i> "
                f"relatif stabil di kisaran <b>{avg_ref:.2f}%</b>."
                f"</div>",
                unsafe_allow_html=True,
            )

        with st.expander("Lihat Tabel Ringkasan Bulanan"):
            st.dataframe(
                monthly[["year_month", "net_revenue", "tx_count", "unique_customers", "refund_rate"]]
                .rename(
                    columns={
                        "year_month": "Bulan",
                        "net_revenue": "Net Revenue ($)",
                        "tx_count": "Transaksi",
                        "unique_customers": "Pelanggan Unik",
                        "refund_rate": "Refund Rate (%)",
                    }
                )
                .style.format({"Net Revenue ($)": "${:,.2f}", "Refund Rate (%)": "{:.2f}%"}),
                width="stretch",
                hide_index=True,
            )

# ---------------------------------------------------------------------------
# TAB 2: Campaigns & Marketing Channels
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Efektivitas Saluran Pemasaran & Kampanye")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk kombinasi filter saat ini.")
    else:
        ch_perf = (
            tx_f.groupby("channel", as_index=False)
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
                y="channel",
                orientation="h",
                color="channel",
                title="Kontribusi Net Revenue per Saluran (Channel)",
                labels={"net_revenue": "Net Revenue (USD)", "channel": "Saluran"},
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
                title="Proporsi Revenue: Campaign vs Non-Campaign",
                color="campaign_type",
                color_discrete_map={
                    "Campaign": PALETTE["primary"],
                    "Non-Campaign": PALETTE["warning"],
                },
            )
            fig_pie.update_traces(textinfo="percent+label")
            st.plotly_chart(style_plotly(fig_pie, height=380), width="stretch")

        # Campaign-level analysis (exclude Non-Campaign / campaign_id == 0)
        active_camps = tx_f[tx_f["campaign_id"] != 0].copy()
        if active_camps.empty:
            st.info("Filter saat ini hanya mencakup transaksi Non-Campaign (tidak ada kampanye aktif).")
        else:
            camp_perf = (
                active_camps.groupby(
                    ["campaign_id", "channel", "objective", "target_segment", "expected_uplift"],
                    as_index=False,
                )
                .agg(
                    net_revenue=("gross_revenue", "sum"),
                    tx_count=("transaction_id", "count"),
                    refund_count=("refund_flag", "sum"),
                )
            )
            camp_perf["refund_rate"] = camp_perf["refund_count"] / camp_perf["tx_count"] * 100
            camp_perf["campaign_label"] = "C" + camp_perf["campaign_id"].astype(str) + " (" + camp_perf["channel"] + ")"

            st.markdown("#### Korelasi `expected_uplift` vs Realisasi Kampanye")
            col_s1, col_s2 = st.columns([1.4, 1])

            with col_s1:
                fig_sc = px.scatter(
                    camp_perf,
                    x="expected_uplift",
                    y="net_revenue",
                    size="tx_count",
                    color="channel",
                    hover_data=["campaign_id", "objective", "target_segment", "tx_count", "refund_rate"],
                    title="Expected Uplift vs Net Revenue per Kampanye",
                    labels={
                        "expected_uplift": "Expected Uplift",
                        "net_revenue": "Net Revenue (USD)",
                        "channel": "Saluran",
                    },
                    color_discrete_sequence=CHANNEL_COLORS,
                )
                st.plotly_chart(style_plotly(fig_sc, height=380), width="stretch")

            with col_s2:
                corr_tx = camp_perf["expected_uplift"].corr(camp_perf["tx_count"])
                corr_rev = camp_perf["expected_uplift"].corr(camp_perf["net_revenue"])
                st.markdown("**Ringkasan Statistik Kampanye Aktif**")
                st.metric("Jumlah Kampanye Aktif", f"{len(camp_perf):,}")
                st.metric("Korelasi Uplift vs Transaksi (r)", f"{corr_tx:.3f}" if pd.notna(corr_tx) else "-")
                st.metric("Korelasi Uplift vs Revenue (r)", f"{corr_rev:.3f}" if pd.notna(corr_rev) else "-")
                st.markdown(
                    '<div class="warn-box">'
                    "<b>Catatan Analitis:</b> Korelasi yang sangat tinggi (mendekati 1,0) "
                    "patut divalidasi secara kritis karena dapat mencerminkan karakteristik "
                    "generasi data sintetis."
                    "</div>",
                    unsafe_allow_html=True,
                )

            top_n = st.radio(
                "Tampilkan peringkat kampanye berdasarkan Net Revenue:",
                options=["Top 10 Kampanye", "Bottom 10 Kampanye"],
                horizontal=True,
            )
            ranked = (
                camp_perf.sort_values("net_revenue", ascending=(top_n.startswith("Bottom")))
                .head(10)
            )
            st.dataframe(
                ranked[
                    [
                        "campaign_id",
                        "channel",
                        "objective",
                        "target_segment",
                        "expected_uplift",
                        "tx_count",
                        "net_revenue",
                        "refund_rate",
                    ]
                ].rename(
                    columns={
                        "campaign_id": "ID",
                        "channel": "Saluran",
                        "objective": "Objektif",
                        "target_segment": "Target Segmen",
                        "expected_uplift": "Expected Uplift",
                        "tx_count": "Transaksi",
                        "net_revenue": "Net Revenue ($)",
                        "refund_rate": "Refund Rate (%)",
                    }
                ).style.format(
                    {
                        "Expected Uplift": "{:.2f}",
                        "Net Revenue ($)": "${:,.2f}",
                        "Refund Rate (%)": "{:.2f}%",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

# ---------------------------------------------------------------------------
# TAB 3: Funnel & Web Events Analysis
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Corong Konversi Web (Funnel Analysis) & Performa Konten")

    if ev_f.empty:
        st.warning("Tidak ada data web events untuk kombinasi filter saat ini.")
    else:
        f_camp = compute_funnel_table(ev_f, "campaign_type")
        f_src = compute_funnel_table(ev_f, "traffic_source").sort_values(
            "cart_to_purchase_%", ascending=False
        )
        f_dev = compute_funnel_table(ev_f, "device_type").sort_values(
            "overall_conv_%", ascending=False
        )

        c1, c2 = st.columns([1.15, 1.15])
        with c1:
            stages = ["view", "click", "add_to_cart", "purchase"]
            stage_labels = ["View", "Click", "Add to Cart", "Purchase"]

            camp_row = f_camp[f_camp["campaign_type"] == "Campaign"]
            non_row = f_camp[f_camp["campaign_type"] == "Non-Campaign"]

            camp_vals = [int(camp_row[s].iloc[0]) if not camp_row.empty else 0 for s in stages]
            non_vals = [int(non_row[s].iloc[0]) if not non_row.empty else 0 for s in stages]

            def pct_prev_list(vals: list[int]) -> list[float]:
                out = [100.0]
                for i in range(1, len(vals)):
                    out.append((vals[i] / vals[i - 1] * 100.0) if vals[i - 1] > 0 else 0.0)
                return out

            def fmt_k(v: int) -> str:
                return f"{v / 1000:,.1f}k" if v >= 1000 else f"{v:,}"

            camp_pct = pct_prev_list(camp_vals)
            non_pct = pct_prev_list(non_vals)

            max_val = max(camp_vals + non_vals + [1])
            axis_lim = max_val * 1.48

            fig_fun = go.Figure()
            fig_fun.add_trace(
                go.Bar(
                    name="Campaign",
                    y=stage_labels,
                    x=[-v for v in camp_vals],
                    orientation="h",
                    marker=dict(color=PALETTE["primary"]),
                    hovertemplate="Campaign - %{y}: %{customdata}<extra></extra>",
                    customdata=[f"{fmt_k(v)} ({p:.0f}%)" for v, p in zip(camp_vals, camp_pct)],
                )
            )
            fig_fun.add_trace(
                go.Bar(
                    name="Non-Campaign",
                    y=stage_labels,
                    x=non_vals,
                    orientation="h",
                    marker=dict(color=PALETTE["warning"]),
                    hovertemplate="Non-Campaign - %{y}: %{customdata}<extra></extra>",
                    customdata=[f"{fmt_k(v)} ({p:.0f}%)" for v, p in zip(non_vals, non_pct)],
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
                        text=f"{fmt_k(v_c)} ({p_c:.0f}%)",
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
                        text=f"{fmt_k(v_n)} ({p_n:.0f}%)",
                        xanchor="left",
                        yanchor="middle",
                        showarrow=False,
                        font=dict(size=11),
                    )
                )

            fig_fun.update_layout(
                title="Funnel Konversi: Campaign vs Non-Campaign",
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
                margin=dict(l=95, r=95, t=75, b=25),
                legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="right", x=1),
            )
            st.plotly_chart(fig_fun, width="stretch")
            

        with c2:
            src_melt = f_src.melt(
                id_vars="traffic_source",
                value_vars=["view_to_click_%", "click_to_cart_%", "cart_to_purchase_%", "overall_conv_%"],
                var_name="Tahap",
                value_name="Rasio (%)",
            )
            stage_name_map = {
                "view_to_click_%": "View → Click",
                "click_to_cart_%": "Click → Cart",
                "cart_to_purchase_%": "Cart → Purchase",
                "overall_conv_%": "Overall (View → Purchase)",
            }
            src_melt["Tahap"] = src_melt["Tahap"].map(stage_name_map)
            fig_src = px.bar(
                src_melt,
                x="traffic_source",
                y="Rasio (%)",
                color="Tahap",
                barmode="group",
                title="Rasio Konversi per Sumber Trafik (Traffic Source)",
                labels={"traffic_source": "Sumber Trafik", "Rasio (%)": "Rasio Konversi (%)"},
                color_discrete_sequence=[
                    PALETTE["light"],
                    PALETTE["secondary"],
                    PALETTE["accent"],
                    PALETTE["primary"],
                ],
            )
            st.plotly_chart(style_plotly(fig_src, height=400), width="stretch")

        st.markdown(
            '<div class="warn-box">'
            "<b>Titik Drop-Off Kritis:</b> Perhatikan kontras tajam pada tahap "
            "<b>Add to Cart → Purchase</b> antara trafik <b>Campaign</b> vs "
            "<b>Non-Campaign / Organik / Direct</b>. Ini menjadi peluang utama "
            "untuk strategi <i>abandoned cart recovery</i> dan optimasi halaman checkout."
            "</div>",
            unsafe_allow_html=True,
        )

        col_t1, col_t2 = st.columns([1.3, 1])
        with col_t1:
            st.markdown("#### Detail Funnel per Sumber Trafik")
            st.dataframe(
                f_src[
                    [
                        "traffic_source",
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
                        "traffic_source": "Traffic Source",
                        "view": "View",
                        "click": "Click",
                        "add_to_cart": "Add to Cart",
                        "purchase": "Purchase",
                        "cart_to_purchase_%": "Cart→Buy (%)",
                        "overall_conv_%": "Overall (%)",
                        "bounce_rate_%": "Bounce (%)",
                    }
                ).style.format(
                    {
                        "Cart→Buy (%)": "{:.2f}%",
                        "Overall (%)": "{:.2f}%",
                        "Bounce (%)": "{:.2f}%",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        with col_t2:
            st.markdown("#### Performa per Tipe Perangkat")
            fig_dev = px.bar(
                f_dev,
                x="device_type",
                y=["overall_conv_%", "bounce_rate_%"],
                barmode="group",
                title="Overall Conversion vs Bounce Rate per Device",
                labels={"device_type": "Device", "value": "Persentase (%)", "variable": "Metrik"},
                color_discrete_map={
                    "overall_conv_%": PALETTE["success"],
                    "bounce_rate_%": PALETTE["accent"],
                },
            )
            st.plotly_chart(style_plotly(fig_dev, height=300), width="stretch")

# ---------------------------------------------------------------------------
# TAB 4: A/B Testing Panel
# ---------------------------------------------------------------------------
with tab4:
    st.subheader("Evaluasi A/B Testing (`experiment_group`)")

    st.markdown(
        "Uji eksperimen A/B membandingkan performa versi standar website (**Control**) "
        "dengan dua versi alternatif (**Variant_A** dan **Variant_B**) pada pengunjung berbeda "
        "untuk mengetahui versi mana yang paling efektif mendorong pembelian."
    )
    g1, g2, g3 = st.columns(3)
    with g1:
        st.info(
            "**`Control` (Baseline)**\n\n"
            "Kelompok pembanding yang menerima **tampilan/alur standar saat ini**. "
            "Digunakan sebagai patokan dasar untuk mengukur seberapa besar perubahan pada varian baru."
        )
    with g2:
        st.info(
            "**`Variant_A` (Uji Alternatif 1)**\n\n"
            "Kelompok eksperimen pertama yang menerima **modifikasi pengalaman pengguna** "
            "dibanding `Control`, lalu diukur kenaikan konversi dan perubahan *bounce rate*-nya."
        )
    with g3:
        st.info(
            "**`Variant_B` (Uji Alternatif 2)**\n\n"
            "Kelompok eksperimen kedua yang menerima **modifikasi alternatif lain** "
            "dibanding `Control` dan `Variant_A`. Pada data ini, pembeda utamanya tampak paling "
            "kuat pada tahap penyelesaian *checkout* (`Add to Cart → Purchase`)."
        )
    st.caption(
        "ℹ️ **Catatan Keterbatasan Data:** Dataset publik Kaggle ini hanya mencantumkan label "
        "`experiment_group` (`Control`, `Variant_A`, `Variant_B`) tanpa metadata detail perubahan "
        "UI/fitur/teks spesifik yang diuji di tiap varian. Oleh karena itu, perbandingan dilakukan "
        "secara objektif berdasarkan hasil metrik perilaku pengguna."
    )

    if ev_f.empty:
        st.warning("Tidak ada data web events untuk kombinasi filter saat ini.")
    else:
        ab_df = compute_funnel_table(ev_f, "experiment_group")
        if "Control" not in ab_df["experiment_group"].values:
            st.warning("Kelompok `Control` tidak tersedia pada filter saat ini untuk uji perbandingan.")
        else:
            ctrl = ab_df[ab_df["experiment_group"] == "Control"].iloc[0]
            ctrl_total_ev = ctrl[["view", "click", "add_to_cart", "purchase", "bounce"]].sum()

            results = []
            for _, row in ab_df.iterrows():
                grp = row["experiment_group"]
                row_total_ev = row[["view", "click", "add_to_cart", "purchase", "bounce"]].sum()
                if grp == "Control":
                    results.append(
                        {
                            "Group": grp,
                            "Views": int(row["view"]),
                            "Purchases": int(row["purchase"]),
                            "Overall Conv (%)": row["overall_conv_%"],
                            "Lift vs Control (%)": 0.0,
                            "z-score": 0.0,
                            "p-value": "-",
                            "Signifikan (α=0.05)": "Baseline",
                            "Cart→Buy (%)": row["cart_to_purchase_%"],
                            "Bounce Rate (%)": row["bounce_rate_%"],
                            "Bounce z-score": 0.0,
                        }
                    )
                else:
                    z_conv, p_conv, lift_conv = two_prop_ztest(
                        ctrl["purchase"], ctrl["view"], row["purchase"], row["view"]
                    )
                    z_bnc, _, _ = two_prop_ztest(
                        ctrl["bounce"], ctrl_total_ev, row["bounce"], row_total_ev
                    )
                    results.append(
                        {
                            "Group": grp,
                            "Views": int(row["view"]),
                            "Purchases": int(row["purchase"]),
                            "Overall Conv (%)": row["overall_conv_%"],
                            "Lift vs Control (%)": lift_conv,
                            "z-score": z_conv,
                            "p-value": fmt_p_value(p_conv),
                            "Signifikan (α=0.05)": "Ya ✅" if p_conv < 0.05 else "Tidak",
                            "Cart→Buy (%)": row["cart_to_purchase_%"],
                            "Bounce Rate (%)": row["bounce_rate_%"],
                            "Bounce z-score": z_bnc,
                        }
                    )

            res_df = pd.DataFrame(results).sort_values("Overall Conv (%)", ascending=False)

            # Winner highlight cards
            cols = st.columns(len(res_df))
            for idx, (_, r) in enumerate(res_df.iterrows()):
                delta_str = (
                    "Baseline"
                    if r["Group"] == "Control"
                    else f"{r['Lift vs Control (%)']:+.2f}% lift (p {r['p-value']})"
                )
                cols[idx].metric(
                    f"Group: {r['Group']}",
                    f"{r['Overall Conv (%)']:.2f}%",
                    delta_str,
                )

            c1, c2 = st.columns([1.2, 1])
            with c1:
                ab_melt = res_df.melt(
                    id_vars="Group",
                    value_vars=["Overall Conv (%)", "Cart→Buy (%)", "Bounce Rate (%)"],
                    var_name="Metrik",
                    value_name="Nilai (%)",
                )
                fig_ab = px.bar(
                    ab_melt,
                    x="Metrik",
                    y="Nilai (%)",
                    color="Group",
                    barmode="group",
                    text_auto=".2f",
                    title="Perbandingan Metrik Utama per Kelompok Eksperimen",
                    color_discrete_map={
                        "Control": PALETTE["muted"],
                        "Variant_A": PALETTE["secondary"],
                        "Variant_B": PALETTE["success"],
                    },
                )
                st.plotly_chart(style_plotly(fig_ab, height=380), width="stretch")

            with c2:
                st.markdown("#### Uji Hipotesis (Two-Proportion z-test)")
                st.dataframe(
                    res_df[
                        [
                            "Group",
                            "Views",
                            "Purchases",
                            "Overall Conv (%)",
                            "Lift vs Control (%)",
                            "z-score",
                            "p-value",
                            "Signifikan (α=0.05)",
                        ]
                    ].style.format(
                        {
                            "Overall Conv (%)": "{:.2f}%",
                            "Lift vs Control (%)": "{:+.2f}%",
                            "z-score": "{:.2f}",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )
                st.caption(
                    "Metode: *two-sided two-proportion z-test* terhadap `Control` pada tingkat "
                    "signifikansi α = 0,05. Metrik dihitung ulang otomatis mengikuti filter "
                    "`Tahun`, `Device`, dan `Traffic Source`."
                )

            # Segment consistency check (device_type)
            with st.expander("Cek Konsistensi A/B Test per Tipe Perangkat (Simpson's Paradox Check)"):
                seg = compute_funnel_table(ev_f, ["device_type", "experiment_group"])
                if not seg.empty:
                    fig_seg = px.bar(
                        seg,
                        x="device_type",
                        y="overall_conv_%",
                        color="experiment_group",
                        barmode="group",
                        text_auto=".2f",
                        title="Overall Conversion per Device & Kelompok Eksperimen",
                        labels={
                            "device_type": "Device",
                            "overall_conv_%": "Overall Conversion (%)",
                            "experiment_group": "Group",
                        },
                        color_discrete_map={
                            "Control": PALETTE["muted"],
                            "Variant_A": PALETTE["secondary"],
                            "Variant_B": PALETTE["success"],
                        },
                    )
                    st.plotly_chart(style_plotly(fig_seg, height=340), width="stretch")

# ---------------------------------------------------------------------------
# TAB 5: Products, Customers & Discount Impact
# ---------------------------------------------------------------------------
with tab5:
    st.subheader("Segmentasi Produk, Pelanggan & Efektivitas Diskon")

    if tx_f.empty:
        st.warning("Tidak ada data transaksi untuk kombinasi filter saat ini.")
    else:
        c1, c2 = st.columns([1.2, 1])
        with c1:
            cat_prem = (
                tx_f.groupby(["category", "premium_label"], as_index=False)["gross_revenue"]
                .sum()
            )
            cat_order = (
                cat_prem.groupby("category")["gross_revenue"]
                .sum()
                .sort_values(ascending=True)
                .index.tolist()
            )
            fig_cat = px.bar(
                cat_prem,
                x="gross_revenue",
                y="category",
                color="premium_label",
                orientation="h",
                category_orders={"category": cat_order},
                title="Net Revenue per Kategori (Premium vs Reguler)",
                labels={
                    "gross_revenue": "Net Revenue (USD)",
                    "category": "Kategori",
                    "premium_label": "Segmen Produk",
                },
                color_discrete_map={
                    "Premium": PALETTE["primary"],
                    "Reguler": PALETTE["light"],
                },
            )
            st.plotly_chart(style_plotly(fig_cat, height=370), width="stretch")

        with c2:
            ctry = (
                tx_f.groupby("country", as_index=False)
                .agg(net_revenue=("gross_revenue", "sum"), tx_count=("transaction_id", "count"))
                .sort_values("net_revenue", ascending=False)
            )
            fig_ctry = px.bar(
                ctry,
                x="country",
                y="net_revenue",
                text_auto=".3s",
                title="Net Revenue per Negara Pelanggan",
                labels={"country": "Negara", "net_revenue": "Net Revenue (USD)"},
                color_discrete_sequence=[PALETTE["secondary"]],
            )
            st.plotly_chart(style_plotly(fig_ctry, height=370), width="stretch")

        st.markdown("---")
        c3, c4 = st.columns([1, 1.25])
        with c3:
            tier_order = ["Bronze", "Silver", "Gold", "Platinum"]
            existing_tiers = [t for t in tier_order if t in tx_f["loyalty_tier"].unique()]
            loy = (
                tx_f.groupby("loyalty_tier", as_index=False)
                .agg(
                    net_revenue=("gross_revenue", "sum"),
                    aov=("gross_revenue", "mean"),
                    customers=("customer_id", "nunique"),
                )
            )
            fig_loy = px.bar(
                loy,
                x="loyalty_tier",
                y="net_revenue",
                category_orders={"loyalty_tier": existing_tiers},
                text_auto=".3s",
                title="Net Revenue berdasarkan Loyalty Tier",
                labels={"loyalty_tier": "Loyalty Tier", "net_revenue": "Net Revenue (USD)"},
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
                    name="AOV (USD)",
                    marker_color=PALETTE["primary"],
                    yaxis="y",
                )
            )
            fig_disc.add_trace(
                go.Scatter(
                    x=disc_agg["disc_pct"].astype(str) + "%",
                    y=disc_agg["avg_qty"],
                    name="Rata-rata Item / Transaksi",
                    mode="lines+markers",
                    line=dict(color=PALETTE["accent"], width=2.5),
                    marker=dict(size=8),
                    yaxis="y2",
                )
            )
            fig_disc.update_layout(
                title="Dampak Besaran Diskon terhadap AOV & Jumlah Item",
                xaxis_title="Diskon (%)",
                yaxis=dict(title="AOV (USD)"),
                yaxis2=dict(title="Avg Qty / Transaksi", overlaying="y", side="right", range=[0, 2.5]),
            )
            st.plotly_chart(style_plotly(fig_disc, height=350), width="stretch")

        prem_rev = tx_f[tx_f["is_premium"] == 1]["gross_revenue"].sum()
        prem_share = (prem_rev / net_revenue * 100) if net_revenue > 0 else 0
        st.markdown(
            f'<div class="insight-box">'
            f"<b>Insight Produk & Diskon:</b> Produk <b>Premium</b> menyumbang "
            f"<b>{prem_share:.1f}%</b> dari total <i>net revenue</i> terfilter ({fmt_usd(prem_rev)}). "
            f"Sementara itu, peningkatan diskon tidak secara otomatis mendorong kenaikan jumlah "
            f"barang per transaksi, sehingga diskon tinggi berisiko menggerus margin."
            f"</div>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 6: Recommendations & Export
# ---------------------------------------------------------------------------
with tab6:
    st.subheader("Rekomendasi Bisnis Strategis & Ekspor Ringkasan")

    r1, r2 = st.columns(2)
    with r1:
        st.markdown(
            """
            #### 1. Tutup Kebocoran *Cart-to-Purchase* (Organik & Direct)
            - *Temuan*: Konversi `add_to_cart → purchase` trafik Non-Campaign/Organik & Direct sangat rendah dibanding trafik Campaign.
            - *Aksi*: Implementasikan alur *abandoned cart recovery* (email/notifikasi otomatis + pengingat stok), sederhanakan proses checkout, dan tampilkan estimasi ongkir lebih awal.

            #### 2. Rollout Penuh `Variant_B`
            - *Temuan*: Uji *two-proportion z-test* membuktikan `Variant_B` meningkatkan *overall conversion* secara signifikan ($p < 0{,}001$) sekaligus menekan *bounce rate*.
            - *Aksi*: Jadikan `Variant_B` sebagai tampilan default situs sambil memantau konsistensi performa per tipe perangkat (*Desktop/Mobile/Tablet*).
            """
        )

    with r2:
        st.markdown(
            """
            #### 3. Fokus Anggaran pada Saluran Efektif & Puncak Nov–Des
            - *Temuan*: **Affiliate** dan **Paid Search** menjadi kontributor revenue terbesar, dengan lonjakan musiman konsisten setiap **November–Desember**.
            - *Aksi*: Tingkatkan alokasi anggaran kampanye pada Q4 (terutama **Email**, **Paid Search**, dan **Affiliate**) jauh sebelum periode puncak.

            #### 4. Ganti Diskon *Blanket* Tinggi dengan Promo Terarah Produk Premium
            - *Temuan*: Produk **Premium** menopang **>77% net revenue**, sedangkan diskon tinggi (15%–20%) tidak menaikkan jumlah item per transaksi namun menurunkan AOV.
            - *Aksi*: Alihkan diskon merata menjadi *bundling*, *minimum spend threshold*, atau insentif khusus segmen loyalitas tinggi.
            """
        )

    st.markdown("---")
    st.markdown("#### Unduh Data Ringkasan Sesuai Filter")
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.download_button(
            label="⬇️ Unduh Data Transaksi Terfilter (CSV)",
            data=tx_f.to_csv(index=False).encode("utf-8"),
            file_name="filtered_transactions.csv",
            mime="text/csv",
            disabled=tx_f.empty,
        )
    with col_d2:
        st.download_button(
            label="⬇️ Unduh Ringkasan Web Events Terfilter (CSV)",
            data=ev_f.to_csv(index=False).encode("utf-8"),
            file_name="filtered_events_summary.csv",
            mime="text/csv",
            disabled=ev_f.empty,
        )

st.markdown("---")
st.caption(
    "Capstone Project Data Analytics — Dicoding Bootcamp Batch 16 | "
    "Sumber data: Kaggle *Marketing and E-Commerce Analytics Dataset* (2021–2023)."
)
