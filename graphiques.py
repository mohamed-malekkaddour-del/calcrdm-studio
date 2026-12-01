"""
graphiques.py — Figures matplotlib : schéma de la poutre, diagrammes, section.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch

INDIGO, TEAL, AMBER, ROSE, SLATE, VIOLET = "#6366f1", "#14b8a6", "#f59e0b", "#f43f5e", "#0f172a", "#8b5cf6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#cbd5e1", "axes.labelcolor": "#334155", "xtick.color": "#64748b",
    "ytick.color": "#64748b", "grid.color": "#e2e8f0", "grid.linewidth": 0.8,
    "axes.titleweight": "bold", "axes.titlecolor": SLATE, "figure.facecolor": "white",
})


def _fmt(v, d=2):
    return f"{v:.{d}f}".rstrip("0").rstrip(".") if abs(v - round(v)) > 1e-9 else f"{v:.0f}"


# =============================================================================
# SCHÉMA DE LA POUTRE
# =============================================================================
def schema_poutre(L, appuis, ponctuelles, reparties, couples, reactions=None):
    fig, ax = plt.subplots(figsize=(10, 3.4))
    w = 0.025 * L          # demi-largeur des symboles (m)
    hs = 0.42              # hauteur des symboles (unités y)

    # Poutre
    ax.plot([0, L], [0, 0], color=SLATE, lw=5, solid_capstyle="butt", zorder=5)

    # Charges réparties
    qmax = max([max(abs(q1), abs(q2)) for *_, q1, q2 in reparties] + [1e-9])
    for x1, x2, q1, q2 in reparties:
        h1, h2 = 0.18 + 0.75 * abs(q1) / qmax, 0.18 + 0.75 * abs(q2) / qmax
        ax.add_patch(Polygon([(x1, 0.12), (x2, 0.12), (x2, h2), (x1, h1)], closed=True,
                             facecolor=INDIGO, alpha=0.13, edgecolor=INDIGO, lw=1.4, zorder=3))
        n = max(3, int(9 * (x2 - x1) / L) + 2)
        for xi in np.linspace(x1, x2, n):
            hi = h1 + (h2 - h1) * (xi - x1) / (x2 - x1)
            qi = q1 + (q2 - q1) * (xi - x1) / (x2 - x1)
            if abs(qi) < 1e-9:
                continue
            a, b = (hi, 0.12) if qi > 0 else (0.12, hi)
            ax.annotate("", xy=(xi, b), xytext=(xi, a),
                        arrowprops=dict(arrowstyle="-|>", color=INDIGO, lw=1.1, mutation_scale=9), zorder=4)
        lab = f"q = {_fmt(q1)} kN/m" if abs(q1 - q2) < 1e-9 else f"q : {_fmt(q1)} → {_fmt(q2)} kN/m"
        # Position de l'étiquette : éviter les flèches de charges ponctuelles / couples
        obstacles = [x for x, _ in ponctuelles] + [x for x, _ in couples]
        candidats = [x1 + (x2 - x1) * f for f in (0.5, 0.25, 0.75, 0.12, 0.88)]
        xl = max(candidats, key=lambda c: min([abs(c - o) for o in obstacles] + [L]))
        hl = h1 + (h2 - h1) * (xl - x1) / (x2 - x1)
        ax.text(xl, hl + 0.06, lab, ha="center", va="bottom", fontsize=8.5, color=INDIGO, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85), zorder=8)

    # Charges ponctuelles
    for x, P in ponctuelles:
        if P >= 0:
            ax.annotate("", xy=(x, 0.06), xytext=(x, 1.35),
                        arrowprops=dict(arrowstyle="-|>", color=ROSE, lw=2.4, mutation_scale=16), zorder=6)
            ax.text(x, 1.4, f"P = {_fmt(P)} kN", ha="center", va="bottom", fontsize=9, color=ROSE, fontweight="bold")
        else:
            ax.annotate("", xy=(x, 1.35), xytext=(x, 0.06),
                        arrowprops=dict(arrowstyle="-|>", color=ROSE, lw=2.4, mutation_scale=16), zorder=6)
            ax.text(x, 1.4, f"P = {_fmt(-P)} kN ↑", ha="center", va="bottom", fontsize=9, color=ROSE, fontweight="bold")

    # Couples
    for x, C in couples:
        rad = 0.75 if C >= 0 else -0.75
        ax.add_patch(FancyArrowPatch((x, -0.38), (x, 0.38), connectionstyle=f"arc3,rad={rad}",
                                     arrowstyle="-|>", mutation_scale=15, color=AMBER, lw=2.2, zorder=7))
        sens = "↺" if C >= 0 else "↻"
        ax.text(x, 0.55, f"C = {_fmt(abs(C))} kN·m {sens}", ha="center", va="bottom", fontsize=9,
                color="#b45309", fontweight="bold")

    # Appuis
    for x, t in appuis:
        if t == "Encastrement":
            if x <= 1e-9 or x >= L - 1e-9:
                sgn = -1 if x <= 1e-9 else 1
                xw = x + sgn * 0.004 * L
                ax.plot([xw, xw], [-0.55, 0.55], color=SLATE, lw=3, zorder=6)
                for yy in np.linspace(-0.5, 0.5, 8):
                    ax.plot([xw, xw + sgn * 0.022 * L], [yy, yy - 0.12], color=SLATE, lw=1)
            else:
                ax.add_patch(Rectangle((x - w, -0.4), 2 * w, 0.8, facecolor="#cbd5e1", edgecolor=SLATE,
                                       lw=2, hatch="///", zorder=4))
        else:
            ax.add_patch(Polygon([(x, -0.03), (x - w, -hs), (x + w, -hs)], closed=True,
                                 facecolor="#e0e7ff", edgecolor=SLATE, lw=1.8, zorder=6))
            yb = -hs
            if t == "Appui simple":
                for dx in (-w * 0.5, w * 0.5):
                    ax.plot([x + dx], [-hs - 0.075], "o", ms=6, mfc="white", mec=SLATE, mew=1.3, zorder=6)
                yb = -hs - 0.15
            ax.plot([x - 1.4 * w, x + 1.4 * w], [yb, yb], color=SLATE, lw=1.8)
            for xx in np.linspace(x - 1.3 * w, x + 1.1 * w, 6):
                ax.plot([xx, xx + 0.3 * w], [yb - 0.1, yb], color=SLATE, lw=0.9)

    # Réactions
    if reactions:
        for rc in reactions:
            txt = f"R = {rc['R']:.2f} kN"
            if rc["type"] == "Encastrement":
                txt += f"\nM = {rc['M']:.2f} kN·m"
            ax.text(rc["x"], -0.95, txt, ha="center", va="top", fontsize=8.5, color="#0f766e", fontweight="bold")

    # Cotation
    ax.annotate("", xy=(0, -1.75), xytext=(L, -1.75), arrowprops=dict(arrowstyle="<->", color="#64748b", lw=1))
    ax.text(L / 2, -1.7, f"L = {_fmt(L)} m", ha="center", va="bottom", fontsize=9, color="#475569")

    ax.set_xlim(-0.08 * L, 1.08 * L)
    ax.set_ylim(-1.95, 1.9)
    ax.axis("off")
    fig.tight_layout()
    return fig


# =============================================================================
# DIAGRAMMES
# =============================================================================
def _annoter(ax, x, y, txt, color):
    ax.plot([x], [y], "o", color=color, ms=6, zorder=6)
    ax.annotate(txt, (x, y), textcoords="offset points", xytext=(6, 6), fontsize=8.5,
                color=color, fontweight="bold")


def diagrammes(res, appuis):
    x, V, M = res["x"], res["V"], res["M"]
    xn, f = res["xn"], res["fleche"]
    e = res["ext"]
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(10, 8.6), sharex=True)
    for ax in (a1, a2, a3):
        for xa, _ in appuis:
            ax.axvline(xa, color="#94a3b8", lw=0.8, ls=":")
        ax.axhline(0, color=SLATE, lw=1)
        ax.grid(True)

    a1.plot(x, V, color=INDIGO, lw=2.2)
    a1.fill_between(x, V, color=INDIGO, alpha=.14)
    a1.set_ylabel("V (kN)")
    a1.set_title("Effort tranchant V(x)", loc="left")
    _annoter(a1, e["x_Vmax"], e["V_max"], f"{e['V_max']:.2f} kN", INDIGO)

    a2.plot(x, M, color=ROSE, lw=2.2)
    a2.fill_between(x, M, color=ROSE, alpha=.14)
    a2.invert_yaxis()
    a2.set_ylabel("M (kN·m)")
    a2.set_title("Moment fléchissant M(x)  (tracé côté fibres tendues)", loc="left")
    i_p, i_n = int(np.argmax(M)), int(np.argmin(M))
    if M[i_p] > 1e-6:
        _annoter(a2, x[i_p], M[i_p], f"{M[i_p]:.2f} kN·m", ROSE)
    if M[i_n] < -1e-6:
        _annoter(a2, x[i_n], M[i_n], f"{M[i_n]:.2f} kN·m", ROSE)

    a3.plot(xn, f, color=TEAL, lw=2.2)
    a3.fill_between(xn, f, color=TEAL, alpha=.14)
    a3.set_ylabel("v (mm)")
    a3.set_xlabel("Position x (m)")
    a3.set_title("Déformée v(x)", loc="left")
    _annoter(a3, e["x_fmax"], e["f_max"], f"{e['f_max']:.2f} mm", "#0f766e")
    fig.tight_layout()
    return fig


# =============================================================================
# SECTION
# =============================================================================
def schema_section(forme, p):
    fig, ax = plt.subplots(figsize=(4, 4))
    kw = dict(facecolor="#c7d2fe", edgecolor=INDIGO, lw=2.2)
    if forme == "Rectangulaire pleine":
        b, h = p["b"], p["h"]
        ax.add_patch(Rectangle((-b / 2, -h / 2), b, h, **kw)); lim = max(b, h) * 0.75
    elif forme == "Circulaire pleine":
        ax.add_patch(Circle((0, 0), p["d"] / 2, **kw)); lim = p["d"] * 0.75
    elif forme == "Tube circulaire":
        D, t = p["D"], p["t"]
        ax.add_patch(Circle((0, 0), D / 2, **kw))
        ax.add_patch(Circle((0, 0), D / 2 - t, facecolor="white", edgecolor=INDIGO, lw=2.2)); lim = D * 0.75
    elif forme == "Tube rectangulaire":
        b, h, t = p["b"], p["h"], p["t"]
        ax.add_patch(Rectangle((-b / 2, -h / 2), b, h, **kw))
        ax.add_patch(Rectangle((-b / 2 + t, -h / 2 + t), b - 2 * t, h - 2 * t, facecolor="white",
                               edgecolor=INDIGO, lw=2.2)); lim = max(b, h) * 0.75
    elif forme == "Profilé en I (soudé)":
        b, h, tf, tw = p["b"], p["h"], p["tf"], p["tw"]
        pts = [(-b/2, h/2), (b/2, h/2), (b/2, h/2-tf), (tw/2, h/2-tf), (tw/2, -h/2+tf), (b/2, -h/2+tf),
               (b/2, -h/2), (-b/2, -h/2), (-b/2, -h/2+tf), (-tw/2, -h/2+tf), (-tw/2, h/2-tf), (-b/2, h/2-tf)]
        ax.add_patch(Polygon(pts, closed=True, **kw)); lim = max(b, h) * 0.75
    elif forme == "Profilé en T":
        b, h, tf, tw = p["b"], p["h"], p["tf"], p["tw"]
        hw = h - tf
        A1, A2 = b * tf, hw * tw
        yg = (A1 * (h - tf / 2) + A2 * hw / 2) / (A1 + A2)
        y0 = -yg  # base
        pts = [(-tw/2, y0), (tw/2, y0), (tw/2, y0+hw), (b/2, y0+hw), (b/2, y0+h), (-b/2, y0+h),
               (-b/2, y0+hw), (-tw/2, y0+hw)]
        ax.add_patch(Polygon(pts, closed=True, **kw)); lim = max(b, h) * 0.8
    else:
        ax.text(0, 0, "Section définie\npar ses\ncaractéristiques", ha="center", va="center",
                fontsize=12, color=INDIGO, fontweight="bold")
        lim = 1
    ax.axhline(0, color=ROSE, ls="--", lw=1.3, label="Axe x (G)")
    ax.axvline(0, color=TEAL, ls="--", lw=1.3, label="Axe y")
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
    ax.grid(True); ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_xlabel("mm", fontsize=8)
    fig.tight_layout()
    return fig


def fig_en_png(fig, dpi=170):
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    buf.seek(0)
    return buf.getvalue()
