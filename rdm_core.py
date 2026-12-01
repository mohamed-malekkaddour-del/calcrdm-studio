"""
rdm_core.py — Moteur de calcul RDM (sans interface)
====================================================
Poutre droite chargée transversalement, appuis quelconques
(appui simple, articulation, encastrement), isostatique ou hyperstatique.

Méthode : éléments finis poutre d'Euler-Bernoulli (2 ddl par nœud : v, θ)
  -> réactions exactes, flèches exactes aux nœuds.
Efforts internes V(x), M(x) : recalculés par la statique (coupure à gauche)
  -> diagrammes exacts, sauts nets au droit des charges.

Unités : x en m, forces en kN, moments en kN·m, charges réparties en kN/m,
         EI en kN·m², flèches renvoyées en mm.
Conventions de saisie :
  - charge ponctuelle P > 0 : vers le bas
  - charge répartie q > 0  : vers le bas
  - couple C > 0           : sens anti-horaire (trigonométrique)
Conventions de résultats :
  - réaction verticale > 0 : vers le haut ; moment d'encastrement > 0 : anti-horaire
  - V(x) = somme des forces verticales (vers le haut) à gauche de la coupure
  - M(x) > 0 : fibres inférieures tendues
"""
from dataclasses import dataclass, field
import numpy as np

TYPES_APPUIS = ["Appui simple", "Articulation", "Encastrement"]
# Inconnues de liaison dans le plan (pour le degré d'hyperstaticité)
INCONNUES = {"Appui simple": 1, "Articulation": 2, "Encastrement": 3}


# =============================================================================
# SECTIONS
# =============================================================================
def proprietes_section(forme, p):
    """Renvoie A (mm²), Ix, Iy (mm⁴), v (mm, distance fibre extrême)."""
    if forme == "Rectangulaire pleine":
        b, h = p["b"], p["h"]
        A, Ix, Iy, v = b * h, b * h**3 / 12, h * b**3 / 12, h / 2
    elif forme == "Circulaire pleine":
        d = p["d"]
        A = np.pi * d**2 / 4
        Ix = Iy = np.pi * d**4 / 64
        v = d / 2
    elif forme == "Tube circulaire":
        D, t = p["D"], p["t"]
        di = D - 2 * t
        A = np.pi * (D**2 - di**2) / 4
        Ix = Iy = np.pi * (D**4 - di**4) / 64
        v = D / 2
    elif forme == "Tube rectangulaire":
        b, h, t = p["b"], p["h"], p["t"]
        bi, hi = b - 2 * t, h - 2 * t
        A = b * h - bi * hi
        Ix = (b * h**3 - bi * hi**3) / 12
        Iy = (h * b**3 - hi * bi**3) / 12
        v = h / 2
    elif forme == "Profilé en I (soudé)":
        b, h, tf, tw = p["b"], p["h"], p["tf"], p["tw"]
        hw = h - 2 * tf
        A = 2 * b * tf + hw * tw
        Ix = b * h**3 / 12 - (b - tw) * hw**3 / 12
        Iy = 2 * tf * b**3 / 12 + hw * tw**3 / 12
        v = h / 2
    elif forme == "Profilé en T":
        b, h, tf, tw = p["b"], p["h"], p["tf"], p["tw"]
        hw = h - tf
        A1, A2 = b * tf, hw * tw
        A = A1 + A2
        y1, y2 = h - tf / 2, hw / 2            # centres depuis la base
        yg = (A1 * y1 + A2 * y2) / A
        Ix = b * tf**3 / 12 + A1 * (y1 - yg) ** 2 + tw * hw**3 / 12 + A2 * (y2 - yg) ** 2
        Iy = tf * b**3 / 12 + hw * tw**3 / 12
        v = max(yg, h - yg)
    else:  # Saisie manuelle
        A, Ix, Iy, v = p["A"], p["Ix"], p["Iy"], p["v"]
    Wel = Ix / v
    ix, iy = np.sqrt(Ix / A), np.sqrt(Iy / A)
    return dict(A=A, Ix=Ix, Iy=Iy, v=v, Wel=Wel, ix=ix, iy=iy)


