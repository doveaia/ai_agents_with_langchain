# Module 1 — Environnement & fondamentaux LLM

Premier contact avec les LLM en Python : un appel simple, un faux LLM pour développer sans quota, les messages typés de l'interface chat, le raisonnement (thinking), un chat avec historique qui révèle que le modèle est sans mémoire, l'envoi d'une image, et un modèle 100% local. Sept scripts, sept facettes d'un modèle — toujours avec la même interface `.invoke()`.

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Gérer les secrets (clés API) avec un fichier `.env`
- [ ] Expliquer ce qu'est un LLM, un token, un prompt système, la température
- [ ] Faire votre premier appel LLM en Python vers **Gemini** avec `langchain-google-genai`
- [ ] Développer sans consommer d'API avec un **faux LLM** (`FakeListLLM`)
- [ ] Activer et afficher le **raisonnement** (thinking) d'un modèle
- [ ] Utiliser l'interface *chat* et ses **messages typés** (`SystemMessage`, `HumanMessage`)
- [ ] Expliquer pourquoi un LLM est **sans mémoire**, et construire un chat avec historique
- [ ] Envoyer une **image** au modèle (multimodal)
- [ ] Faire tourner un modèle **100% local** avec HuggingFace
- [ ] Comprendre pourquoi le RAG existe (limites du contexte, hallucinations, données privées)

## 📂 Les scripts du module

| Script | Ce qu'il démontre |
|--------|-------------------|
| `hello_world.py` | Premier appel LLM, interface texte simple |
| `hello_dev.py` | Faux LLM : développer sans clé ni quota |
| `messages.py` | L'interface chat : messages typés system/human |
| `reasoning.py` | Thinking : voir le raisonnement du modèle |
| `chat.py` | Chat avec historique : le LLM est sans mémoire |
| `multimodal.py` | Envoyer une image au modèle |
| `local.py` | Modèle local HuggingFace : sans API du tout |

## 📖 Contenu

### 1. Dépendances et secrets

Dans le projet du module (voir [module 0](../module-0/README.md)) :

```bash
uv add langchain-google-genai python-dotenv rich
```

Créer un fichier `.env` avec la clé Google AI Studio obtenue au module 0 (déjà dans le `.gitignore` — jamais commité) :

```
GOOGLE_API_KEY=AIza...
```

### 2. Concepts fondamentaux

- **Token** : unité de texte que le modèle traite (~4 caractères en moyenne)
- **Fenêtre de contexte** : quantité maximale de tokens que le modèle peut lire
- **Prompt système vs utilisateur** : instructions de comportement vs question
- **Température** : contrôle du déterminisme (0 = factuel, 1 = créatif)
- **Hallucination** : réponse inventée avec assurance → motivation principale du RAG

### 3. Premier appel LLM : `hello_world.py`

Pour ce tout premier appel, on utilise `GoogleGenerativeAI`, l'interface la plus simple : un texte en entrée, un texte en sortie.

```python
# hello_world.py
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAI

load_dotenv()  # charge GOOGLE_API_KEY depuis le .env

llm = GoogleGenerativeAI(model="gemini-3.5-flash-lite")

response = llm.invoke("Explique le RAG en 3 phrases.")
print(response)
```

```bash
uv run hello_world.py
```

> Dès la suite de ce module puis dans tout le reste du cours, on passera à **`ChatGoogleGenerativeAI`** : l'interface *chat* qui gère les rôles (system/human), l'historique, les tools et les sorties structurées.

> Le free tier Gemini a des limites de requêtes par minute : si vous recevez une erreur 429, attendez quelques secondes et réessayez — c'est normal et suffisant pour tout le cours.

### 4. Développer sans consommer d'API : `hello_dev.py`

Pendant le développement, chaque test consomme votre quota free tier (et de la latence). LangChain fournit des **faux LLM** qui renvoient des réponses prédéfinies — parfaits pour écrire et déboguer la mécanique de votre code sans aucun appel réseau :

```python
# hello_dev.py
from langchain_community.llms import FakeListLLM

llm = FakeListLLM(responses=["Hello, world!"])

response = llm.invoke("What is the capital of France?")
print(response)  # → "Hello, world!" — la réponse prédéfinie, pas une vraie réponse
```

```bash
uv add langchain-community
uv run hello_dev.py
```

Points clés :

