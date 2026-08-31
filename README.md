# 🎓 De Zéro à une API RAG en Production

**Construire une API FastAPI de RAG avec LangChain, LangGraph et Arize Phoenix**

Ce cours vous emmène de zéro (environnement Python) jusqu'à une API REST complète capable de faire du RAG (Retrieval-Augmented Generation), orchestrée avec LangGraph et observée avec Arize Phoenix.

## 🎯 Objectif final

À la fin du cours, vous aurez construit :

- ✅ Une API **FastAPI** exposant un endpoint de question/réponse sur vos propres documents
- ✅ Un pipeline **RAG** complet (ingestion, chunking, embeddings, vector store, retrieval, génération)
- ✅ Un agent **LangGraph** capable de router, reformuler et auto-corriger ses réponses
- ✅ Une **observabilité** complète des traces LLM avec **Arize Phoenix** (traces, évaluations, coûts)
- ✅ Un état de production unifié dans **PostgreSQL** : pgvector, recherche hybride BM25, mémoire de conversation persistante

## 📚 Structure du cours

| Module | Titre | Durée estimée |
|--------|-------|---------------|
| [Module 0](module-0/README.md) | Outillage : mise, requirements.txt & uv | 2h |
| [Module 1](module-1/README.md) | Environnement & fondamentaux LLM | 2h |
| [Module 2](module-2/README.md) | LangChain : les bases (modèles, prompts, LCEL) | 3h |
| [Module 3](module-3/README.md) | Documents, embeddings & vector stores | 3h |
| [Module 4](module-4/README.md) | Premier pipeline RAG complet | 4h |
| [Module 5](module-5/README.md) | LangGraph : graphes d'états & agents | 4h |
| [Module 6](module-6/README.md) | RAG agentique avec LangGraph | 4h |
| [Module 7](module-7/README.md) | FastAPI : exposer le RAG en API | 3h |
| [Module 8](module-8/README.md) | Observabilité avec Arize Phoenix | 3h |
| [Module 9](module-9/README.md) | PostgreSQL tout-en-un : pgvector, hybride, mémoire, GraphRAG | 5h |

## 🛠 Prérequis

- Un terminal (macOS/Linux, ou WSL sous Windows) — l'installation de Python est couverte au module 0
- Bases de Python (fonctions, classes, `async`/`await` — revu au module 1)
- Une clé API LLM — gratuite via Google AI Studio (création guidée au module 0) ou Anthropic Claude
- Git et un terminal

## 🚀 Démarrage rapide

```bash
git clone <ce-repo>
cd ai_agents_with_langchain
cd module-0
# Suivre le README du module 0
```

## 🧰 Stack technique

- **Python 3.12** géré par `mise`, avec `uv` pour les dépendances (module 0)
- **Gemini** (Google AI Studio, free tier) — LLM et embeddings via `langchain-google-genai`
- **LangChain** — briques LLM : prompts, chaînes, retrievers
- **LangGraph** — orchestration d'agents par graphes d'états
- **FastAPI** — API REST asynchrone avec streaming
- **Chroma** — vector store local pour apprendre (modules 3-8)
- **PostgreSQL** — la base tout-en-un de production : pgvector, recherche hybride BM25 (ParadeDB), mémoire persistante, GraphRAG (module 9)
- **Arize Phoenix** — traces, évaluations et monitoring LLM (OpenTelemetry)

## 📖 Comment suivre ce cours : un projet fil rouge

Il n'y a **pas de projet final séparé** : le projet se construit brique par brique, un module à la fois. Le code du module N est le point de départ du module N+1, et le livrable du module 9 **est** le projet terminé.

| Module | Brique du projet construite |
|--------|------------------------------|
| 0 | Squelette du projet : mise, uv, pyproject.toml, git |
| 1 | Secrets et premier appel LLM |
| 2 | Chaînes LangChain réutilisables |
| 3 | Pipeline d'ingestion + recherche sémantique (Chroma) |
| 4 | Cœur RAG : `ask()` → réponse sourcée |
| 5 | Agent outillé avec mémoire |
| 6 | Graphe RAG auto-correctif multi-tours |
| 7 | API FastAPI : `/chat`, streaming SSE, ingestion |
| 8 | Traces et évaluations Phoenix sur l'API |
| 9 | Migration Postgres : pgvector, hybride BM25, mémoire persistante — projet final livré |

Chaque module contient :

- `README.md` — objectifs, théorie et instructions pas à pas
- Des exercices pratiques à coder vous-même
- Un **livrable** : la brique du projet que ce module ajoute
