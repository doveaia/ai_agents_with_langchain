# Module 2 — LangChain : les bases (modèles, prompts, LCEL)

Au module 1, chaque script construisait ses messages à la main et appelait `.invoke()`. Ici, on assemble : un **prompt réutilisable**, un **modèle**, un **parseur**, reliés par un seul opérateur — le `|` de LCEL. Une fois ce pattern acquis, tout le reste du cours (RAG, agents, évaluation) n'est qu'une variation dessus : on remplacera un maillon, on en insérera un autre, mais la grammaire ne changera plus.

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Installer LangChain et le connecter à votre fournisseur LLM
- [ ] Construire des prompts réutilisables avec `ChatPromptTemplate`
- [ ] Chaîner des composants avec **LCEL** (LangChain Expression Language) et l'opérateur `|`
- [ ] Parser des sorties structurées (`StrOutputParser`, sorties Pydantic)
- [ ] Streamer une réponse token par token
- [ ] Gérer l'historique de conversation avec `MessagesPlaceholder`

## 📂 Les scripts du module

| Script | Ce qu'il démontre |
|--------|-------------------|
| `chain_basics.py` | La chaîne minimale : prompt → modèle → parseur |
| `structured_output.py` | Sortie Pydantic : du texte libre à un objet Python typé |
| `streaming.py` | Afficher la réponse token par token |
| `langchain_exp_lang.py` | Les 3 façons d'appeler une même chaîne : `invoke`, `stream`, `batch` |
| `chat_lcel.py` | Le `chat.py` du module 1 réécrit en LCEL, avec historique (à écrire, exercice 1) |
| `chains.py` | Le livrable : 3 chaînes réutilisables (chat, traduction, extraction) |

## 📖 Contenu

### 1. Dépendances

Dans le projet du module :

```bash
uv add langchain langchain-core rich
# langchain-google-genai est déjà installé depuis le module 1
```

La clé API reste la même qu'au module 1 : **`GOOGLE_API_KEY`** (voir [module 0](../module-0/README.md)), lue automatiquement par `langchain-google-genai` depuis l'environnement.

> Si vous chargez la clé depuis un `.env` plutôt que depuis votre shell, ajoutez `python-dotenv` et appelez `load_dotenv()` en tête de script, comme au module 1.

### 2. Le modèle de chat

Rien de neuf par rapport au module 1 — c'est le même objet, et il va devenir le maillon central de toutes nos chaînes :

```python
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
response = llm.invoke("Bonjour !")
print(response.text)
```

> ⚠️ `gemini-3.5-flash-lite` a des paramètres d'échantillonnage figés et **ignore** `temperature`. Si vous voulez jouer sur le déterminisme, passez à `gemini-2.5-flash` (même remarque qu'à l'exercice 1 du module 1).

> Un des grands intérêts de LangChain : ce `llm` est interchangeable. Remplacer par `ChatAnthropic(...)`, `ChatOpenAI(...)` ou le `ChatHuggingFace` local du module 1 ne change **rien** au reste du code du cours — ni ici, ni dans le RAG des modules suivants.

### 3. Prompts templates

Au module 1, le prompt était figé dans le code. Un `ChatPromptTemplate` en fait un **patron à trous**, réutilisable avec des variables différentes :

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un expert en {domain}. Réponds en français."),
    ("human", "{question}"),
])
```

Points clés :

- Les tuples `("system", "...")` sont le raccourci des `SystemMessage` / `HumanMessage` typés du module 1 — même chose, écriture plus courte
- Les `{variables}` sont remplies à l'invocation, par un **dict dont les clés = les noms des variables**
- Pour voir ce que le modèle recevra vraiment, avant tout appel réseau :

```python
print(prompt.format_messages(domain="Python", question="C'est quoi un décorateur ?"))
```

C'est le premier réflexe de débogage du module : si la réponse est bizarre, regardez le prompt réellement produit.

### 4. LCEL : chaîner avec `|` — `chain_basics.py`

**Le** cœur du module. L'opérateur `|` relie des composants qui parlent tous la même interface (`Runnable`) : la sortie de l'un devient l'entrée du suivant.

```python
# chain_basics.py
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from rich.console import Console
from rich.markdown import Markdown

# 1. Le template : vos messages du module 1, mais avec des variables
prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un expert en {domain}. Réponds en français."),
    ("human", "{question}"),
])
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 2. LA ligne du module : entrée → prompt → modèle → parseur
chain = prompt | llm | StrOutputParser()

