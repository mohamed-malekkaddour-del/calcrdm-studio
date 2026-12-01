# 🏗️ CalcRDM Studio

Application web 100 % Python (Streamlit) pour le calcul des poutres :
appuis simples / articulations / encastrements, charges ponctuelles, réparties (uniformes ou trapézoïdales)
et couples, structures isostatiques **et hyperstatiques**, diagrammes V / M / déformée,
vérifications et **note de calcul Word**.

Contact : mohamed-malek.kaddour@enis.tn

---

## 📁 Contenu du dossier

| Fichier | Rôle |
|---|---|
| `app.py` | Interface du site (page Calcul + page Contact) |
| `rdm_core.py` | Moteur de calcul (sections, réactions, V, M, flèche) |
| `graphiques.py` | Schéma de la poutre, diagrammes, schéma de section |
| `rapport_word.py` | Génération de la note de calcul `.docx` |
| `requirements.txt` | Bibliothèques à installer |
| `.streamlit/config.toml` | Couleurs du thème |

⚠️ Le dossier `.streamlit` commence par un point : il peut être caché sur votre ordinateur. Il n'est pas
obligatoire (le site marche sans), mais il faut l'envoyer sur GitHub si vous voulez garder exactement le thème.

---

## 💻 1. Tester sur votre ordinateur

```bash
pip install -r requirements.txt
streamlit run app.py
```
Le site s'ouvre sur http://localhost:8501

---

## 🌍 2. Mettre le site en ligne GRATUITEMENT (Streamlit Community Cloud)

Vous obtiendrez un lien du type `https://calcrdm.streamlit.app` à envoyer à vos camarades.

### Étape A — Mettre le code sur GitHub
1. Créez un compte gratuit sur **https://github.com** (si vous n'en avez pas).
2. Cliquez sur **New repository** (bouton vert « New »).
   - Nom : `calcrdm-studio`
   - Cochez **Public**
   - Cliquez **Create repository**.
3. Sur la page du dépôt, cliquez **uploading an existing file** (ou *Add file → Upload files*).
4. Glissez-déposez **tous les fichiers** du dossier (`app.py`, `rdm_core.py`, `graphiques.py`,
   `rapport_word.py`, `requirements.txt`, `README.md`) puis cliquez **Commit changes**.
5. (Optionnel, pour le thème) *Add file → Create new file*, tapez comme nom `.streamlit/config.toml`
   et collez le contenu du fichier `config.toml`, puis **Commit**.

### Étape B — Déployer sur Streamlit
1. Allez sur **https://share.streamlit.io** et cliquez **Continue with GitHub** (autorisez l'accès).
2. Cliquez **Create app** → **Deploy a public app from GitHub**.
3. Remplissez :
   - **Repository** : `votre-pseudo/calcrdm-studio`
   - **Branch** : `main`
   - **Main file path** : `app.py`
   - **App URL** : choisissez un nom court, ex. `calcrdm-enis`
4. Cliquez **Deploy** et attendez 2 à 3 minutes (installation des bibliothèques).
5. C'est en ligne ✅ — copiez le lien et envoyez-le à vos camarades.

### Bon à savoir
- **Mise à jour** : modifiez un fichier sur GitHub → le site se met à jour tout seul en ~1 minute.
- **Mise en veille** : une application gratuite non visitée pendant quelques jours se met en veille ;
  le premier visiteur clique sur « Yes, get this app back up » et elle redémarre en ~30 s.
- Chaque visiteur a sa propre session : les calculs d'un camarade n'affectent pas ceux des autres.

---

## 🧮 Méthode de calcul

- Poutre d'Euler-Bernoulli résolue par la **méthode des déplacements** (éléments finis, ~400 éléments) :
  réactions et flèches exactes, isostatique comme hyperstatique.
- V(x) et M(x) recalculés par **la statique** (coupure à gauche) à partir des réactions → diagrammes exacts.
- Conventions : P, q > 0 vers le bas ; C > 0 anti-horaire ; M > 0 = fibres inférieures tendues
  (diagramme de M tracé côté fibres tendues).
- Validé sur les cas de cours : bi-appuyée (5qL⁴/384EI), console (PL³/3EI), bi-encastrée (−qL²/12),
  encastrée-appuyée (3qL/8), poutre continue 2 travées (1,25 qL sur l'appui central), charge triangulaire.
