# Module 5 — LangGraph : graphes d'états & agents

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Expliquer pourquoi une chaîne LCEL linéaire ne suffit plus (boucles, branchements, décisions)
- [ ] Définir un **état** typé (`TypedDict`) partagé entre les nœuds
- [ ] Construire un graphe : nœuds, arêtes, arêtes conditionnelles
- [ ] Créer un agent avec des **tools** (`create_react_agent`)
- [ ] Ajouter de la mémoire de conversation avec un `checkpointer`

## 📖 Contenu

### 1. Installation

```bash
uv add langgraph
```

### 2. Chaîne vs graphe

Une chaîne LCEL va toujours de A → B → C. Un graphe permet :
- **Branchement** : router selon le type de question
- **Boucle** : réessayer tant que la réponse n'est pas satisfaisante
- **Décision** : l'LLM choisit lui-même la prochaine étape (agent)

### 3. Premier graphe

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    question: str
    answer: str

def repondre(state: State) -> dict:
    return {"answer": llm.invoke(state["question"]).content}

graph = StateGraph(State)
graph.add_node("repondre", repondre)
graph.add_edge(START, "repondre")
graph.add_edge("repondre", END)
app = graph.compile()

print(app.invoke({"question": "Bonjour !"}))
```

### 4. Arêtes conditionnelles

```python
def router(state: State) -> str:
    return "technique" if est_technique(state["question"]) else "general"

graph.add_conditional_edges("classifier", router, {
    "technique": "noeud_technique",
    "general": "noeud_general",
})
```

### 5. Agent ReAct avec tools

```python
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

@tool
def calculer(expression: str) -> str:
    """Évalue une expression mathématique."""
    return str(eval(expression))  # démo uniquement !

agent = create_react_agent(llm, tools=[calculer])
```

### 6. Mémoire avec checkpointer

```python
from langgraph.checkpoint.memory import MemorySaver

app = graph.compile(checkpointer=MemorySaver())
config = {"configurable": {"thread_id": "conversation-1"}}
app.invoke({"question": "..."}, config)  # l'état persiste par thread_id
```

## ✏️ Exercices

1. Construire un graphe à 3 nœuds : `classifier → (salutation | question)` avec arête conditionnelle
2. Créer un agent avec 2 tools : recherche dans votre Chroma + calculatrice
3. Ajouter un `MemorySaver` et vérifier que l'agent se souvient d'un échange précédent
4. Visualiser votre graphe : `app.get_graph().draw_mermaid()`

## 📦 Livrable

Un `agent.py` avec un agent ReAct outillé et doté de mémoire, plus le diagramme Mermaid de son graphe.

## ➡️ Module suivant

[Module 6 — RAG agentique avec LangGraph](../module-6/README.md)
