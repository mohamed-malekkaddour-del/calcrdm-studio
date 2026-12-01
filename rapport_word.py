"""
rapport_word.py — Génération de la note de calcul au format Word (.docx)
"""
import io
from datetime import date
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

INDIGO = RGBColor(0x43, 0x38, 0xCA)
GRIS = RGBColor(0x64, 0x74, 0x8B)


def _ombrer(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _tableau(doc, entetes, lignes, largeurs=None):
    t = doc.add_table(rows=1, cols=len(entetes))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(entetes):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(str(h))
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        r.font.size = Pt(10)
        _ombrer(c, "4338CA")
    for k, ligne in enumerate(lignes):
        cells = t.add_row().cells
        for i, val in enumerate(ligne):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val))
            run.font.size = Pt(10)
            if k % 2 == 1:
                _ombrer(cells[i], "EEF2FF")
    if largeurs:
        for row in t.rows:
            for i, w in enumerate(largeurs):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def _titre(doc, texte, niveau=1):
    h = doc.add_heading(texte, level=niveau)
    for r in h.runs:
        r.font.color.rgb = INDIGO
    return h


def _image(doc, png, largeur_cm=16, legende=None):
    doc.add_picture(io.BytesIO(png), width=Cm(largeur_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if legende:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(legende)
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = GRIS


def generer_note(d):
    """d : dictionnaire contenant toutes les données et résultats (voir app.py)."""
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin = s.bottom_margin = Cm(2)

    # ---------- Page de garde ----------
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("NOTE DE CALCUL — RÉSISTANCE DES MATÉRIAUX")
    r.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = INDIGO
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Poutre droite en flexion simple — CalcRDM Studio")
    r.font.size = Pt(12)
    r.font.color.rgb = GRIS

    _tableau(doc, ["Rubrique", "Valeur"], [
        ["Projet", d["projet"]],
        ["Élément étudié", d["element"]],
        ["Rédacteur", d["auteur"]],
        ["Date", date.today().strftime("%d/%m/%Y")],
    ], [5, 11])

    # ---------- 1. Hypothèses ----------
    _titre(doc, "1. Hypothèses et conventions")
    for t in [
        "Poutre droite, matériau homogène, élastique linéaire (loi de Hooke), petites déformations.",
        "Théorie d'Euler-Bernoulli (sections planes restant planes et perpendiculaires à la fibre moyenne).",
        "Charges ponctuelles et réparties positives vers le bas ; couples positifs dans le sens anti-horaire.",
        "Réactions verticales positives vers le haut ; moment positif = fibres inférieures tendues.",
        "Résolution par la méthode des déplacements (éléments finis poutre), efforts internes par la statique.",
    ]:
        doc.add_paragraph(t, style="List Bullet")

    # ---------- 2. Matériau et section ----------
    _titre(doc, "2. Matériau et section")
    s = d["section"]
    _tableau(doc, ["Caractéristique", "Valeur"], [
        ["Matériau", d["materiau"]],
        ["Module d'Young E", f"{d['E']:.1f} GPa"],
        ["Limite d'élasticité / résistance f", f"{d['fy']:.1f} MPa"],
        ["Forme de section", d["forme"]],
        ["Dimensions", d["dims"]],
        ["Aire A", f"{s['A']/100:.2f} cm²"],
        ["Inertie I_x", f"{s['Ix']/1e4:.1f} cm⁴"],
        ["Inertie I_y", f"{s['Iy']/1e4:.1f} cm⁴"],
        ["Distance fibre extrême v", f"{s['v']:.1f} mm"],
        ["Module élastique W_el,x = I_x / v", f"{s['Wel']/1e3:.2f} cm³"],
        ["Rayons de giration i_x / i_y", f"{s['ix']/10:.2f} / {s['iy']/10:.2f} cm"],
        ["Rigidité de flexion EI", f"{d['EI']:.1f} kN·m²"],
    ], [8, 8])
    _image(doc, d["png_section"], 7, "Figure 1 — Section droite")

    # ---------- 3. Modèle ----------
    _titre(doc, "3. Modélisation de la poutre")
    doc.add_paragraph(f"Portée totale : L = {d['L']} m.")
    _titre(doc, "3.1 Appuis", 2)
    _tableau(doc, ["N°", "Position x (m)", "Type", "Inconnues de liaison"],
             [[i + 1, f"{x:g}", t, {"Appui simple": "R_y", "Articulation": "R_x, R_y",
                                    "Encastrement": "R_x, R_y, M"}[t]] for i, (x, t) in enumerate(d["appuis"])])
    r_, h_ = d["r"], d["h"]
    etat = "isostatique" if h_ == 0 else (f"hyperstatique de degré {h_}" if h_ > 0 else "hypostatique horizontalement (stable sous charges verticales)")
    doc.add_paragraph(f"Nombre d'inconnues de liaison r = {r_} ; équations de la statique : 3 ; "
                      f"degré d'hyperstaticité h = r − 3 = {h_} → structure {etat}.")

    _titre(doc, "3.2 Chargement", 2)
    if d["ponctuelles"]:
        doc.add_paragraph("Charges ponctuelles :")
        _tableau(doc, ["N°", "Position x (m)", "P (kN)"],
                 [[i + 1, f"{x:g}", f"{P:g}"] for i, (x, P) in enumerate(d["ponctuelles"])])
    if d["reparties"]:
        doc.add_paragraph("Charges réparties :")
        _tableau(doc, ["N°", "x début (m)", "x fin (m)", "q début (kN/m)", "q fin (kN/m)", "Résultante (kN)"],
                 [[i + 1, f"{a:g}", f"{b:g}", f"{q1:g}", f"{q2:g}", f"{(q1+q2)/2*(b-a):.2f}"]
                  for i, (a, b, q1, q2) in enumerate(d["reparties"])])
    if d["couples"]:
        doc.add_paragraph("Couples (moments concentrés) :")
        _tableau(doc, ["N°", "Position x (m)", "C (kN·m)", "Sens"],
                 [[i + 1, f"{x:g}", f"{abs(C):g}", "anti-horaire" if C >= 0 else "horaire"]
                  for i, (x, C) in enumerate(d["couples"])])
    _image(doc, d["png_schema"], 16.5, "Figure 2 — Schéma mécanique, chargement et réactions")

    # ---------- 4. Résultats ----------
    _titre(doc, "4. Résultats")
    _titre(doc, "4.1 Réactions d'appui", 2)
    _tableau(doc, ["Appui", "x (m)", "Type", "R_y (kN)", "M (kN·m)"],
             [[i + 1, f"{rc['x']:g}", rc["type"], f"{rc['R']:.3f}",
               f"{rc['M']:.3f}" if rc["type"] == "Encastrement" else "—"]
              for i, rc in enumerate(d["reactions"])])
    doc.add_paragraph(f"Vérification de l'équilibre vertical : ΣF = {d['residu']:.2e} kN ≈ 0 ✔")

    _titre(doc, "4.2 Valeurs extrêmes", 2)
    e = d["ext"]
    _tableau(doc, ["Grandeur", "Valeur", "Position x (m)"], [
        ["Effort tranchant max |V|", f"{abs(e['V_max']):.2f} kN", f"{e['x_Vmax']:.2f}"],
        ["Moment max positif M⁺", f"{e['M_pos']:.2f} kN·m", "—"],
        ["Moment max négatif M⁻", f"{e['M_neg']:.2f} kN·m", "—"],
        ["Moment max |M|", f"{abs(e['M_max']):.2f} kN·m", f"{e['x_Mmax']:.2f}"],
        ["Flèche max |v|", f"{abs(e['f_max']):.2f} mm", f"{e['x_fmax']:.2f}"],
    ], [7, 5, 4])
    _image(doc, d["png_diag"], 16.5, "Figure 3 — Diagrammes V(x), M(x) et déformée")

    # ---------- 5. Vérifications ----------
    _titre(doc, "5. Vérifications")
    v = d["verifs"]
    _tableau(doc, ["Vérification", "Formule", "Valeur", "Limite", "Taux", "Statut"], [
        ["Contrainte normale", "σ = |M|max · v / I", f"{v['sigma']:.1f} MPa", f"{v['f_adm']:.1f} MPa",
         f"{v['taux_sigma']*100:.0f} %", "OK" if v["taux_sigma"] <= 1 else "NON"],
        ["Cisaillement moyen", "τ = |V|max / A", f"{v['tau']:.1f} MPa", f"{v['tau_adm']:.1f} MPa",
         f"{v['taux_tau']*100:.0f} %", "OK" if v["taux_tau"] <= 1 else "NON"],
        ["Flèche", f"|v|max ≤ L/{v['ratio']}", f"{v['f']:.2f} mm", f"{v['f_lim']:.2f} mm",
         f"{v['taux_f']*100:.0f} %", "OK" if v["taux_f"] <= 1 else "NON"],
    ])
    doc.add_paragraph(f"Coefficient de sécurité appliqué à la limite d'élasticité : γ = {v['gamma']:g} "
                      f"(f_adm = f / γ ; τ_adm = f_adm / √3).")

    conclusion = "VÉRIFIÉE" if all(v[k] <= 1 for k in ("taux_sigma", "taux_tau", "taux_f")) else "NON VÉRIFIÉE"
    p = doc.add_paragraph()
    r = p.add_run(f"Conclusion : la poutre est {conclusion} vis-à-vis des critères ci-dessus.")
    r.bold = True
    r.font.color.rgb = RGBColor(0x0F, 0x76, 0x6E) if conclusion == "VÉRIFIÉE" else RGBColor(0xE1, 0x1D, 0x48)

    p = doc.add_paragraph()
    r = p.add_run("Note générée par CalcRDM Studio. Les résultats sont issus des équations classiques de la RDM ; "
                  "vérifier les hypothèses de charges, de liaisons et les coefficients réglementaires "
                  "(Eurocodes) avant toute utilisation en projet.")
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = GRIS

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
