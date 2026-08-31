# Module 4 — Premier pipeline RAG complet

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Assembler retrieval + génération dans une chaîne RAG complète
- [ ] Utiliser un `Retriever` LangChain
- [ ] Écrire un prompt RAG robuste (contexte injecté, consigne anti-hallucination, citations)
- [ ] Retourner les **sources** avec la réponse
- [ ] Gérer les questions hors périmètre ("je ne sais pas")

## 📖 Contenu

### 1. Le pattern RAG

```
Question → Retriever (top-k chunks) → Prompt (question + contexte) → LLM → Réponse + sources
```

### 2. Le retriever

```python
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
docs = retriever.invoke("Quelle est la politique de congés ?")
```

### 3. Le prompt RAG

```python
from langchain_core.prompts import ChatPromptTemplate

RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Tu réponds UNIQUEMENT à partir du contexte fourni. "
     "Si le contexte ne contient pas la réponse, dis « Je ne trouve pas "
     "cette information dans les documents. » Cite tes sources avec [source].\n\n"
     "Contexte :\n{context}"),
    ("human", "{question}"),
])
```

### 4. La chaîne RAG en LCEL

```python
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def format_docs(docs):
    return "\n\n".join(
        f"[{d.metadata.get('source', '?')}] {d.page_content}" for d in docs
    )

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | RAG_PROMPT
    | llm
    | StrOutputParser()
)

print(rag_chain.invoke("Quelle est la politique de congés ?"))
```

### 5. Retourner les sources

Utilisez `RunnableParallel` pour renvoyer à la fois la réponse **et** les documents utilisés — indispensable pour l'API du module 7.

```python
from langchain_core.runnables import RunnableParallel

rag_with_sources = RunnableParallel(
    context=retriever, question=RunnablePassthrough()
).assign(answer=lambda x: (RAG_PROMPT | llm | StrOutputParser()).invoke(
    {"context": format_docs(x["context"]), "question": x["question"]}
))
```

## ✏️ Exercices

1. Construire `rag.py` : la chaîne RAG complète sur votre base Chroma du module 3
2. Tester 10 questions : 7 couvertes par les documents, 3 hors périmètre — vérifier le comportement "je ne sais pas"
3. Ajouter le streaming à la réponse
4. Bonus : ajouter la reformulation de la question par le LLM avant le retrieval, comparer

## 📦 Livrable

Un `rag.py` avec une fonction `ask(question) -> {"answer": str, "sources": list}` testée sur vos documents. C'est le cœur qui sera exposé en API.

## ➡️ Module suivant

[Module 5 — LangGraph : graphes d'états & agents](../module-5/README.md)
