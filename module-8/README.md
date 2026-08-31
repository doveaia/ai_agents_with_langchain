# Module 8 — Observabilité avec Arize Phoenix

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Expliquer pourquoi l'observabilité LLM est indispensable (boîte noire, coûts, qualité du retrieval)
- [ ] Lancer **Arize Phoenix** en local et instrumenter l'API via OpenTelemetry
- [ ] Tracer automatiquement chaque appel LangChain/LangGraph (retrieval, grading, génération)
- [ ] Lire une trace : latence, tokens, coût, documents récupérés, prompt final
- [ ] Lancer des **évaluations** automatiques (hallucination, pertinence des documents, QA correctness)

## 📖 Contenu

### 1. Installation et lancement

```bash
uv add arize-phoenix openinference-instrumentation-langchain
uv run phoenix serve
# UI : http://localhost:6006
```

### 2. Instrumenter l'application

Dans le `lifespan` de FastAPI (avant la création du graphe) :

```python
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

tracer_provider = register(
    project_name="rag-api",
    endpoint="http://localhost:6006/v1/traces",
)
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)
```

C'est tout : **chaque** appel LangChain et LangGraph (retriever, LLM, parseurs, nœuds) est maintenant tracé automatiquement.

### 3. Lire les traces

Envoyez quelques requêtes à `/chat` puis ouvrez Phoenix. Pour chaque requête vous voyez l'arbre complet :

```
POST /chat
└── rag_graph
    ├── reformuler   (LLM — 320 tokens, 0.8s)
    ├── retrieve     (4 documents, scores)
    ├── grader       (4 appels LLM)
    └── generer      (LLM — prompt final complet, 1.2s)
```

Points d'attention : le **prompt final réellement envoyé** (le contexte est-il propre ?), les **documents récupérés** (pertinents ?), la **latence par nœud** (où est le goulot ?).

### 4. Évaluations automatiques

Phoenix fournit des évaluateurs LLM-as-judge prêts à l'emploi :

```python
import phoenix as px
from phoenix.evals import HallucinationEvaluator, RelevanceEvaluator, run_evals
from phoenix.trace.dsl import SpanQuery

# Récupérer les spans de retrieval et de génération depuis Phoenix
client = px.Client()
# ... construire le dataframe des questions/contextes/réponses

hallucination_eval, relevance_eval = run_evals(
    dataframe=df,
    evaluators=[HallucinationEvaluator(judge_llm), RelevanceEvaluator(judge_llm)],
)
```

Les résultats (hallucination oui/non, document pertinent oui/non) s'affichent directement sur les traces dans l'UI.

### 5. Boucle d'amélioration

Observez → identifiez (mauvais retrieval ? chunks trop petits ? prompt flou ?) → corrigez → re-mesurez. C'est le vrai travail d'un ingénieur RAG.

## ✏️ Exercices

1. Instrumenter votre API et générer 10 traces de questions variées
2. Trouver dans l'UI : la requête la plus lente, la plus coûteuse en tokens, et un cas où le grader a rejeté des documents
3. Lancer l'évaluation hallucination + pertinence sur vos 10 traces
4. À partir des résultats, modifier **un** paramètre (chunk_size, k, prompt) et prouver l'amélioration avec de nouvelles traces

## 📦 Livrable

L'API instrumentée + un court rapport (`observations.md`) : métriques avant/après votre amélioration.

## ➡️ Module suivant

[Module 9 — PostgreSQL tout-en-un pour l'IA](../module-9/README.md)
