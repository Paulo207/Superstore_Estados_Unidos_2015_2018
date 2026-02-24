import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Executive Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

  html, body, [class*="css"] {
      font-family: 'DM Sans', sans-serif;
      background-color: #0d0f14;
      color: #e8e6e1;
  }

  /* Sidebar */
  section[data-testid="stSidebar"] {
      background-color: #13151c !important;
      border-right: 1px solid #1e2130;
  }
  section[data-testid="stSidebar"] * { color: #c9c7c0 !important; }

  /* Main background */
  .main { background-color: #0d0f14; }
  .block-container { padding: 2rem 2.5rem; }

  /* Title */
  .dash-title {
      font-family: 'Syne', sans-serif;
      font-size: 2.6rem;
      font-weight: 800;
      letter-spacing: -1px;
      color: #f5c842;
      line-height: 1.1;
      margin-bottom: 0;
  }
  .dash-sub {
      font-size: 0.9rem;
      color: #6b7280;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      margin-top: 4px;
  }

  /* KPI Cards */
  .kpi-card {
      background: linear-gradient(145deg, #181b26, #1e2130);
      border: 1px solid #272b3a;
      border-radius: 16px;
      padding: 1.4rem 1.6rem;
      position: relative;
      overflow: hidden;
  }
  .kpi-card::before {
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      border-radius: 16px 16px 0 0;
  }
  .kpi-gold::before  { background: linear-gradient(90deg, #f5c842, #f08a24); }
  .kpi-blue::before  { background: linear-gradient(90deg, #4f8ef7, #818cf8); }
  .kpi-green::before { background: linear-gradient(90deg, #34d399, #059669); }
  .kpi-rose::before  { background: linear-gradient(90deg, #fb7185, #e11d48); }

  .kpi-label {
      font-size: 0.7rem;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: #6b7280;
      margin-bottom: 0.5rem;
  }
  .kpi-value {
      font-family: 'Syne', sans-serif;
      font-size: 2rem;
      font-weight: 700;
      color: #f0ede6;
      line-height: 1;
  }
  .kpi-delta {
      font-size: 0.78rem;
      color: #34d399;
      margin-top: 0.35rem;
  }

  /* Section headers */
  .section-header {
      font-family: 'Syne', sans-serif;
      font-size: 1.1rem;
      font-weight: 700;
      color: #c9c7c0;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      border-left: 3px solid #f5c842;
      padding-left: 0.7rem;
      margin-bottom: 1rem;
  }

  /* Divider */
  hr { border-color: #1e2130; }

  /* Plotly bg fix */
  .js-plotly-plot { border-radius: 12px; }

  /* Streamlit selectbox / multiselect */
  div[data-baseweb="select"] > div {
      background-color: #1e2130 !important;
      border-color: #272b3a !important;
      color: #e8e6e1 !important;
  }

  /* Remove Streamlit default padding on metric */
  div[data-testid="metric-container"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ─── Load Data ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("train.csv")
    df["Order Date"] = pd.to_datetime(df["Order Date"], dayfirst=True)
    df["Ship Date"]  = pd.to_datetime(df["Ship Date"],  dayfirst=True)
    df["Year"]  = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    return df

df = load_data()

# ─── Plotly theme ────────────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#9ca3af", size=12),
    margin=dict(l=10, r=10, t=36, b=10),
    xaxis=dict(gridcolor="#1e2130", zeroline=False),
    yaxis=dict(gridcolor="#1e2130", zeroline=False),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)"),
)
COLORS_CAT  = ["#f5c842", "#4f8ef7", "#34d399", "#fb7185", "#a78bfa",
               "#f97316", "#22d3ee", "#e879f9", "#86efac", "#fcd34d"]

# ─── Sidebar Filters ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filtros")
    st.markdown("---")

    years = sorted(df["Year"].unique())
    sel_years = st.multiselect("Ano", years, default=years)

    regions = sorted(df["Region"].unique())
    sel_regions = st.multiselect("Região", regions, default=regions)

    segments = sorted(df["Segment"].unique())
    sel_segments = st.multiselect("Segmento", segments, default=segments)

    categories = sorted(df["Category"].unique())
    sel_categories = st.multiselect("Categoria", categories, default=categories)

    st.markdown("---")
    st.markdown('<p style="font-size:0.7rem;color:#4b5563;">Superstore Sales Dataset · 2015–2018</p>', unsafe_allow_html=True)

# ─── Apply Filters ───────────────────────────────────────────────────────────
mask = (
    df["Year"].isin(sel_years) &
    df["Region"].isin(sel_regions) &
    df["Segment"].isin(sel_segments) &
    df["Category"].isin(sel_categories)
)
dff = df[mask]

# ─── Header ──────────────────────────────────────────────────────────────────
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.markdown('<p class="dash-title">Sales Executive Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="dash-sub">Superstore · Estados Unidos · 2015–2018</p>', unsafe_allow_html=True)
with col_h2:
    st.markdown(f"""
    <div style="text-align:right; padding-top:1rem;">
        <span style="background:#1e2130; border:1px solid #272b3a; padding:6px 14px; border-radius:20px; font-size:0.8rem; color:#9ca3af;">
            📦 {len(dff):,} registros filtrados
        </span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── KPI Cards ───────────────────────────────────────────────────────────────
total_sales   = dff["Sales"].sum()
total_orders  = dff["Order ID"].nunique()
total_customers = dff["Customer ID"].nunique()
avg_order     = dff.groupby("Order ID")["Sales"].sum().mean() if total_orders > 0 else 0

k1, k2, k3, k4 = st.columns(4)

def kpi_card(col, label, value, delta_text, color_class):
    col.markdown(f"""
    <div class="kpi-card {color_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-delta">{delta_text}</div>
    </div>
    """, unsafe_allow_html=True)

kpi_card(k1, "Receita Total",    f"${total_sales:,.0f}",   "↑ Acumulado do período", "kpi-gold")
kpi_card(k2, "Total de Pedidos", f"{total_orders:,}",       "Pedidos únicos",          "kpi-blue")
kpi_card(k3, "Clientes Únicos",  f"{total_customers:,}",    "Base de clientes",        "kpi-green")
kpi_card(k4, "Ticket Médio",     f"${avg_order:,.0f}",      "Por pedido",              "kpi-rose")

st.markdown("<br>", unsafe_allow_html=True)

# ─── Row 1: Trend + Category Donut ───────────────────────────────────────────
st.markdown('<p class="section-header">Tendência de Vendas</p>', unsafe_allow_html=True)
col1, col2 = st.columns([3, 1.2])

with col1:
    monthly = dff.groupby(["YearMonth", "Year"])["Sales"].sum().reset_index()
    monthly = monthly.sort_values("YearMonth")

    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=monthly["YearMonth"], y=monthly["Sales"],
        mode="lines",
        line=dict(color="#f5c842", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(245,200,66,0.08)",
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
    ))
    fig_trend.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Vendas Mensais — Todos os Anos", font=dict(size=13, color="#c9c7c0")),
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with col2:
    cat_sales = dff.groupby("Category")["Sales"].sum().reset_index()
    fig_donut = go.Figure(go.Pie(
        labels=cat_sales["Category"],
        values=cat_sales["Sales"],
        hole=0.62,
        marker=dict(colors=["#f5c842", "#4f8ef7", "#34d399"]),
        textinfo="label+percent",
        textfont=dict(size=11, color="#e8e6e1"),
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<extra></extra>",
    ))
    fig_donut.add_annotation(
        text=f"$<br>{total_sales/1e6:.1f}M",
        x=0.5, y=0.5, font_size=16, showarrow=False,
        font=dict(color="#f0ede6", family="Syne"),
    )
    fig_donut.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Receita por Categoria", font=dict(size=13, color="#c9c7c0")),
        showlegend=False,
    )
    st.plotly_chart(fig_donut, use_container_width=True)

# ─── Row 2: By Year + Region ─────────────────────────────────────────────────
st.markdown('<p class="section-header">Performance Anual & Regional</p>', unsafe_allow_html=True)
col3, col4 = st.columns(2)

with col3:
    year_sales = dff.groupby("Year")["Sales"].sum().reset_index()
    fig_year = go.Figure(go.Bar(
        x=year_sales["Year"].astype(str),
        y=year_sales["Sales"],
        marker=dict(
            color=year_sales["Sales"],
            colorscale=[[0, "#1e2130"], [1, "#f5c842"]],
            showscale=False,
        ),
        text=year_sales["Sales"].apply(lambda x: f"${x/1e3:.0f}K"),
        textposition="outside",
        textfont=dict(color="#f5c842", size=12, family="Syne"),
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
    ))
    fig_year.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Vendas por Ano", font=dict(size=13, color="#c9c7c0")),
    )
    st.plotly_chart(fig_year, use_container_width=True)

with col4:
    reg_sales = dff.groupby("Region")["Sales"].sum().sort_values().reset_index()
    fig_region = go.Figure(go.Bar(
        y=reg_sales["Region"],
        x=reg_sales["Sales"],
        orientation="h",
        marker=dict(
            color=reg_sales["Sales"],
            colorscale=[[0, "#1e2358"], [1, "#4f8ef7"]],
            showscale=False,
        ),
        text=reg_sales["Sales"].apply(lambda x: f"${x/1e3:.0f}K"),
        textposition="outside",
        textfont=dict(color="#4f8ef7", size=12, family="Syne"),
        hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>",
    ))
    fig_region.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Vendas por Região", font=dict(size=13, color="#c9c7c0")),
        xaxis=dict(gridcolor="#1e2130", zeroline=False),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", zeroline=False),
    )
    st.plotly_chart(fig_region, use_container_width=True)

# ─── Row 3: Sub-Category + Segment ───────────────────────────────────────────
st.markdown('<p class="section-header">Produtos & Segmentos</p>', unsafe_allow_html=True)
col5, col6 = st.columns([1.8, 1.2])

with col5:
    sub_sales = dff.groupby("Sub-Category")["Sales"].sum().sort_values(ascending=True).reset_index()
    fig_sub = go.Figure(go.Bar(
        y=sub_sales["Sub-Category"],
        x=sub_sales["Sales"],
        orientation="h",
        marker=dict(
            color=sub_sales["Sales"],
            colorscale=[[0, "#1a1e2a"], [0.5, "#a78bfa"], [1, "#f5c842"]],
            showscale=False,
        ),
        hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>",
    ))
    fig_sub.update_layout(
        PLOTLY_LAYOUT,
        height=400,
        title=dict(text="Receita por Sub-Categoria", font=dict(size=13, color="#c9c7c0")),
        xaxis=dict(gridcolor="#1e2130", zeroline=False),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", zeroline=False, tickfont=dict(size=11)),
    )
    st.plotly_chart(fig_sub, use_container_width=True)

with col6:
    seg_data = dff.groupby("Segment").agg(
        Sales=("Sales", "sum"),
        Orders=("Order ID", "nunique"),
    ).reset_index()
    seg_data["Ticket"] = seg_data["Sales"] / seg_data["Orders"]

    fig_seg = go.Figure()
    fig_seg.add_trace(go.Bar(
        name="Receita Total",
        x=seg_data["Segment"],
        y=seg_data["Sales"],
        marker_color="#f5c842",
        yaxis="y",
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
    ))
    fig_seg.add_trace(go.Scatter(
        name="Ticket Médio",
        x=seg_data["Segment"],
        y=seg_data["Ticket"],
        mode="lines+markers",
        line=dict(color="#34d399", width=2.5, dash="dot"),
        marker=dict(size=9, color="#34d399"),
        yaxis="y2",
        hovertemplate="<b>%{x}</b><br>Ticket: $%{y:,.0f}<extra></extra>",
    ))
    fig_seg.update_layout(
        PLOTLY_LAYOUT,
        height=400,
        title=dict(text="Receita & Ticket por Segmento", font=dict(size=13, color="#c9c7c0")),
        yaxis=dict(gridcolor="#1e2130", zeroline=False, title="Receita"),
        yaxis2=dict(overlaying="y", side="right", gridcolor="rgba(0,0,0,0)",
                    zeroline=False, title="Ticket Médio", tickfont=dict(color="#34d399")),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.12),
    )
    st.plotly_chart(fig_seg, use_container_width=True)

# ─── Row 4: Ship Mode + Sazonalidade ─────────────────────────────────────────
st.markdown('<p class="section-header">Logística & Sazonalidade</p>', unsafe_allow_html=True)
col7, col8 = st.columns(2)

with col7:
    ship_data = dff.groupby("Ship Mode")["Sales"].sum().reset_index().sort_values("Sales", ascending=False)
    fig_ship = go.Figure(go.Bar(
        x=ship_data["Ship Mode"],
        y=ship_data["Sales"],
        marker=dict(color=["#f5c842", "#4f8ef7", "#34d399", "#fb7185"]),
        text=ship_data["Sales"].apply(lambda x: f"${x/1e3:.0f}K"),
        textposition="outside",
        textfont=dict(size=12),
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
    ))
    fig_ship.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Receita por Modo de Envio", font=dict(size=13, color="#c9c7c0")),
    )
    st.plotly_chart(fig_ship, use_container_width=True)

with col8:
    month_names = {1:"Jan",2:"Fev",3:"Mar",4:"Abr",5:"Mai",6:"Jun",
                   7:"Jul",8:"Ago",9:"Set",10:"Out",11:"Nov",12:"Dez"}
    season = dff.groupby("Month")["Sales"].sum().reset_index()
    season["MonthName"] = season["Month"].map(month_names)

    fig_season = go.Figure(go.Bar(
        x=season["MonthName"],
        y=season["Sales"],
        marker=dict(
            color=season["Sales"],
            colorscale=[[0, "#131724"], [0.5, "#f08a24"], [1, "#f5c842"]],
            showscale=False,
        ),
        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
    ))
    fig_season.update_layout(
        PLOTLY_LAYOUT,
        height=280,
        title=dict(text="Sazonalidade — Vendas por Mês", font=dict(size=13, color="#c9c7c0")),
    )
    st.plotly_chart(fig_season, use_container_width=True)

# ─── Row 5: Top 10 States ────────────────────────────────────────────────────
st.markdown('<p class="section-header">Top 10 Estados por Receita</p>', unsafe_allow_html=True)
top_states = dff.groupby("State")["Sales"].sum().sort_values(ascending=False).head(10).reset_index()

fig_states = go.Figure(go.Bar(
    x=top_states["State"],
    y=top_states["Sales"],
    marker=dict(
        color=top_states["Sales"],
        colorscale=[[0, "#1e2130"], [0.4, "#4f8ef7"], [1, "#f5c842"]],
        showscale=False,
    ),
    text=top_states["Sales"].apply(lambda x: f"${x/1e3:.0f}K"),
    textposition="outside",
    textfont=dict(color="#c9c7c0", size=11),
    hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
))
fig_states.update_layout(
    PLOTLY_LAYOUT,
    height=300,
    title=dict(text="Receita por Estado", font=dict(size=13, color="#c9c7c0")),
)
st.plotly_chart(fig_states, use_container_width=True)

# ─── Raw Table ───────────────────────────────────────────────────────────────
with st.expander("🗃️  Ver Dados Brutos"):
    st.dataframe(
        dff[["Order Date","Order ID","Customer Name","Segment","Region",
             "Category","Sub-Category","Product Name","Ship Mode","Sales"]]
        .sort_values("Order Date", ascending=False)
        .reset_index(drop=True),
        use_container_width=True,
        height=350,
    )

# ─── Footer ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:2rem 0 1rem; color:#374151; font-size:0.75rem;">
    Dashboard construído com Streamlit + Plotly · Superstore Sales Dataset
</div>
""", unsafe_allow_html=True)