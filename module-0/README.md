# Module 0 — Outillage : mise, requirements.txt & uv

Avant d'écrire la moindre ligne d'IA, on installe un environnement de travail **propre et reproductible**. Ce module pose les fondations : gérer les versions d'outils avec **mise**, comprendre l'approche classique **venv + requirements.txt**, puis adopter **uv** — l'outil moderne utilisé dans tout le reste du cours.

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Installer et utiliser **mise** (mise-en-place) pour gérer les versions de Python et des outils par projet
- [ ] Créer un environnement virtuel classique (`venv`) et gérer les dépendances avec `pip` + `requirements.txt`
- [ ] Expliquer les limites de `requirements.txt` (versions non figées, pas de lockfile, pas de résolution)
- [ ] Initialiser et gérer un projet avec **uv** : `uv init`, `uv add`, `uv sync`, `uv run`
- [ ] Lire un `pyproject.toml` et un `uv.lock`
- [ ] Initialiser le dépôt git du projet avec un `.gitignore` correct
- [ ] Créer un projet **Google AI Studio** (free tier) et obtenir une clé API Gemini gratuite

## 📖 Contenu

### 1. mise : une seule version d'outil par projet

Le problème : votre machine a un Python système, un collègue en a un autre, la prod un troisième. **mise** fixe la version *par projet* via un fichier versionné.

```bash
# Installation
curl https://mise.run | sh
# puis suivre les instructions pour activer mise dans votre shell (~/.zshrc)

# Dans le dossier du projet
mise use python@3.12     # crée/complète le fichier mise.toml
python --version         # → Python 3.12.x, uniquement dans ce dossier
```

```toml
# mise.toml — versionné dans git : toute l'équipe a les mêmes outils
[tools]
python = "3.12"
uv = "latest"
```

Quiconque clone le projet fait `mise install` et obtient exactement le même outillage.

### 2. L'approche classique : venv + pip + requirements.txt

Vous la rencontrerez dans 90% des projets existants — il faut la connaître :

```bash
python -m venv .venv             # créer l'environnement virtuel
source .venv/bin/activate        # l'activer (le prompt change)
pip install requests             # installer un paquet
pip freeze > requirements.txt    # figer l'état installé
deactivate                       # sortir de l'environnement
```

