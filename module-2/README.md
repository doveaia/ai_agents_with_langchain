# Module 2 — LangChain : les bases (modèles, prompts, LCEL)

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Installer LangChain et le connecter à votre fournisseur LLM
- [ ] Construire des prompts réutilisables avec `ChatPromptTemplate`
- [ ] Chaîner des composants avec **LCEL** (LangChain Expression Language) et l'opérateur `|`
- [ ] Parser des sorties structurées (`StrOutputParser`, sorties Pydantic)
- [ ] Streamer une réponse token par token
- [ ] Gérer l'historique de conversation avec les messages LangChain

## 📖 Contenu

### 1. Installation

```bash
uv add langchain langchain-core
# langchain-google-genai est déjà installé depuis le module 1
```

### 2. Le modèle de chat

```python
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
response = llm.invoke("Bonjour !")
print(response.content)
```

> Un des grands intérêts de LangChain : ce `llm` est interchangeable. Remplacer par `ChatAnthropic(...)` ou un autre fournisseur ne change rien au reste du code du cours.

### 3. Prompts templates

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un expert en {domaine}. Réponds en français."),
    ("human", "{question}"),
])
```

### 4. LCEL : chaîner avec `|`

```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | llm | StrOutputParser()
result = chain.invoke({"domaine": "Python", "question": "C'est quoi un décorateur ?"})
```

C'est **le** pattern central de LangChain : `entrée → prompt → modèle → parseur`. Tout le RAG s'appuiera dessus.

### 5. Sorties structurées

```python
from pydantic import BaseModel, Field

class Reponse(BaseModel):
    resume: str = Field(description="Résumé en une phrase")
    confiance: float = Field(description="Confiance entre 0 et 1")

structured_llm = llm.with_structured_output(Reponse)
```

### 6. Streaming

```python
for chunk in chain.stream({"domaine": "IA", "question": "Explique le RAG"}):
    print(chunk, end="", flush=True)
```

## ✏️ Exercices

1. Réécrire le `chat.py` du module 1 avec LangChain (prompt template + LCEL + streaming)
2. Créer une chaîne de traduction : `{texte, langue_cible}` → traduction
3. Créer une chaîne qui extrait `{nom, email, sujet}` d'un email brut en sortie Pydantic

## 📦 Livrable

Un module `chains.py` contenant 3 chaînes LCEL réutilisables (chat, traduction, extraction).

## ➡️ Module suivant

[Module 3 — Documents, embeddings & vector stores](../module-3/README.md)
