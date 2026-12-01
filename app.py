"""
CalcRDM Studio — Application Streamlit (100 % Python)
=====================================================
Lancer en local :   streamlit run app.py
"""
import hashlib
import urllib.parse

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from rdm_core import Poutre, resoudre, proprietes_section, ErreurStructure, TYPES_APPUIS
from graphiques import schema_poutre, diagrammes, schema_section, fig_en_png
from rapport_word import generer_note

EMAIL_CONTACT = "mohamed-malek.kaddour@enis.tn"

# =============================================================================
# CONFIGURATION & THÈME
# =============================================================================
st.set_page_config(page_title="CalcRDM Studio", layout="wide", page_icon="🏗️",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%); }
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"],
header[data-testid="stHeader"] { display: none; }
.block-container { max-width: 1180px; padding-top: 1.2rem; padding-bottom: 4rem; }
html { scroll-behavior: smooth; }

/* BARRE DE NAVIGATION */
.brand { font-weight: 800; font-size: 20px; color: #1e1b4b; padding-top: 6px; }
.brand span { background: linear-gradient(135deg,#6366f1,#8b5cf6); -webkit-background-clip: text;
    -webkit-text-fill-color: transparent; }
[data-testid="stPageLink-NavLink"], [data-testid="stPageLink"] a {
    background: #fff; border: 1px solid #e0e7ff; border-radius: 12px; padding: 6px 14px;
    box-shadow: 0 4px 14px -8px rgba(67,56,202,.45); justify-content: center; }
[data-testid="stPageLink-NavLink"]:hover { background: #eef2ff; }

/* HERO */
.hero { background: radial-gradient(circle at 15% 20%, #6366f1 0%, #4338ca 35%, #0f172a 100%);
    border-radius: 28px; padding: 56px 56px; color: #fff; margin: 14px 0 34px 0;
    box-shadow: 0 25px 60px -20px rgba(67,56,202,.55); position: relative; overflow: hidden; }
.hero::after { content: ""; position: absolute; right: -80px; top: -80px; width: 340px; height: 340px;
    border-radius: 50%; background: rgba(255,255,255,.07); }
.hero .tag { display: inline-block; padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 600;
    background: rgba(255,255,255,.14); letter-spacing: .04em; margin-bottom: 18px; }
.hero h1 { font-size: 50px; font-weight: 800; margin: 0 0 12px 0; line-height: 1.05; color: #fff; }
.hero p { font-size: 18px; opacity: .85; max-width: 720px; margin: 0; }
.hero .chips { margin-top: 26px; display: flex; flex-wrap: wrap; gap: 10px; }
.hero .chips a, .hero .chips span { background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.2);
    padding: 7px 14px; border-radius: 12px; font-size: 14px; font-weight: 500;
    color: #fff !important; text-decoration: none !important; transition: background .2s, transform .2s; }
.hero .chips a:hover { background: rgba(255,255,255,.28); transform: translateY(-2px); }
.sec-anchor { scroll-margin-top: 24px; }

/* SECTIONS */
.sec-head { display: flex; align-items: center; gap: 18px; margin: 64px 0 6px 0; }
.sec-num { width: 54px; height: 54px; border-radius: 16px; display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 22px; color: #fff; flex-shrink: 0;
    background: linear-gradient(135deg, #6366f1, #8b5cf6); box-shadow: 0 10px 22px -8px rgba(99,102,241,.7); }
.sec-title { font-size: 30px; font-weight: 800; color: #0f172a; margin: 0; line-height: 1.15; }
.sec-sub { color: #64748b; font-size: 16px; margin: 0 0 22px 72px; }
.divider { height: 1px; background: linear-gradient(90deg, transparent, #c7d2fe, transparent); margin: 52px 0 0 0; }

/* CARTES */
.card-title { font-size: 12px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #6366f1; margin-bottom: 10px; }
div[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-radius: 20px !important;
    border: 1px solid #e2e8f0 !important; box-shadow: 0 8px 28px -14px rgba(15,23,42,.18); }
div[data-testid="stMetric"] { background: linear-gradient(135deg, #f8fafc, #eef2ff); border: 1px solid #e0e7ff;
    padding: 14px 18px; border-radius: 16px; }
div[data-testid="stMetricLabel"] p { font-size: 13px; color: #64748b; font-weight: 600; }
div[data-testid="stMetricValue"] { font-size: 22px; font-weight: 700; color: #1e1b4b; }
.hint { font-size: 13px; color: #64748b; background: #f8fafc; border: 1px dashed #c7d2fe; border-radius: 12px;
    padding: 10px 14px; margin: 4px 0 12px 0; }

/* BOUTONS */
.stNumberInput input, .stTextInput input, .stSelectbox div[data-baseweb="select"] > div { border-radius: 12px !important; }
.stDownloadButton button, .stButton button[kind="primary"], .stLinkButton a {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important; color: #fff !important; border: 0 !important;
    padding: 12px 26px !important; border-radius: 14px !important; font-weight: 700 !important;
    box-shadow: 0 12px 24px -10px rgba(99,102,241,.7); }
.stDownloadButton button:hover, .stButton button[kind="primary"]:hover, .stLinkButton a:hover { transform: translateY(-2px); }

/* CONTACT */
.contact-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 20px; padding: 26px 28px;
    box-shadow: 0 8px 28px -14px rgba(15,23,42,.18); }
.contact-card h3 { margin: 0 0 6px 0; color: #0f172a; }
.contact-card a { color: #4338ca; font-weight: 700; text-decoration: none; }
.footer { text-align: center; color: #94a3b8; font-size: 14px; margin-top: 70px; }
</style>
""", unsafe_allow_html=True)


def section(num, title, sub):
    st.markdown(
        f'<div class="divider"></div><div id="sec-{num}" class="sec-anchor sec-head"><div class="sec-num">{num}</div>'
        f'<h2 class="sec-title">{title}</h2></div><p class="sec-sub">{sub}</p>', unsafe_allow_html=True)


def card_title(text):
    st.markdown(f'<div class="card-title">{text}</div>', unsafe_allow_html=True)


def montrer(fig):
    st.pyplot(fig)
    plt.close(fig)


def footer():
    st.markdown('<div class="footer">CalcRDM Studio · Python · Streamlit — '
                f'un problème ? <a href="mailto:{EMAIL_CONTACT}">{EMAIL_CONTACT}</a></div>',
                unsafe_allow_html=True)


# =============================================================================
# DONNÉES PAR DÉFAUT / EXEMPLES
# =============================================================================
COL_X, COL_TYPE, COL_P = "Position x (m)", "Type d'appui", "P (kN) ↓"
COL_X1, COL_X2, COL_Q1, COL_Q2 = "x début (m)", "x fin (m)", "q début (kN/m) ↓", "q fin (kN/m) ↓"
COL_C = "C (kN·m) ↺"

EXEMPLES = {
    "Poutre bi-appuyée (q + P)": dict(
        L=6.0, appuis=[(0.0, "Articulation"), (6.0, "Appui simple")],
        ponct=[(3.0, 20.0)], rep=[(0.0, 6.0, 10.0, 10.0)], couples=[]),
    "Console (encastrée – libre)": dict(
        L=3.0, appuis=[(0.0, "Encastrement")],
        ponct=[(3.0, 15.0)], rep=[(0.0, 3.0, 5.0, 5.0)], couples=[]),
    "Encastrée – appuyée": dict(
        L=6.0, appuis=[(0.0, "Encastrement"), (6.0, "Appui simple")],
        ponct=[], rep=[(0.0, 6.0, 12.0, 12.0)], couples=[]),
    "Poutre continue 2 travées": dict(
        L=10.0, appuis=[(0.0, "Articulation"), (5.0, "Appui simple"), (10.0, "Appui simple")],
        ponct=[(7.5, 25.0)], rep=[(0.0, 10.0, 8.0, 8.0)], couples=[]),
    "Bi-encastrée + couple": dict(
        L=8.0, appuis=[(0.0, "Encastrement"), (8.0, "Encastrement")],
        ponct=[(2.0, 30.0)], rep=[(4.0, 8.0, 0.0, 15.0)], couples=[(5.0, 20.0)]),
    "Poutre vide (je saisis tout)": dict(
        L=5.0, appuis=[(0.0, "Articulation"), (5.0, "Appui simple")], ponct=[], rep=[], couples=[]),
}

MATERIAUX = {   # E (GPa), f (MPa)
    "Acier S235": (210.0, 235.0), "Acier S275": (210.0, 275.0), "Acier S355": (210.0, 355.0),
    "Béton C25/30": (31.0, 25.0), "Bois C24": (11.0, 24.0), "Aluminium 6061": (70.0, 240.0),
    "Personnalisé": (200.0, 250.0),
}

FORMES = ["Profilé en I (soudé)", "Rectangulaire pleine", "Circulaire pleine", "Tube circulaire",
          "Tube rectangulaire", "Profilé en T", "Saisie manuelle (A, I, v)"]


def _df(rows, cols):
    if rows:
        return pd.DataFrame(rows, columns=cols)
    return pd.DataFrame({c: pd.Series(dtype="float") for c in cols})


def _lignes_valides(df, cols):
    """Supprime les lignes incomplètes du tableau édité."""
    if df is None or len(df) == 0:
        return []
    d = df[cols].dropna()
    return [tuple(r) for r in d.itertuples(index=False)]


# =============================================================================
# PAGE 1 — CALCUL
# =============================================================================
def page_calcul():
    st.markdown("""
<div class="hero">
  <div class="tag">RÉSISTANCE DES MATÉRIAUX · POUTRES</div>
  <h1>🏗️ CalcRDM Studio</h1>
  <p>Placez vos appuis (simple, articulation, encastrement), ajoutez autant de charges ponctuelles,
  réparties ou de couples que vous voulez : réactions, diagrammes V / M, flèche et vérifications
  se recalculent en direct. Exportez ensuite la note de calcul en Word.</p>
  <div class="chips">
    <a href="#sec-1" target="_self">① Section & matériau</a>
    <a href="#sec-2" target="_self">② Appuis & charges</a>
    <a href="#sec-3" target="_self">③ Diagrammes</a>
    <a href="#sec-4" target="_self">④ Vérifications</a>
    <a href="#sec-5" target="_self">⑤ Formulaire</a>
    <a href="#sec-6" target="_self">⑥ Note Word</a>
  </div>
</div>""", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # 1. SECTION & MATÉRIAU
    # -------------------------------------------------------------------------
    section(1, "Section & matériau", "Choisissez la forme de la section et le matériau : I, W et EI alimentent tout le calcul.")
    c1, c2, c3 = st.columns([1, 1, 1.1], gap="large")
    with c1:
        with st.container(border=True):
            card_title("Matériau")
            mat = st.selectbox("Matériau", list(MATERIAUX.keys()), key="mat")
            E0, f0 = MATERIAUX[mat]
            m1, m2 = st.columns(2)
            E_GPa = m1.number_input("E (GPa)", value=E0, min_value=0.1, step=1.0, key=f"E_{mat}")
            fy = m2.number_input("f (MPa)", value=f0, min_value=0.1, step=5.0, key=f"f_{mat}",
                                 help="Limite d'élasticité (acier, alu) ou résistance caractéristique (béton, bois).")
            card_title("Section")
            forme = st.selectbox("Forme de la section", FORMES, key="forme")
            p = {}
            if forme == "Rectangulaire pleine":
                p["b"] = st.number_input("Largeur b (mm)", value=200.0, step=10.0, min_value=1.0, key="b_r")
                p["h"] = st.number_input("Hauteur h (mm)", value=400.0, step=10.0, min_value=1.0, key="h_r")
                dims = f"b = {p['b']:g} mm ; h = {p['h']:g} mm"
            elif forme == "Circulaire pleine":
                p["d"] = st.number_input("Diamètre d (mm)", value=150.0, step=10.0, min_value=1.0, key="d_c")
                dims = f"d = {p['d']:g} mm"
            elif forme == "Tube circulaire":
                p["D"] = st.number_input("Diamètre extérieur D (mm)", value=168.3, step=10.0, min_value=2.0, key="D_t")
                p["t"] = st.number_input("Épaisseur t (mm)", value=8.0, step=1.0, min_value=0.5,
                                         max_value=p["D"] / 2 - 0.1, key="t_t")
                dims = f"D = {p['D']:g} mm ; t = {p['t']:g} mm"
            elif forme == "Tube rectangulaire":
                p["b"] = st.number_input("Largeur b (mm)", value=120.0, step=10.0, min_value=2.0, key="b_tr")
                p["h"] = st.number_input("Hauteur h (mm)", value=200.0, step=10.0, min_value=2.0, key="h_tr")
                p["t"] = st.number_input("Épaisseur t (mm)", value=8.0, step=1.0, min_value=0.5,
                                         max_value=min(p["b"], p["h"]) / 2 - 0.1, key="t_tr")
                dims = f"b = {p['b']:g} ; h = {p['h']:g} ; t = {p['t']:g} mm"
            elif forme in ("Profilé en I (soudé)", "Profilé en T"):
                k = "I" if forme.startswith("Profilé en I") else "T"
                p["b"] = st.number_input("Largeur semelle b (mm)", value=150.0, step=10.0, min_value=1.0, key=f"b_{k}")
                p["h"] = st.number_input("Hauteur totale h (mm)", value=300.0, step=10.0, min_value=2.0, key=f"h_{k}")
                p["tf"] = st.number_input("Épaisseur semelle t_f (mm)", value=12.0, step=1.0, min_value=0.5,
                                          max_value=p["h"] / 2 - 0.1, key=f"tf_{k}")
                p["tw"] = st.number_input("Épaisseur âme t_w (mm)", value=8.0, step=1.0, min_value=0.5,
                                          max_value=p["b"], key=f"tw_{k}")
                dims = f"b = {p['b']:g} ; h = {p['h']:g} ; t_f = {p['tf']:g} ; t_w = {p['tw']:g} mm"
            else:
                p["A"] = st.number_input("Aire A (cm²)", value=53.8, min_value=0.01, key="A_m") * 100
                p["Ix"] = st.number_input("Inertie I_x (cm⁴)", value=8356.0, min_value=0.01, key="Ix_m") * 1e4
                p["Iy"] = st.number_input("Inertie I_y (cm⁴)", value=604.0, min_value=0.01, key="Iy_m") * 1e4
                p["v"] = st.number_input("Distance fibre extrême v (mm)", value=135.0, min_value=0.1, key="v_m")
                dims = "Caractéristiques saisies (ex. IPE 270 par défaut)"

    sec = proprietes_section(forme, p)
    EI = E_GPa * sec["Ix"] * 1e-6          # kN·m²  (E GPa × I mm⁴)

    with c2:
        with st.container(border=True):
            card_title("Caractéristiques")
            st.metric("Aire A", f"{sec['A']/100:,.2f} cm²")
            st.metric("Inertie I_x (flexion)", f"{sec['Ix']/1e4:,.1f} cm⁴")
            st.metric("Inertie I_y", f"{sec['Iy']/1e4:,.1f} cm⁴")
            st.metric("Module W_el,x", f"{sec['Wel']/1e3:,.2f} cm³")
            st.metric("Rigidité EI", f"{EI:,.0f} kN·m²")
    with c3:
        with st.container(border=True):
            card_title("Schéma de la section")
            fig_sec = schema_section(forme, p)
            png_section = fig_en_png(fig_sec)
            montrer(fig_sec)

    # -------------------------------------------------------------------------
    # 2. APPUIS & CHARGES
    # -------------------------------------------------------------------------
    section(2, "Appuis & charges", "Ajoutez, modifiez ou supprimez des lignes dans les tableaux : le calcul suit instantanément.")

    ex_nom = st.selectbox("📂 Partir d'un exemple", list(EXEMPLES.keys()), key="exemple",
                          help="Changer d'exemple réinitialise les tableaux ci-dessous.")
    ex = EXEMPLES[ex_nom]
    kx = hashlib.md5(ex_nom.encode()).hexdigest()[:6]     # clé unique par exemple

    st.markdown('<div class="hint">💡 <b>Mode d\'emploi :</b> cliquez dans une cellule pour modifier une valeur, '
                'sur <b>＋</b> en bas d\'un tableau pour ajouter une ligne, cochez une ligne puis 🗑️ pour la supprimer. '
                'Conventions : <b>P, q &gt; 0 vers le bas</b> ; <b>C &gt; 0 anti-horaire ↺</b> (C &lt; 0 = horaire ↻).</div>',
                unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1.5], gap="large")
    with c1:
        with st.container(border=True):
            card_title("Géométrie & appuis")
            L = st.number_input("Longueur de la poutre L (m)", value=ex["L"], min_value=0.1, step=0.5, key=f"L_{kx}")
            df_app = st.data_editor(
                _df(ex["appuis"], [COL_X, COL_TYPE]), num_rows="dynamic", key=f"ed_app_{kx}",
                column_config={
                    COL_X: st.column_config.NumberColumn(COL_X, min_value=0.0, step=0.1, format="%.2f", required=True),
                    COL_TYPE: st.column_config.SelectboxColumn(COL_TYPE, options=TYPES_APPUIS, required=True,
                                                               default="Appui simple"),
                })
            st.caption("Appui simple (rouleau) : 1 inconnue · Articulation : 2 · Encastrement : 3")

    with c2:
        with st.container(border=True):
            card_title("Chargement")
            t1, t2, t3 = st.tabs(["⬇️ Charges ponctuelles", "〰️ Charges réparties", "↺ Couples (moments)"])
            with t1:
                df_p = st.data_editor(
                    _df(ex["ponct"], [COL_X, COL_P]), num_rows="dynamic", key=f"ed_p_{kx}",
                    column_config={
                        COL_X: st.column_config.NumberColumn(COL_X, min_value=0.0, step=0.1, format="%.2f"),
                        COL_P: st.column_config.NumberColumn(COL_P, step=1.0, format="%.2f"),
                    })
            with t2:
                df_q = st.data_editor(
                    _df(ex["rep"], [COL_X1, COL_X2, COL_Q1, COL_Q2]), num_rows="dynamic", key=f"ed_q_{kx}",
                    column_config={
                        COL_X1: st.column_config.NumberColumn(COL_X1, min_value=0.0, step=0.1, format="%.2f"),
                        COL_X2: st.column_config.NumberColumn(COL_X2, min_value=0.0, step=0.1, format="%.2f"),
                        COL_Q1: st.column_config.NumberColumn(COL_Q1, step=1.0, format="%.2f"),
                        COL_Q2: st.column_config.NumberColumn(COL_Q2, step=1.0, format="%.2f"),
                    })
                st.caption("q début = q fin → charge uniforme ; valeurs différentes → charge trapézoïdale / triangulaire.")
            with t3:
                df_c = st.data_editor(
                    _df(ex["couples"], [COL_X, COL_C]), num_rows="dynamic", key=f"ed_c_{kx}",
                    column_config={
                        COL_X: st.column_config.NumberColumn(COL_X, min_value=0.0, step=0.1, format="%.2f"),
                        COL_C: st.column_config.NumberColumn(COL_C, step=1.0, format="%.2f"),
                    })

    # --- Lecture & validation des tableaux -----------------------------------
    alertes = []
    appuis = []
    for x, t in _lignes_valides(df_app, [COL_X, COL_TYPE]):
        if 0 <= x <= L + 1e-9:
            appuis.append((float(min(x, L)), str(t)))
        else:
            alertes.append(f"Appui à x = {x} m ignoré (hors de la poutre).")
    pos = [x for x, _ in appuis]
    if len(pos) != len(set(np.round(pos, 6))):
        alertes.append("Deux appuis sont au même endroit : ils sont combinés.")
    ponct = []
    for x, P in _lignes_valides(df_p, [COL_X, COL_P]):
        (ponct.append((float(x), float(P))) if 0 <= x <= L + 1e-9
         else alertes.append(f"Charge ponctuelle à x = {x} m ignorée (hors de la poutre)."))
    rep = []
    for x1, x2, q1, q2 in _lignes_valides(df_q, [COL_X1, COL_X2, COL_Q1, COL_Q2]):
        x1, x2 = float(max(0, x1)), float(min(L, x2))
        if x2 - x1 > 1e-9:
            rep.append((x1, x2, float(q1), float(q2)))
        else:
            alertes.append("Une charge répartie a été ignorée (il faut 0 ≤ x début < x fin ≤ L).")
    couples = []
    for x, C in _lignes_valides(df_c, [COL_X, COL_C]):
        (couples.append((float(x), float(C))) if 0 <= x <= L + 1e-9
         else alertes.append(f"Couple à x = {x} m ignoré (hors de la poutre)."))
    for a in alertes:
        st.warning("⚠️ " + a)

    # --- Résolution -----------------------------------------------------------
    try:
        res = resoudre(Poutre(L, EI, appuis, ponct, rep, couples))
    except ErreurStructure as e:
        with st.container(border=True):
            card_title("Schéma mécanique")
            montrer(schema_poutre(L, appuis, ponct, rep, couples))
        st.error(f"⛔ {e}")
        st.info("Exemples de structures stables : articulation + appui simple ; un encastrement seul (console) ; "
                "plusieurs appuis simples.")
        footer()
        return

    with st.container(border=True):
        card_title("Schéma mécanique & réactions")
        fig_s = schema_poutre(L, appuis, ponct, rep, couples, res["reactions"])
        png_schema = fig_en_png(fig_s)
        montrer(fig_s)
        h = res["h"]
        if h > 0:
            st.markdown(f"🔗 Structure **hyperstatique de degré {h}** (r = {res['r']} inconnues, 3 équations) — "
                        "résolue par la méthode des déplacements.")
        elif h == 0:
            st.markdown(f"✅ Structure **isostatique** (r = {res['r']} inconnues = 3 équations).")
        else:
            st.markdown(f"ℹ️ r = {res['r']} inconnues < 3 : aucune retenue horizontale. Stable sous charges "
                        "verticales seules (c'est le cas ici), mais il faudrait une articulation ou un encastrement en réalité.")

    # Tableau des réactions
    cols = st.columns(min(len(res["reactions"]), 4))
    for i, rc in enumerate(res["reactions"]):
        with cols[i % len(cols)]:
            lab = f"Appui {i+1} · {rc['type']} (x = {rc['x']:g} m)"
            st.metric(lab, f"R = {rc['R']:.2f} kN",
                      f"M = {rc['M']:.2f} kN·m" if rc["type"] == "Encastrement" else None, delta_color="off")

    # -------------------------------------------------------------------------
    # 3. DIAGRAMMES
    # -------------------------------------------------------------------------
    section(3, "Diagrammes", "Effort tranchant, moment fléchissant (côté fibres tendues) et déformée.")
    e = res["ext"]
    with st.container(border=True):
        card_title("Diagrammes")
        fig_d = diagrammes(res, appuis)
        png_diag = fig_en_png(fig_d)
        montrer(fig_d)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("|V| max", f"{abs(e['V_max']):.2f} kN", f"x = {e['x_Vmax']:.2f} m", delta_color="off")
    k2.metric("M⁺ max (travée)", f"{e['M_pos']:.2f} kN·m")
    k3.metric("M⁻ max (appui)", f"{e['M_neg']:.2f} kN·m")
    k4.metric("|v| max", f"{abs(e['f_max']):.2f} mm", f"x = {e['x_fmax']:.2f} m", delta_color="off")

    with st.expander("🔎 Valeur en un point précis"):
        xq = st.slider("Position x (m)", 0.0, float(L), float(L) / 2, step=float(L) / 200, key=f"xq_{kx}")
        i = int(np.argmin(np.abs(res["x"] - xq)))
        j = int(np.argmin(np.abs(res["xn"] - xq)))
        a1, a2, a3 = st.columns(3)
        a1.metric("V(x)", f"{res['V'][i]:.2f} kN")
        a2.metric("M(x)", f"{res['M'][i]:.2f} kN·m")
        a3.metric("v(x)", f"{res['fleche'][j]:.2f} mm")

    # -------------------------------------------------------------------------
    # 4. VÉRIFICATIONS
    # -------------------------------------------------------------------------
    section(4, "Vérifications", "Contrainte normale de flexion, cisaillement moyen et flèche admissible.")
    c1, c2 = st.columns([1, 1.6], gap="large")
    with c1:
        with st.container(border=True):
            card_title("Critères")
            gamma = st.number_input("Coefficient de sécurité γ", value=1.0, min_value=1.0, step=0.05, key="gamma")
            ratio = st.selectbox("Flèche limite L / …", [150, 200, 250, 300, 400, 500], index=3, key="ratio")
    f_adm = fy / gamma
    tau_adm = f_adm / np.sqrt(3)
    sigma = abs(e["M_max"]) * 1e6 * sec["v"] / sec["Ix"]
    tau = abs(e["V_max"]) * 1e3 / sec["A"]
    f_lim = L * 1000 / ratio
    verifs = dict(sigma=sigma, f_adm=f_adm, taux_sigma=sigma / f_adm, tau=tau, tau_adm=tau_adm,
                  taux_tau=tau / tau_adm, f=abs(e["f_max"]), f_lim=f_lim, taux_f=abs(e["f_max"]) / f_lim,
                  ratio=ratio, gamma=gamma)
    with c2:
        with st.container(border=True):
            card_title("Résultats")
            for nom, val, lim, taux, u in [
                ("Contrainte normale σ = M·v / I", sigma, f_adm, verifs["taux_sigma"], "MPa"),
                ("Cisaillement moyen τ = V / A", tau, tau_adm, verifs["taux_tau"], "MPa"),
                (f"Flèche |v| ≤ L/{ratio}", verifs["f"], f_lim, verifs["taux_f"], "mm"),
            ]:
                ok = taux <= 1
                st.markdown(f"**{nom}** : {val:.2f} {u} / {lim:.2f} {u} → "
                            f"{'✅' if ok else '❌'} **{taux*100:.0f} %**")
                st.progress(min(taux, 1.0))
    if all(verifs[k] <= 1 for k in ("taux_sigma", "taux_tau", "taux_f")):
        st.success("✅ Toutes les vérifications sont satisfaites.")
    else:
        st.error("⚠️ Au moins une vérification n'est pas satisfaite : augmentez la section ou réduisez les charges.")

    # -------------------------------------------------------------------------
    # 5. FORMULAIRE
    # -------------------------------------------------------------------------
    section(5, "Formulaire & mémo RDM", "Les relations essentielles, sous la main.")
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        with st.container(border=True):
            card_title("Équilibre & contraintes")
            st.latex(r"\dfrac{dV}{dx} = -q(x), \quad \dfrac{dM}{dx} = V")
            st.latex(r"\sigma = \dfrac{M\,v}{I}, \quad \tau_{moy} = \dfrac{V}{A}")
            st.latex(r"EI\,\dfrac{d^2v}{dx^2} = M(x)")
    with c2:
        with st.container(border=True):
            card_title("Flèches remarquables")
            st.caption("Bi-appuyée, charge répartie q")
            st.latex(r"f = \dfrac{5\,q\,L^4}{384\,E\,I}")
            st.caption("Bi-appuyée, charge P au centre")
            st.latex(r"f = \dfrac{P\,L^3}{48\,E\,I}")
            st.caption("Console, P en extrémité")
            st.latex(r"f = \dfrac{P\,L^3}{3\,E\,I}")
    with c3:
        with st.container(border=True):
            card_title("Hyperstaticité & moments")
            st.latex(r"h = r - 3")
            st.caption("Bi-encastrée, q : appuis / travée")
            st.latex(r"M = -\dfrac{qL^2}{12}\;/\;+\dfrac{qL^2}{24}")
            st.caption("Encastrée – appuyée, q")
            st.latex(r"M_{enc} = -\dfrac{qL^2}{8}")

    # -------------------------------------------------------------------------
    # 6. NOTE DE CALCUL WORD
    # -------------------------------------------------------------------------
    section(6, "Note de calcul Word", "Tous les calculs et les figures ci-dessus dans un fichier .docx prêt à rendre.")
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        projet = c1.text_input("Nom du projet", "TP RDM — Poutre", key="projet")
        element = c2.text_input("Élément étudié", "Poutre P1", key="element")
        auteur = c3.text_input("Rédacteur", "Étudiant ingénieur", key="auteur")

        donnees = dict(
            projet=projet, element=element, auteur=auteur, materiau=mat, E=E_GPa, fy=fy, forme=forme,
            dims=dims, section=sec, EI=EI, L=L, appuis=sorted(appuis), ponctuelles=ponct, reparties=rep,
            couples=couples, reactions=res["reactions"], r=res["r"], h=res["h"], residu=res["residu"],
            ext=e, verifs=verifs, png_section=png_section, png_schema=png_schema, png_diag=png_diag,
        )
        signature = hashlib.md5(repr([projet, element, auteur, mat, E_GPa, fy, forme, dims, L, appuis,
                                      ponct, rep, couples, gamma, ratio]).encode()).hexdigest()

        if st.button("⚙️ Générer la note de calcul Word", type="primary"):
            with st.spinner("Rédaction de la note…"):
                st.session_state["docx"] = (signature, generer_note(donnees))
        doc = st.session_state.get("docx")
        if doc and doc[0] == signature:
            nom = "Note_de_calcul_" + "".join(ch if ch.isalnum() else "_" for ch in projet) + ".docx"
            st.download_button("📄 Télécharger la note (.docx)", data=doc[1], file_name=nom,
                               mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
            st.caption("Contenu : hypothèses, matériau & section, appuis, charges, schéma, réactions, "
                       "valeurs extrêmes, diagrammes, vérifications et conclusion.")
        elif doc:
            st.info("Les données ont changé depuis la dernière génération : cliquez à nouveau sur « Générer ».")

    footer()


# =============================================================================
# PAGE 2 — CONTACT
# =============================================================================
def page_contact():
    st.markdown(f"""
<div class="hero">
  <div class="tag">AIDE & SUPPORT</div>
  <h1>✉️ Me contacter</h1>
  <p>Un résultat bizarre, un bug, une idée d'amélioration ? Écrivez-moi : je réponds dès que possible.</p>
  <div class="chips"><a href="mailto:{EMAIL_CONTACT}">📧 {EMAIL_CONTACT}</a></div>
</div>""", unsafe_allow_html=True)

    c1, c2 = st.columns([1.5, 1], gap="large")
    with c1:
        with st.container(border=True):
            card_title("Formulaire de contact")
            nom = st.text_input("Votre nom", key="ct_nom")
            mail = st.text_input("Votre e-mail (pour la réponse)", key="ct_mail")
            sujet = st.selectbox("Sujet", ["🐞 Signaler un problème / bug", "❓ Question sur un calcul",
                                           "💡 Suggestion d'amélioration", "📝 Autre"], key="ct_sujet")
            msg = st.text_area("Votre message", height=180, key="ct_msg",
                               placeholder="Décrivez le problème : exemple choisi, appuis, charges, ce que vous "
                                           "attendiez et ce que l'application affiche…")
            pret = bool(nom.strip() and msg.strip())
            corps = f"Nom : {nom}\nE-mail : {mail}\n\n{msg}\n\n— Envoyé depuis CalcRDM Studio"
            sujet_txt = "[CalcRDM] " + sujet.split(" ", 1)[1]
            url = (f"mailto:{EMAIL_CONTACT}?subject={urllib.parse.quote(sujet_txt)}"
                   f"&body={urllib.parse.quote(corps)}")
            if pret:
                st.link_button("📨 Envoyer le message", url)
                st.caption("Le bouton ouvre votre messagerie (Gmail, Outlook, mobile…) avec le message déjà rempli : "
                           "il ne reste qu'à cliquer sur Envoyer.")
            else:
                st.button("📨 Envoyer le message", disabled=True, key="ct_off")
                st.caption("Renseignez au moins votre nom et votre message.")
    with c2:
        st.markdown(f"""
<div class="contact-card">
  <h3>📧 E-mail direct</h3>
  <p><a href="mailto:{EMAIL_CONTACT}">{EMAIL_CONTACT}</a></p>
  <p style="color:#64748b;font-size:14px">Si le bouton ne fonctionne pas sur votre appareil,
  copiez l'adresse ci-dessous et écrivez-moi depuis votre messagerie.</p>
</div>""", unsafe_allow_html=True)
        st.code(EMAIL_CONTACT, language=None)
        st.markdown("""
<div class="contact-card" style="margin-top:14px">
  <h3>🧭 Pour une réponse rapide</h3>
  <ul style="color:#475569;font-size:14px;padding-left:18px;margin:6px 0 0 0">
    <li>Indiquez l'exemple ou les données saisies (L, appuis, charges).</li>
    <li>Joignez une capture d'écran ou la note Word générée.</li>
    <li>Précisez le résultat que vous attendiez (cours, TD…).</li>
  </ul>
</div>""", unsafe_allow_html=True)
    footer()


# =============================================================================
# NAVIGATION
# =============================================================================
p_calc = st.Page(page_calcul, title="Calcul", icon="🏗️", url_path="calcul", default=True)
p_cont = st.Page(page_contact, title="Contact", icon="✉️", url_path="contact")
pg = st.navigation([p_calc, p_cont], position="hidden")

n1, _, n2, n3 = st.columns([3, 3, 1, 1])
n1.markdown('<div class="brand">🏗️ <span>CalcRDM Studio</span></div>', unsafe_allow_html=True)
n2.page_link(p_calc, label="Calcul", icon="🏗️")
n3.page_link(p_cont, label="Contact", icon="✉️")

pg.run()
