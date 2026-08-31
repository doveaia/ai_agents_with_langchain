# Module 9 — PostgreSQL tout-en-un pour l'IA

Dernier module du projet : vous migrez l'API RAG (construite aux modules 3 à 8) de Chroma vers **PostgreSQL**, puis vous exploitez tout ce que Postgres sait faire pour l'IA — vecteurs, recherche hybride BM25, mémoire persistante, et une ouverture vers le GraphRAG. À la fin, **une seule base de données** porte tout l'état de votre application.

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Lancer PostgreSQL + extensions IA via Docker Compose
- [ ] Migrer le vector store du projet de Chroma vers **pgvector** (`langchain-postgres`)
- [ ] Comprendre et régler les index vectoriels : **HNSW** vs **IVFFlat**, choix de la distance (cosine, L2, inner product)
- [ ] Filtrer par metadata en SQL/JSONB (impossible aussi finement avec Chroma)
- [ ] Faire de la **recherche hybride** : BM25 (full-text) + sémantique, avec **ParadeDB** (`pg_search`)
- [ ] Rendre la mémoire de conversation **persistante** avec `PostgresSaver` (checkpointer LangGraph)
- [ ] Découvrir le **GraphRAG** : extraire entités/relations avec un LLM et les stocker dans Postgres
- [ ] Livrer le projet complet : `docker compose up` = API + Postgres + Phoenix

## 📖 Contenu

### 1. Installation

```bash
uv add langchain-postgres "psycopg[binary]" langgraph-checkpoint-postgres
```

```yaml
# docker-compose.yml — la base du projet
services:
  db:
    image: paradedb/paradedb:latest   # Postgres + pgvector + pg_search (BM25)
    environment:
      POSTGRES_USER: rag
      POSTGRES_PASSWORD: rag
      POSTGRES_DB: rag
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

> L'image `paradedb/paradedb` embarque Postgres + pgvector + pg_search. Si vous ne voulez que pgvector : `pgvector/pgvector:pg17`.

### 2. Migrer le vector store vers pgvector

Même interface `VectorStore` que Chroma — dans le projet, seule la fabrique change :

```python
from langchain_postgres import PGVector

vectorstore = PGVector(
    embeddings=embeddings,
    collection_name="documents",
    connection="postgresql+psycopg://rag:rag@localhost:5432/rag",
)
```

Relancez votre `ingest.py` du module 3, puis inspectez en SQL : LangChain a créé `langchain_pg_collection` et `langchain_pg_embedding` — chaque chunk est une ligne avec texte, metadata (JSONB) et vecteur.

### 3. Index vectoriels : HNSW vs IVFFlat

Sans index, chaque recherche compare la requête à **tous** les vecteurs (scan séquentiel — exact mais lent à grande échelle).

```sql
CREATE INDEX ON langchain_pg_embedding
USING hnsw (embedding vector_cosine_ops);
```

| | HNSW | IVFFlat |
|---|---|---|
| Rappel (qualité) | Excellent | Bon (dépend de `lists`/`probes`) |
| Vitesse de requête | Très rapide | Rapide |
| Construction | Plus lente, plus de RAM | Rapide |
| Recommandation | **Défaut** | Très gros volumes, insertion massive |

Choisissez l'opérateur selon la distance de votre modèle d'embeddings (`vector_cosine_ops` dans la quasi-totalité des cas).

### 4. Filtrage metadata en SQL

Le vrai gain de Postgres : combiner similarité vectorielle et prédicats SQL.

```python
# Côté LangChain : filtre metadata
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 4, "filter": {"source": "politique_rh.pdf"}}
)
```

```sql
-- Côté SQL : requêtes analytiques sur votre corpus
SELECT cmetadata->>'source' AS source, count(*)
FROM langchain_pg_embedding GROUP BY 1;
```

### 5. Recherche hybride avec ParadeDB (BM25)

La recherche sémantique rate parfois les termes exacts (références, sigles, noms propres) ; BM25 rate les paraphrases. L'hybride combine les deux.

```sql
-- Index BM25 pg_search sur le texte des chunks
CREATE INDEX chunks_bm25 ON langchain_pg_embedding
USING bm25 (id, document) WITH (key_field='id');