- Aucune clé API ni connexion nécessaire : la réponse vient de la liste `responses` (servies en boucle, dans l'ordre, à chaque `invoke`)
- L'interface est **identique** à celle d'un vrai LLM (`.invoke()`) : on peut échanger `FakeListLLM` et `GoogleGenerativeAI` sans toucher au reste du code — même principe d'interchangeabilité que vous retrouverez partout dans LangChain
- Réflexe à garder pour tout le cours : développer la plomberie avec le faux LLM, puis basculer sur Gemini pour tester en vrai. Il existe aussi `FakeListChatModel` (variante chat) et, plus tard, ces faux modèles serviront dans les tests pytest du module 7

### 5. L'interface chat et les messages typés : `messages.py`

Après le hello world « texte brut », voici l'interface **chat** — celle qu'on utilisera dans tout le reste du cours. Une conversation est une **liste de messages typés** : `SystemMessage` (le comportement), `HumanMessage` (l'utilisateur), et `AIMessage` (ce que le modèle renvoie).

```python
# messages.py
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from rich.console import Console
from rich.markdown import Markdown

chat = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

messages = [
    SystemMessage(content="You are a helpful programming assistant."),
    HumanMessage(content="Write a Python function that calculates the factorial of a number."),
]
response = chat.invoke(messages)   # response est un AIMessage

console = Console()
console.print(Markdown(response.text))
```

Points clés :

- `ChatGoogleGenerativeAI` (vs `GoogleGenerativeAI` du hello world) : entrée = liste de messages, sortie = `AIMessage` — d'où le `.text` pour en extraire le texte
- Les tuples `("system", "...")` vus plus loin sont un raccourci strictement équivalent à ces objets typés
- `Markdown(response.text)` avec rich : le modèle répond en Markdown (titres, blocs de code) — rendu coloré dans le terminal au lieu du texte brut
- Cette liste `messages` est la graine de `chat.py` (section 7) : il suffira de la faire grossir en boucle

### 6. Le raisonnement (thinking) : `reasoning.py`

Les modèles récents comme Gemini 3.5 peuvent **raisonner avant de répondre** : ils produisent des étapes de réflexion internes, puis la réponse finale.

```python
# reasoning.py
from langchain_google_genai import ChatGoogleGenerativeAI

chat = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_tokens=1024,
    thinking_level="high",    # effort de raisonnement : low / high
    include_thoughts=True,    # sans ça, les traces ne sont PAS renvoyées
)

problem = "Design an efficient algorithm to find the shortest path in a weighted graph..."

response = chat.invoke([
    ("system", "You are an experienced programmer and mathematical analyst"),
    ("human", problem),
])
```

> Les tuples `("role", "contenu")` sont le raccourci des messages typés vus en section 5. Au module 2, `ChatPromptTemplate` rendra ces prompts réutilisables.

Points clés :

- **`thinking_level`** contrôle l'effort de raisonnement (`"low"` = minimal, `"high"` = approfondi mais plus lent et plus coûteux en tokens)
- **`include_thoughts=True`** est indispensable pour *voir* les traces : sans lui, le modèle raisonne quand même (la `signature` chiffrée dans la réponse en témoigne) mais ne renvoie pas ses pensées
- Ce que Gemini renvoie est un **résumé** de son raisonnement, pas les pensées brutes — comportement de l'API Gemini
- La réponse contient alors **plusieurs blocs** dans `response.content` : c'est le cas où `content` (liste de blocs typés) devient nécessaire, là où `response.text` ne garde que le texte final

Affichage soigné des blocs avec rich :

```python
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel   # chaque classe rich a son propre sous-module

console = Console()

for block in response.content:
    if block["type"] in ("thinking", "reasoning"):
        console.print(Panel(block.get("thinking") or block.get("reasoning") or "",
                            title="🧠 Thinking", border_style="dim", style="dim italic"))
    elif block["type"] == "text":
        console.print(Panel(Markdown(block["text"]),
                            title="💬 Réponse", border_style="green"))
```

`Markdown(...)` rend les titres et colore les blocs de code de la réponse ; le thinking apparaît dans un panneau grisé distinct.

> 💡 Astuce débogage : `print([b["type"] for b in response.content])` pour voir les types de blocs que renvoie votre version de `langchain-google-genai`.

### 7. Le LLM est sans mémoire : `chat.py`

Le concept le plus important du module. Un LLM ne se souvient de **rien** entre deux appels : il ne connaît que ce qu'on lui envoie dans `invoke()`. Un « chat » n'est donc qu'une liste de messages que **vous** renvoyez en entier à chaque tour :

```python
messages = [SystemMessage(content="You are a helpful programming assistant.")]

while True:
    user_input = input("User: ")
    messages.append(HumanMessage(content=user_input))

    # On n'envoie pas que la question : on renvoie TOUT l'historique
    response = llm.invoke(messages)

    # La réponse rejoint l'historique : le modèle « se souviendra » d'elle au tour suivant
    messages.append(response)
    console.print(Markdown(response.text))
```

Le script complet (`chat.py`) rend cette mécanique **visible** :

- `📤 envoi de N messages au modèle` à chaque tour — on voit la liste grossir (2, 4, 6…)
- **`/history`** affiche exactement ce que le modèle reçoit : SystemMessage, chaque HumanMessage et chaque AIMessage
- **`/reset`** vide la liste — le modèle oublie tout, instantanément
- `quit` / `exit` pour sortir

La démonstration à faire absolument :

```
User: Mon prénom est James.
User: Quel est mon prénom ?     → "James" ✓ (l'historique contient l'info)
User: /reset
User: Quel est mon prénom ?     → il ne sait plus ✗ (la liste est vide)
```

> 🔭 Au module 6, le **checkpointer LangGraph** automatisera exactement ce travail manuel de gestion d'historique — mais le principe restera identique.

### 8. Envoyer une image : `multimodal.py`

Gemini est **multimodal** : un `HumanMessage` peut contenir, en plus du texte, des images (et audio/vidéo selon les modèles). Comme pour le thinking en sortie, le contenu devient une **liste de blocs typés** — mais cette fois en entrée :

```python
# multimodal.py
import base64
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

with open("robot.png", "rb") as f:
    base64_img = base64.b64encode(f.read()).decode("utf-8")

prompt = [
    {"type": "text", "text": "What is in this image?"},
    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_img}"}},
]

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
response = llm.invoke([HumanMessage(content=prompt)])
print(response.text)
```

Points clés :

- L'image est encodée en **base64** et embarquée dans une *data URL* (`data:image/png;base64,...`) — aucun hébergement nécessaire, l'image part dans la requête
- Le `content` du message est une **liste de blocs** `{"type": ...}` : le miroir exact des blocs que vous avez lus dans `response.content` au `reasoning.py` — même grammaire dans les deux sens
- Veillez à la cohérence du type MIME : `image/png` pour un `.png` (les modèles sont tolérants, mais autant être exact)
- Utilité concrète pour la suite : au module 3, certains loaders s'appuient sur cette capacité de vision pour extraire le contenu de PDF scannés ou de schémas

### 9. Un modèle 100% local : `local.py`

Dernier mode d'exécution : faire tourner un petit modèle open source **sur votre machine**, sans API, sans clé, sans réseau (après téléchargement). Idéal pour comprendre ce qu'est un modèle « nu », et pour les contextes où les données ne doivent pas sortir.

```bash
uv add langchain-huggingface transformers torch
```

```python
# local.py
from langchain_huggingface import ChatHuggingFace, HuggingFacePipeline

llm = HuggingFacePipeline.from_model_id(
    model_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",
    pipeline_kwargs=dict(max_new_tokens=512, do_sample=True, repetition_penalty=1.03),
)
chat_model = ChatHuggingFace(llm=llm)  # habille le pipeline en interface chat

response = chat_model.invoke([...])   # même interface que Gemini !
```

À savoir :

- **Premier lancement lent** : le modèle (~2,2 Go) est téléchargé depuis le Hub HuggingFace et mis en cache dans `~/.cache/huggingface/` — les lancements suivants sont directs
- `transformers` + `torch` sont des dépendances lourdes (~2 Go), installées séparément du connecteur `langchain-huggingface`
- TinyLlama (1,1 milliard de paramètres) est **très** inférieur à Gemini : réponses approximatives, anglais surtout — c'est normal, et c'est instructif de comparer
- Bilan du module : `FakeListLLM`, `GoogleGenerativeAI`, `ChatGoogleGenerativeAI`, `ChatHuggingFace` — **quatre moteurs, une seule interface `.invoke()`**. C'est la promesse de LangChain

### 10. Pourquoi le RAG ?

Testez : posez au modèle une question sur un document interne de votre entreprise, ou sur un événement postérieur à son entraînement. Il ne peut pas répondre — ou pire, il **invente avec aplomb** (exercice 3). Le RAG résout cela en **injectant les documents pertinents dans le prompt** au moment de la question : c'est la liste `messages` de `chat.py`, enrichie automatiquement avec du contexte documentaire. Tout le reste du cours construit cette machinerie.

### 11. Nettoyer l'output (optionnel)

Deux messages parasites peuvent apparaître au lancement des scripts :

- **« Both GOOGLE_API_KEY and GEMINI_API_KEY are set »** : les deux variables sont définies (`.env` et/ou `~/.zshrc`) — n'en gardez qu'une (`GOOGLE_API_KEY`)
- **Le log AFC** (« automatic function calling… ») du SDK google-genai, sans conséquence — masquable avec :

```python
import logging
logging.getLogger("google_genai").setLevel(logging.ERROR)
```

## ✏️ Exercices

1. Écrire un script qui pose la même question à température 0 et 1, et comparer les sorties. ⚠️ Utilisez `gemini-2.5-flash` : `gemini-3.5-flash-lite` a des paramètres d'échantillonnage figés et **ignore** `temperature`
2. Provoquer volontairement une hallucination (question sur un événement inventé, une API inexistante…) et documenter le résultat dans un commentaire — c'est votre première pièce à conviction pour le RAG
3. Améliorer `chat.py` : ajouter une commande `/tokens` qui affiche le cumul de tokens consommés (indice : `response.usage_metadata`)
4. Dans `multimodal.py`, remplacer `robot.png` par une photo d'un document manuscrit ou d'un ticket de caisse, et demander au modèle d'en extraire le texte
5. Bonus : dans `local.py`, poser la même question à TinyLlama et à Gemini, et comparer la qualité des réponses

## 📦 Livrable (brique du projet)

Les sept scripts fonctionnels, en particulier `chat.py` (chat terminal avec historique, `/history`, `/reset`). C'est lui qui sera réécrit en LangChain/LCEL au module 2, et sa gestion d'historique préfigure la mémoire de conversation du module 6.

## ➡️ Module suivant

[Module 2 — LangChain : les bases](../module-2/README.md)
