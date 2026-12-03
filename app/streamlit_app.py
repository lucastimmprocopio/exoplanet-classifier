"""Dashboard Streamlit do exoplanet-classifier.

Rodar localmente:
    uv run streamlit run app/streamlit_app.py
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

CLASSES = ["Terrestre", "Super Terra", "Mini Netuno", "Netuniano", "Gigante Gasoso"]

FEATURE_COLS = [
    "pl_bmasse",
    "pl_orbper",
    "pl_orbsmax",
    "pl_eqt",
    "pl_insol",
    "st_teff",
    "st_rad",
    "st_mass",
    "density_proxy",
    "log_period",
    "log_insol",
    "radius_ratio",
    "in_habitable_zone",
]


def add_engineered(df: pd.DataFrame) -> pd.DataFrame:
    """Mantém paridade com src/exoplanet/features.py::add_engineered."""
    out = df.copy()
    out["density_proxy"] = out["pl_bmasse"] / (out["pl_rade"] ** 3)
    out["log_period"] = np.log10(out["pl_orbper"].where(out["pl_orbper"] > 0))
    out["log_insol"] = np.log10(out["pl_insol"].where(out["pl_insol"] > 0))
    out["radius_ratio"] = out["pl_rade"] / out["st_rad"]
    out["in_habitable_zone"] = (
        (out["pl_insol"] >= 0.35) & (out["pl_insol"] <= 1.75)
    ).astype(int)
    return out


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "rf_model.joblib"
METRICS_PATH = PROJECT_ROOT / "reports" / "metrics_table.csv"
FIG_DIR = PROJECT_ROOT / "reports" / "figures"
DATASET_PATH = Path(__file__).resolve().parent / "data" / "dashboard.parquet"

CLASS_PALETTE = {
    "Terrestre": "#2E7D32",
    "Super Terra": "#66BB6A",
    "Mini Netuno": "#42A5F5",
    "Netuniano": "#1565C0",
    "Gigante Gasoso": "#B71C1C",
}

st.set_page_config(
    page_title="Exoplanet Classifier",
    page_icon="🪐",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return pd.read_parquet(DATASET_PATH)


@st.cache_resource(show_spinner=False)
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data(show_spinner=False)
def load_metrics() -> pd.DataFrame:
    return pd.read_csv(METRICS_PATH).set_index("modelo").round(3)


df = load_dataset()
model = load_model()

st.sidebar.title("🪐 Exoplanet Classifier")
page = st.sidebar.radio(
    "Navegação",
    ["Panorama", "Exploração", "Classificador", "Sobre o modelo"],
)
st.sidebar.markdown("---")
st.sidebar.caption(f"Base: {len(df):,} planetas rotulados · PSCompPars")


# ------------------------------------------------------------------ Panorama
if page == "Panorama":
    st.title("Panorama do catálogo")
    st.caption("Visão geral da base PSCompPars rotulada pela regra de raio.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Planetas rotulados", f"{len(df):,}")
    c2.metric("Classes", len(CLASSES))
    c3.metric(
        "Método dominante",
        "Trânsito",
        f"{(df['discoverymethod'] == 'Transit').mean() * 100:.1f}%",
    )
    c4.metric(
        "Anos cobertos", f"{int(df['disc_year'].min())} – {int(df['disc_year'].max())}"
    )

    st.subheader("Distribuição por classe")
    counts = df["label"].value_counts().reindex(CLASSES).reset_index()
    counts.columns = ["classe", "n"]
    fig = px.bar(
        counts,
        x="classe",
        y="n",
        color="classe",
        color_discrete_map=CLASS_PALETTE,
        text="n",
    )
    fig.update_layout(showlegend=False, height=380)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Planetas por método de descoberta")
    m = df["discoverymethod"].value_counts().head(6).reset_index()
    m.columns = ["método", "n"]
    fig2 = px.bar(m, x="método", y="n", text="n")
    fig2.update_layout(height=380)
    st.plotly_chart(fig2, use_container_width=True)


# ------------------------------------------------------------------ Exploração
elif page == "Exploração":
    st.title("Exploração interativa")

    with st.sidebar:
        st.markdown("### Filtros")
        year_min, year_max = int(df["disc_year"].min()), int(df["disc_year"].max())
        year_range = st.slider(
            "Ano de descoberta", year_min, year_max, (year_min, year_max)
        )
        methods = sorted(df["discoverymethod"].dropna().unique().tolist())
        sel_methods = st.multiselect("Método", methods, default=methods)

    mask = df["disc_year"].between(*year_range) & df["discoverymethod"].isin(
        sel_methods
    )
    sub = df[mask]
    st.caption(f"{len(sub):,} planetas após filtros.")

    st.subheader("Vale de Fulton")
    fulton = sub[sub["pl_rade"].between(0.3, 6)]
    fig = px.histogram(
        fulton,
        x="pl_rade",
        nbins=60,
        title="Distribuição de raios (com destaque para o vale ~1.8 R⊕)",
    )
    fig.add_vrect(x0=1.5, x1=2.0, fillcolor="red", opacity=0.15, line_width=0)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Massa × Raio por classe")
    mr = sub.dropna(subset=["pl_bmasse", "pl_rade"]).copy()
    mr = mr[(mr["pl_bmasse"] > 0) & (mr["pl_rade"] > 0)]
    fig2 = px.scatter(
        mr,
        x="pl_bmasse",
        y="pl_rade",
        color="label",
        color_discrete_map=CLASS_PALETTE,
        log_x=True,
        log_y=True,
        opacity=0.65,
        hover_data=["pl_name", "discoverymethod"],
    )
    fig2.update_layout(height=500)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Descobertas ao longo do tempo")
    pivot = sub.groupby(["disc_year", "discoverymethod"]).size().reset_index(name="n")
    fig3 = px.area(pivot, x="disc_year", y="n", color="discoverymethod")
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)


# ------------------------------------------------------------------ Classificador
elif page == "Classificador":
    st.title("Classificador de exoplanetas")
    st.caption(
        "Informe os parâmetros físicos; o modelo devolve a classe e as probabilidades."
    )

    presets = {
        "— manual —": None,
        "Kepler-22 b": {
            "pl_bmasse": 36.0,
            "pl_orbper": 289.9,
            "pl_orbsmax": 0.849,
            "pl_eqt": 262,
            "pl_insol": 1.1,
            "st_teff": 5518,
            "st_rad": 0.98,
            "st_mass": 0.97,
            "pl_rade": 2.38,
        },
        "TRAPPIST-1 e": {
            "pl_bmasse": 0.69,
            "pl_orbper": 6.1,
            "pl_orbsmax": 0.029,
            "pl_eqt": 251,
            "pl_insol": 0.66,
            "st_teff": 2559,
            "st_rad": 0.12,
            "st_mass": 0.09,
            "pl_rade": 0.92,
        },
        "51 Pegasi b": {
            "pl_bmasse": 149.4,
            "pl_orbper": 4.23,
            "pl_orbsmax": 0.053,
            "pl_eqt": 1284,
            "pl_insol": 1340,
            "st_teff": 5793,
            "st_rad": 1.27,
            "st_mass": 1.11,
            "pl_rade": 13.5,
        },
    }
    sel = st.selectbox("Preset", list(presets.keys()))
    d = presets[sel] or {
        "pl_bmasse": 1.0,
        "pl_orbper": 365.0,
        "pl_orbsmax": 1.0,
        "pl_eqt": 255,
        "pl_insol": 1.0,
        "st_teff": 5778,
        "st_rad": 1.0,
        "st_mass": 1.0,
        "pl_rade": 1.0,
    }

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Planeta**")
        pl_bmasse = st.number_input("Massa (M⊕)", 0.01, 10000.0, float(d["pl_bmasse"]))
        pl_orbper = st.number_input(
            "Período orbital (dias)", 0.01, 100000.0, float(d["pl_orbper"])
        )
        pl_orbsmax = st.number_input(
            "Semi-eixo maior (UA)", 0.001, 1000.0, float(d["pl_orbsmax"])
        )
        pl_rade = st.number_input(
            "Raio (R⊕) — usado só p/ engineered", 0.1, 50.0, float(d["pl_rade"])
        )
    with c2:
        st.markdown("**Ambiente estelar**")
        pl_eqt = st.number_input(
            "Temp. equilíbrio (K)", 10.0, 5000.0, float(d["pl_eqt"])
        )
        pl_insol = st.number_input(
            "Insolação (S⊕)", 0.0001, 100000.0, float(d["pl_insol"])
        )
        st_teff = st.number_input(
            "Temp. efetiva estelar (K)", 1000.0, 15000.0, float(d["st_teff"])
        )
        st_rad = st.number_input("Raio estelar (R☉)", 0.05, 20.0, float(d["st_rad"]))
        st_mass = st.number_input("Massa estelar (M☉)", 0.05, 20.0, float(d["st_mass"]))

    one = pd.DataFrame(
        [
            {
                "pl_bmasse": pl_bmasse,
                "pl_orbper": pl_orbper,
                "pl_orbsmax": pl_orbsmax,
                "pl_eqt": pl_eqt,
                "pl_insol": pl_insol,
                "st_teff": st_teff,
                "st_rad": st_rad,
                "st_mass": st_mass,
                "pl_rade": pl_rade,
            }
        ]
    )
    one = add_engineered(one)[FEATURE_COLS]

    if st.button("Classificar", type="primary"):
        pred = model.predict(one)[0]
        proba = model.predict_proba(one)[0]
        classes = model.named_steps["clf"].classes_

        conf = float(proba.max())
        tag = "alta confiança" if conf >= 0.60 else "baixa confiança"
        st.markdown(
            f"### Classe predita: **{pred}**  \nConfiança: **{conf:.1%}** ({tag})"
        )

        prob_df = pd.DataFrame({"classe": classes, "probabilidade": proba}).sort_values(
            "probabilidade", ascending=False
        )
        fig = px.bar(
            prob_df,
            x="classe",
            y="probabilidade",
            color="classe",
            color_discrete_map=CLASS_PALETTE,
            text=prob_df["probabilidade"].map("{:.1%}".format),
        )
        fig.update_layout(showlegend=False, yaxis_tickformat=".0%", height=380)
        st.plotly_chart(fig, use_container_width=True)


# ------------------------------------------------------------------ Sobre o modelo
elif page == "Sobre o modelo":
    st.title("Sobre o modelo")

    st.markdown(
        "- **Algoritmo:** Random Forest (400 árvores, `class_weight=balanced`, `random_state=42`).\n"
        "- **Protocolo:** split 80/20 estratificado + 5-fold CV.\n"
        "- **Features:** 8 físicas + 5 engineered. `pl_rade` fica **fora** das features.\n"
        "- **Rótulo:** 5 classes por faixa de raio planetário."
    )

    st.subheader("Métricas comparativas")
    st.dataframe(load_metrics(), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Matriz de confusão")
        st.image(str(FIG_DIR / "04_confusion_matrix.png"))
    with c2:
        st.subheader("Importância de atributos")
        st.image(str(FIG_DIR / "05_feature_importance.png"))

    st.subheader("Limitações")
    st.markdown(
        "- `density_proxy` e `radius_ratio` ainda usam `pl_rade` → sinal residual.\n"
        "- 74% do catálogo vem de trânsito → viés amostral a favor de planetas quentes e de período curto.\n"
        "- Classe **Netuniano** (4,9%) tem base pequena; métricas por classe são as menos estáveis.\n"
        "- Não substitui análise astrobiológica: uso estrito de triagem."
    )

    st.markdown("---")
    st.caption(
        "Projeto N3 — ESOFT 6NB · [GitHub](https://github.com/) · Model Card em `reports/model_card.md`"
    )