-- Recherche BM25
SELECT document FROM langchain_pg_embedding
WHERE document @@@ 'congés payés' LIMIT 4;
```

Côté Python, implémentez un retriever hybride : top-k BM25 + top-k vectoriel, fusion par **RRF** (Reciprocal Rank Fusion), et branchez-le dans le graphe du module 6 à la place du retriever simple.

### 6. Mémoire persistante avec PostgresSaver

Jusqu'ici la mémoire de conversation (module 6) vivait en RAM (`MemorySaver`) : un redémarrage de l'API = tout est perdu. Postgres règle ça :

```python
from langgraph.checkpoint.postgres import PostgresSaver

with PostgresSaver.from_conn_string("postgresql://rag:rag@localhost:5432/rag") as checkpointer:
    checkpointer.setup()  # une fois
    rag_app = graph.compile(checkpointer=checkpointer)
```

Redémarrez l'API, reprenez une conversation avec le même `session_id` : l'historique est toujours là. Toute l'application n'a plus qu'**un seul système d'état** : Postgres.

### 7. Ouverture : GraphRAG 🔭

Le RAG vectoriel répond mal aux questions **relationnelles** (« qui a travaillé avec qui ? », « quelles équipes dépendent de ce composant ? »). Le GraphRAG extrait un graphe entités/relations des documents et le parcourt au moment de la question.

Approche pragmatique avec ce que vous avez déjà :

1. À l'ingestion, un LLM avec sortie structurée (module 2) extrait des triplets `(sujet, relation, objet)`
2. Stockage dans deux tables Postgres classiques : `entities` et `relations`
3. Un tool LangGraph (module 5) interroge ces tables en SQL (jointures récursives) pour les questions relationnelles
4. Le nœud routeur du graphe choisit : retrieval vectoriel, hybride, ou graphe

> Pour aller plus loin : l'extension **Apache AGE** ajoute le langage Cypher à Postgres. Elle est plus expérimentale (intégration LangChain limitée) — les tables relationnelles ci-dessus sont l'approche la plus robuste aujourd'hui.

## ✏️ Exercices

1. Migrer le projet vers pgvector (`VECTOR_STORE=pgvector`), ré-ingérer vos documents, vérifier que l'API répond à l'identique — comparez les traces Phoenix avant/après
2. Créer l'index HNSW et mesurer la latence de retrieval avec/sans index sur ~1000 chunks (Phoenix vous donne les timings)
3. Implémenter le retriever hybride BM25 + vectoriel avec fusion RRF, et le brancher dans le graphe — testez avec une question contenant un sigle exact absent des paraphrases
4. Remplacer `MemorySaver` par `PostgresSaver`, redémarrer l'API et prouver que la conversation survit
5. Bonus GraphRAG : pipeline d'extraction de triplets sur vos documents + un tool SQL branché dans l'agent

## 📦 Livrable (brique finale du projet)

Le projet complet et autonome :

- `docker compose up` lance **API + Postgres (pgvector + pg_search) + Phoenix**
- Vector store, recherche hybride et mémoire de conversation portés par Postgres
- README du projet : installation, exemples curl, capture des traces Phoenix

## 🎓 Conclusion du cours

Votre projet, construit brique par brique :

1. **Modules 1-2** — parler à un LLM et construire des chaînes LangChain
2. **Module 3** — ingestion : loaders, chunking, embeddings, vector store
3. **Module 4** — le cœur RAG : retrieval + génération sourcée, anti-hallucination
4. **Modules 5-6** — orchestration LangGraph : graphe auto-correctif avec mémoire
5. **Module 7** — exposition en API FastAPI avec streaming SSE
6. **Module 8** — observabilité et évaluation continue avec Arize Phoenix
7. **Module 9** — état de production unifié dans PostgreSQL

C'est exactement le socle d'un poste d'**AI Engineer**. Bonne construction ! 🚀