Pour reproduire l'environnement ailleurs :

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Limites** (c'est important de les comprendre) :

- `requirements.txt` mélange vos dépendances directes et leurs sous-dépendances
- Pas de vraie résolution de conflits ni de lockfile multi-plateforme
- Activation manuelle du venv, oublis fréquents
- Lent sur les gros projets

### 3. uv : l'outil moderne (utilisé dans tout le cours)

**uv** remplace `venv` + `pip` + `pip-tools` en un seul binaire, ~10-100× plus rapide, avec un vrai lockfile.

```bash
# Initialiser le projet du cours
uv init rag-course --python 3.12
cd rag-course

uv add requests              # ajoute au pyproject.toml + installe + met à jour uv.lock
uv add --dev pytest          # dépendance de développement
uv remove requests           # retire proprement
uv sync                      # reconstruit .venv exactement depuis uv.lock
uv run python main.py        # exécute DANS l'environnement, sans activation manuelle
```

Les trois fichiers à comprendre :

| Fichier | Rôle | Versionné dans git ? |
|---------|------|----------------------|
| `pyproject.toml` | Vos dépendances **directes** et la config du projet | ✅ Oui |
| `uv.lock` | **Toutes** les versions exactes résolues (reproductibilité) | ✅ Oui |
| `.venv/` | L'environnement installé (régénérable avec `uv sync`) | ❌ Non |

> Besoin d'un `requirements.txt` pour un outil legacy (Docker, CI ancienne) ?
> `uv export --format requirements-txt > requirements.txt`

**Confort : la complétion TAB pour uv.** Ajoutez à votre `~/.zshrc` puis rechargez le shell (`exec zsh`) :

```zsh
eval "$(uv generate-shell-completion zsh)"
```

`uv ru<TAB>` complète désormais les sous-commandes et options. (Pour bash : `uv generate-shell-completion bash` dans `~/.bashrc`.)

### 4. Initialiser le dépôt du projet

```bash
git init
```

```gitignore
# .gitignore
.venv/
__pycache__/
*.pyc
.env
chroma_db/
```

⚠️ Le `.env` (qui contiendra vos clés API dès le module 1) ne doit **jamais** être commité.

### 5. Une clé API LLM gratuite avec Google AI Studio

Pour suivre le cours sans carte bancaire, le **free tier de Google AI Studio** donne accès aux modèles Gemini gratuitement (avec des limites de requêtes/minute suffisantes pour apprendre).

1. Aller sur **https://aistudio.google.com** et se connecter avec un compte Google
2. Cliquer sur **« Get API key »** (menu de gauche)
3. **« Create API key »** → choisir **« Create API key in new project »** — cela crée automatiquement un projet Google Cloud en free tier, sans facturation à configurer
4. Copier la clé (`AIza...`) et la mettre dans le `.env` du projet :

```
GOOGLE_API_KEY=AIza...
```

5. Tester la clé dans AI Studio même : le playground permet de discuter avec Gemini et de voir le code équivalent (bouton **« Get code »**)

> ⚠️ Cette clé est un secret au même titre qu'un mot de passe : uniquement dans le `.env`, jamais dans le code ni dans git. Vous pouvez la révoquer/régénérer à tout moment depuis AI Studio.

#### Vérifier que votre projet est bien en free tier

Dans AI Studio, la page **Projects** du dashboard montre le **Billing Tier** de chaque projet. C'est lui qui détermine si vos appels API sont gratuits ou facturés :

![Dashboard AI Studio — Billing Tier par projet](../assets/google-ai-studio-dashboard.png)

Ici, deux situations :

- **« Free tier »** (projet *Doveaia Prod*) : aucun compte de facturation lié — les appels Gemini sont gratuits, dans les limites de requêtes/minute du free tier. C'est ce que vous voulez pour le cours.
- **« Tier 1 · Prepay »** (projet *Doveaia Labs*) : un compte de facturation est lié — les appels sont facturés (ou bloqués « No credits »). Cela arrive facilement si vous avez un jour cliqué « Set up billing » ou lié le projet à un compte Google Cloud existant.

#### Repasser un projet en free tier

Si votre projet est passé en Tier 1 sans que vous le vouliez, il faut **délier le compte de facturation** dans la console Google Cloud :

1. Ouvrir **https://console.cloud.google.com/billing** — l'onglet *Your billing accounts* liste vos comptes de facturation :

![Console Google Cloud — comptes de facturation](../assets/ai-studio-free-tier-1.png)

2. Cliquer sur le compte de facturation concerné, puis dans le menu de gauche : **Billing management → Account management**
3. Dans le tableau *Projects linked to this billing account*, cliquer sur le menu **⋮** (Actions) du projet, puis **Disable billing** :

![Account management — Disable billing sur le projet](../assets/ai-studio-free-tier-2.png)

4. De retour dans AI Studio, la page Projects doit maintenant afficher **Free tier** pour ce projet (rechargez la page).

> 💡 Deux points à connaître sur le free tier : les limites sont exprimées en **requêtes par minute/jour** (suffisantes pour le cours — en cas d'erreur 429, attendez quelques secondes), et Google peut utiliser les données envoyées en free tier pour améliorer ses modèles — n'y mettez pas de données sensibles (le tier payant, lui, exclut cet usage).

**Quel fournisseur pour le cours ?** Tous les exemples du cours utilisent **Gemini via `langchain-google-genai`** — le free tier suffit de bout en bout (chat + embeddings). Le code LangChain étant agnostique, remplacer `ChatGoogleGenerativeAI` par `ChatAnthropic` (ou autre) fonctionne à l'identique si vous préférez un autre fournisseur.

## ✏️ Exercices

1. Installer mise, fixer Python 3.12 dans un dossier de test, vérifier que `python --version` change en entrant/sortant du dossier
2. Faire le cycle complet classique : `venv` → installer `rich` → `pip freeze > requirements.txt` → supprimer `.venv` → le reconstruire depuis `requirements.txt`
3. Créer le projet `rag-course` avec uv, ajouter `rich`, écrire un `hello.py` qui affiche du texte coloré, le lancer avec `uv run`
4. Supprimer `.venv` et prouver que `uv sync` restaure tout à l'identique
5. Exporter un `requirements.txt` depuis uv et comparer son contenu avec le `pyproject.toml`
6. Créer votre clé Google AI Studio, la placer dans le `.env`, et vérifier dans le playground AI Studio que Gemini répond

## 📦 Livrable (brique du projet)

Le squelette du projet `rag-course` : `mise.toml`, `pyproject.toml`, `uv.lock`, `.gitignore`, un `.env` contenant votre clé API (non commité), dépôt git initialisé avec un premier commit. **Tous les modules suivants travaillent dans ce projet.**

## ➡️ Module suivant

[Module 1 — Environnement & fondamentaux LLM](../module-1/README.md)