# =============================================================================
# MODÈLE DE POUTRE
# =============================================================================
@dataclass
class Poutre:
    L: float
    EI: float                                         # kN·m²
    appuis: list = field(default_factory=list)        # [(x, type)]
    ponctuelles: list = field(default_factory=list)   # [(x, P)]
    reparties: list = field(default_factory=list)     # [(x1, x2, q1, q2)]
    couples: list = field(default_factory=list)       # [(x, C)]


class ErreurStructure(Exception):
    pass


def _poutre_k(l, EI):
    return EI / l**3 * np.array([
        [12, 6 * l, -12, 6 * l],
        [6 * l, 4 * l**2, -6 * l, 2 * l**2],
        [-12, -6 * l, 12, -6 * l],
        [6 * l, 2 * l**2, -6 * l, 4 * l**2],
    ])


def _q_en(x, x1, x2, q1, q2):
    """Intensité d'une charge trapézoïdale en x (supposé dans [x1, x2])."""
    return q1 + (q2 - q1) * (x - x1) / (x2 - x1)


def degre_hyperstaticite(appuis):
    r = sum(INCONNUES[t] for _, t in appuis)
    return r, r - 3


def resoudre(pt: Poutre, n_elem=400):
    L, EI = pt.L, pt.EI
    if not pt.appuis:
        raise ErreurStructure("Aucun appui : la poutre n'est pas tenue.")

    # --- Nœuds : maillage fin + points particuliers ---------------------------
    cles = {0.0, L}
    cles |= {x for x, _ in pt.appuis} | {x for x, _ in pt.ponctuelles} | {x for x, _ in pt.couples}
    for x1, x2, *_ in pt.reparties:
        cles |= {x1, x2}
    xs = np.unique(np.round(np.concatenate([np.linspace(0, L, n_elem + 1), list(cles)]), 9))
    nn = len(xs)
    ndof = 2 * nn

    def noeud(x):
        return int(np.argmin(np.abs(xs - x)))

    K = np.zeros((ndof, ndof))
    F = np.zeros(ndof)
    for e in range(nn - 1):
        l = xs[e + 1] - xs[e]
        d = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(d, d)] += _poutre_k(l, EI)
        # Charges réparties -> forces nodales équivalentes (vers le haut = +)
        xm = 0.5 * (xs[e] + xs[e + 1])
        for x1, x2, q1, q2 in pt.reparties:
            if x1 <= xm <= x2:
                w1 = -_q_en(xs[e], x1, x2, q1, q2)
                w2 = -_q_en(xs[e + 1], x1, x2, q1, q2)
                F[d] += [l * (7 * w1 + 3 * w2) / 20, l**2 * (3 * w1 + 2 * w2) / 60,
                         l * (3 * w1 + 7 * w2) / 20, -l**2 * (2 * w1 + 3 * w2) / 60]
    for x, P in pt.ponctuelles:
        F[2 * noeud(x)] += -P
    for x, C in pt.couples:
        F[2 * noeud(x) + 1] += C

    bloques = set()
    for x, t in pt.appuis:
        n = noeud(x)
        bloques.add(2 * n)
        if t == "Encastrement":
            bloques.add(2 * n + 1)
    bloques = sorted(bloques)
    libres = [i for i in range(ndof) if i not in bloques]

    Kff = K[np.ix_(libres, libres)]
    # Poutre continue sans rotule interne : stable si encastrement ou ≥ 2 appuis distincts
    n_appuis = len({noeud(x) for x, _ in pt.appuis})
    if not (any(t == "Encastrement" for _, t in pt.appuis) or n_appuis >= 2):
        raise ErreurStructure(
            "Structure hypostatique (mécanisme) : les appuis ne suffisent pas à empêcher "
            "le mouvement vertical ou la rotation de la poutre. Ajoutez ou changez un appui."
        )
    u = np.zeros(ndof)
    u[libres] = np.linalg.solve(Kff, F[libres])
    Rall = K @ u - F

    # --- Réactions regroupées par appui ---------------------------------------
    reactions = []
    for x, t in sorted(pt.appuis):
        n = noeud(x)
        Ry = Rall[2 * n]
        Mr = Rall[2 * n + 1] if t == "Encastrement" else 0.0
        reactions.append(dict(x=float(xs[n]), type=t, R=float(Ry), M=float(Mr)))

    # --- Efforts internes par la statique ------------------------------------
    eps = 1e-9 * max(L, 1)
    pts_saut = sorted(cles)
    xg = np.concatenate([np.linspace(0, L, 1500), pts_saut, np.array(pts_saut) + eps])
    xg = np.unique(np.clip(xg, 0, L))
    V = np.zeros_like(xg)
    M = np.zeros_like(xg)

    forces = [(r["x"], r["R"]) for r in reactions] + [(x, -P) for x, P in pt.ponctuelles]
    for xi, Fi in forces:
        m = xg > xi
        V[m] += Fi
        M[m] += Fi * (xg[m] - xi)
    couples_ext = [(x, C) for x, C in pt.couples] + [(r["x"], r["M"]) for r in reactions]
    for xi, Ci in couples_ext:
        M[xg > xi] -= Ci
    for x1, x2, q1, q2 in pt.reparties:
        beta = (q2 - q1) / (x2 - x1)
        alpha = q1 - beta * x1                      # q(s) = alpha + beta·s (vers le bas)
        c = np.clip(xg, x1, x2)
        a = x1
        W = alpha * (c - a) + beta * (c**2 - a**2) / 2
        Mw = (alpha * xg * (c - a) - alpha * (c**2 - a**2) / 2
              + beta * xg * (c**2 - a**2) / 2 - beta * (c**3 - a**3) / 3)
        V -= W
        M -= Mw
    # Dernier point : tout est inclus (fermeture du diagramme)
    xg = np.append(xg, L)
    V = np.append(V, _fermeture_V(pt, reactions))
    M = np.append(M, _fermeture_M(pt, reactions))

    fleche_mm = u[0::2] * 1000          # + vers le haut
    rot_mrad = u[1::2] * 1000

    i_vmax = int(np.argmax(np.abs(V)))
    i_mmax = int(np.argmax(np.abs(M)))
    i_fmax = int(np.argmax(np.abs(fleche_mm)))
    ext = dict(
        V_max=float(V[i_vmax]), x_Vmax=float(xg[i_vmax]),
        M_max=float(M[i_mmax]), x_Mmax=float(xg[i_mmax]),
        M_pos=float(M.max()), M_neg=float(M.min()),
        f_max=float(fleche_mm[i_fmax]), x_fmax=float(xs[i_fmax]),
    )
    r, h = degre_hyperstaticite(pt.appuis)
    # Vérification d'équilibre global
    somme_F = sum(rc["R"] for rc in reactions) - sum(P for _, P in pt.ponctuelles) \
        - sum((q1 + q2) / 2 * (x2 - x1) for x1, x2, q1, q2 in pt.reparties)
    return dict(
        x=xg, V=V, M=M, xn=xs, fleche=fleche_mm, rotation=rot_mrad,
        reactions=reactions, ext=ext, r=r, h=h, residu=float(somme_F),
        retenue_horizontale=any(t != "Appui simple" for _, t in pt.appuis),
    )


def _fermeture_V(pt, reactions):
    tot = sum(rc["R"] for rc in reactions) - sum(P for _, P in pt.ponctuelles)
    tot -= sum((q1 + q2) / 2 * (x2 - x1) for x1, x2, q1, q2 in pt.reparties)
    return tot  # ≈ 0 par équilibre


def _fermeture_M(pt, reactions):
    L = pt.L
    m = sum(rc["R"] * (L - rc["x"]) - rc["M"] for rc in reactions)
    m -= sum(P * (L - x) for x, P in pt.ponctuelles)
    m -= sum(C for _, C in pt.couples)
    for x1, x2, q1, q2 in pt.reparties:
        l = x2 - x1
        # ∫ q(s)(L-s) ds, q linéaire de q1 à q2
        m -= q1 * l * (L - x1 - l / 3) / 2 + q2 * l * (L - x1 - 2 * l / 3) / 2
    return m  # ≈ 0 par équilibre