# 3. On invoque avec un dict dont les clés = les variables du template
response = chain.invoke({"domain": "Python", "question": "C'est quoi un décorateur ?"})

console = Console()
console.print(Markdown(response))
```

```bash
uv run chain_basics.py
```

Points clés :

- Le flux est toujours le même : `dict → ChatPromptValue → AIMessage → str`. Chaque maillon transforme, le suivant consomme
- `StrOutputParser` ne fait qu'une chose : extraire le texte de l'`AIMessage`. Sans lui, `chain.invoke()` renverrait un `AIMessage` (et il faudrait faire `.text`)
- La chaîne est elle-même un `Runnable` : elle expose **exactement la même interface** que le `llm` du module 1 — `.invoke()`, mais aussi `.stream()` (section 6) et `.batch()` (section 7)
- Une chaîne peut donc être branchée dans une autre chaîne. C'est ce qui rendra le RAG lisible en une expression au module 4

### 5. Sorties structurées — `structured_output.py`

Un LLM renvoie du texte ; une application a besoin de **données**. `with_structured_output` contraint le modèle à répondre selon un schéma Pydantic, et vous rend un objet Python déjà typé et validé :

```python
# structured_output.py
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

# 1. Le schéma de sortie : les descriptions guident le modèle
class AnalyzeEmail(BaseModel):
    name: str = Field(description="Nom de l'expéditeur")
    email: str = Field(description="Adresse e-mail de l'expéditeur")
    subject: str = Field(description="Sujet de l'e-mail")
    urgency: bool = Field(description="La demande est-elle urgente ?")

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 2. La magie : contraindre à répondre selon le schéma
structured_llm = llm.with_structured_output(AnalyzeEmail)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu analyses les emails entrants"),
    ("human", "{email_text}"),
])

chain = prompt | structured_llm   # ⚠️ pas de StrOutputParser ici !
```

```bash
uv run structured_output.py
```

Points clés :

- **Les `description=` ne sont pas de la documentation** : elles partent dans le schéma envoyé au modèle et pilotent l'extraction. Une description vague donne un champ mal rempli
- La sortie est une **instance** `AnalyzeEmail` : `response.urgency` est un vrai `bool`, utilisable dans un `if`. Vérifiez-le avec `print(type(response))`
- Pas de parseur derrière : `with_structured_output` remplace le couple modèle + parseur. Ajouter `StrOutputParser` casserait la chaîne
- Les types Python font le travail de validation : `bool`, `int`, `list[str]`, `Literal["urgent", "normal"]` pour contraindre à un choix fermé, `Optional[str]` pour un champ facultatif

> 🔭 Ce mécanisme reviendra partout : router une question vers la bonne source au module 5, faire noter une réponse par un LLM juge au module 8.

### 6. Streaming — `streaming.py`

`.invoke()` attend la réponse complète ; `.stream()` la restitue au fil de l'eau, comme dans une vraie interface de chat :

```python
for chunk in chain.stream({"domain": "IA", "question": "Explique le RAG"}):
    print(chunk, end="", flush=True)
```

Points clés :

- Aucune autre modification : c'est la **même chaîne** que la section 4, on change juste la méthode d'appel — bénéfice direct de l'interface `Runnable` commune
- Parce que la chaîne se termine par `StrOutputParser`, chaque `chunk` est une `str` prête à afficher. Sans le parseur, vous recevriez des `AIMessageChunk` (et il faudrait `chunk.text`)
- `end=""` évite le retour à la ligne entre les morceaux, `flush=True` force l'affichage immédiat au lieu de bufferiser
- Le rendu Markdown de rich ne s'accommode pas du texte partiel : pour du streaming *et* du Markdown, accumulez le texte et rafraîchissez un `rich.live.Live` (bonus, exercice 4)

### 7. Une chaîne, trois appels : `invoke`, `stream`, `batch` — `langchain_exp_lang.py`

Tout `Runnable` expose les mêmes méthodes d'appel. Le script les enchaîne sur la chaîne de la section 4, avec un en-tête `console.rule()` pour séparer chaque bloc à l'écran :

```python
# langchain_exp_lang.py
console = Console()

# 1. invoke : on attend la réponse complète
console.rule("[bold cyan]1 - invoke : réponse complète")
response = chain.invoke({"domain": "IA", "question": "Dit bonjour"})
console.print(Markdown(response))

