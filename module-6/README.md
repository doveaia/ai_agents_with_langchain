# Module 6 — RAG agentique avec LangGraph

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Transformer le RAG linéaire (module 4) en graphe LangGraph
- [ ] Ajouter une étape de **reformulation** de la question
- [ ] Ajouter une étape de **grading** : les documents récupérés sont-ils pertinents ?
- [ ] Boucler : reformuler et re-chercher si le retrieval est mauvais (self-corrective RAG)
- [ ] Gérer la conversation multi-tours (la question "et pour les managers ?" dépend du contexte)

## 📖 Contenu

### 1. Architecture cible

```
                    ┌─────────────┐
 question ──────▶  reformuler  ──▶  retrieve  ──▶  grader
                    ▲                                │
                    │         documents insuffisants │ documents OK
                    └────────────────────────────────┼──▶ générer ──▶ réponse
                        (max 2 tentatives)
```

### 2. L'état du graphe

```python
from typing import TypedDict
from langchain_core.documents import Document

class RAGState(TypedDict):
    question: str           # question originale
    query: str              # question reformulée pour le retrieval
    documents: list[Document]
    answer: str
    attempts: int           # garde-fou anti-boucle infinie
```

### 3. Le nœud de grading

```python
from pydantic import BaseModel

class Grade(BaseModel):
    pertinent: bool

def grade_documents(state: RAGState) -> dict:
    grader = llm.with_structured_output(Grade)
    kept = [d for d in state["documents"]
            if grader.invoke(f"Question: {state['query']}\nDoc: {d.page_content}\nPertinent ?").pertinent]
    return {"documents": kept}

def decide(state: RAGState) -> str:
    if state["documents"] or state["attempts"] >= 2:
        return "generer"
    return "reformuler"
```

### 4. Assemblage

```python
graph = StateGraph(RAGState)
graph.add_node("reformuler", reformuler)
graph.add_node("retrieve", retrieve)
graph.add_node("grader", grade_documents)
graph.add_node("generer", generer)

graph.add_edge(START, "reformuler")
graph.add_edge("reformuler", "retrieve")
graph.add_edge("retrieve", "grader")
graph.add_conditional_edges("grader", decide,
                            {"generer": "generer", "reformuler": "reformuler"})
graph.add_edge("generer", END)

rag_app = graph.compile(checkpointer=MemorySaver())
```

### 5. Multi-tours

Grâce au checkpointer et au `thread_id`, le nœud `reformuler` peut réécrire "et pour les managers ?" en question autonome ("quelle est la politique de congés pour les managers ?") à partir de l'historique.

## ✏️ Exercices

1. Implémenter le graphe complet ci-dessus dans `rag_graph.py`
2. Tester avec une question volontairement mal formulée — vérifier que la boucle de reformulation s'active
3. Tester une conversation à 3 tours avec des questions dépendantes du contexte
4. Comparer côte à côte les réponses du RAG linéaire (module 4) et du RAG agentique sur 5 questions

## 📦 Livrable

`rag_graph.py` : un graphe RAG auto-correctif avec mémoire multi-tours, exposant `rag_app.invoke(...)` et `rag_app.astream(...)`. C'est ce graphe que l'API du module 7 exposera.

## ➡️ Module suivant

[Module 7 — FastAPI : exposer le RAG en API](../module-7/README.md)