# 2. stream : la réponse arrive morceau par morceau
console.rule("[bold cyan]2 - stream : réponse morceau par morceau")
for chunk in chain.stream({"domain": "IA", "question": "Dit bonjour"}):
    print(chunk, end="", flush=True)
console.print()

# 3. batch : une liste d'entrées → une liste de réponses, dans le même ordre
console.rule("[bold cyan]3 - batch : plusieurs questions d'un coup")
responses = chain.batch([
    {"domain": "langues", "question": "Dit bonjour en anglais"},
    {"domain": "langues", "question": "Dit bonjour"},
])
console.print(Markdown(responses[0]))
console.print(Markdown(responses[1]))
```

```bash
uv run langchain_exp_lang.py
```

Points clés :

- `.batch()` prend une **liste** de dicts, un par appel, et renvoie une liste de réponses de même longueur et dans le même ordre. Passer deux dicts séparés par une virgule est une erreur classique : le second serait pris pour le paramètre `config`
- Les appels d'un `batch` sont lancés en parallèle par LangChain : c'est la méthode à utiliser pour traiter un lot de textes (exercice 2)
- `console.rule("titre")` trace une ligne horizontale titrée. Une seule instance de `Console()` suffit pour tout le script
- `Markdown()` a besoin du texte complet : il convient à `invoke` et `batch`, pas aux chunks du `stream`, d'où le `print` brut dans la boucle

### 8. Le chat avec historique, version LCEL — `chat_lcel.py`

Le module 1 l'a établi : le LLM est **sans mémoire**, et c'est la liste de messages qu'on lui renvoie à chaque tour qui *est* la conversation. Comment garder ça dans un template, dont les trous sont des chaînes de caractères ? Avec `MessagesPlaceholder` : un trou qui accepte une **liste de messages**.

```python
# chat_lcel.py
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant de programmation. Réponds en français."),
    MessagesPlaceholder("history"),   # ← toute la conversation passée
    ("human", "{question}"),
])

chain = prompt | ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite") | StrOutputParser()

history = []   # la mémoire, toujours gérée par vous

while True:
    question = input("User: ")
    if question.lower() in ("quit", "exit"):
        break

    answer = chain.invoke({"history": history, "question": question})
    print(answer)

    # On archive le tour : c'est lui que le placeholder réinjectera au tour suivant
    history.extend([HumanMessage(content=question), AIMessage(content=answer)])
```

Points clés :

- `MessagesPlaceholder("history")` attend une **liste de messages**, là où `{question}` attend une chaîne — les deux cohabitent dans le même template
- La mécanique reste celle du module 1 : rien n'est mémorisé côté modèle, c'est `history` qui grossit. Le `/reset` du module 1 devient ici `history.clear()`
- Le prompt système, lui, n'est écrit **qu'une fois** dans le template : c'est le gain par rapport au `chat.py` du module 1, où il fallait le remettre en tête de liste à chaque reconstruction
- Attention au coût : l'historique complet est renvoyé à chaque tour, donc les tokens s'accumulent. Un chat long finit par saturer la fenêtre de contexte — d'où les stratégies de troncature et de résumé

> 🔭 Au module 6, le **checkpointer LangGraph** automatisera cette gestion (persistance comprise) — mais le principe restera exactement celui-ci.

## ✏️ Exercices

1. Écrire `chat_lcel.py` : le `chat.py` du module 1 réécrit en prompt template + LCEL + streaming, avec les commandes `/history` et `/reset`
2. Créer une chaîne de traduction : `{texte, langue_cible}` → traduction. Vérifier avec `.batch()` qu'elle traduit une liste de textes d'un seul appel
3. Enrichir le schéma de `structured_output.py` : ajouter un champ `priority: Literal["basse", "normale", "haute"]` et une `list[str]` des actions demandées
4. Bonus : streamer *et* rendre le Markdown, en accumulant les chunks dans un `rich.live.Live`

## 📦 Livrable (brique du projet)

Un module `chains.py` exposant 3 chaînes LCEL réutilisables — chat, traduction, extraction — sous forme de fonctions (`build_chat_chain()`, `build_translation_chain()`, `build_extraction_chain()`) plutôt que de variables globales, pour que les modules suivants puissent les importer et les composer.

## ➡️ Module suivant

[Module 3 — Documents, embeddings & vector stores](../module-3/README.md)
