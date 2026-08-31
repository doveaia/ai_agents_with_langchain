# Module 3 — Documents, embeddings & vector stores

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Charger des documents (PDF, Markdown, HTML, web) avec les *document loaders*
- [ ] Découper les documents en *chunks* pertinents (`RecursiveCharacterTextSplitter`)
- [ ] Expliquer ce qu'est un embedding et la similarité cosinus
- [ ] Indexer des chunks dans un vector store (**Chroma**)
- [ ] Faire une recherche sémantique et interpréter les scores

## 📖 Contenu

### 1. Installation

```bash
uv add langchain-community langchain-chroma langchain-text-splitters pypdf
# Embeddings : Gemini (free tier, même clé GOOGLE_API_KEY que le module 1)
# langchain-google-genai est déjà installé
# alternative 100% locale : uv add langchain-huggingface sentence-transformers
```

### 2. Charger des documents

```python
from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader

docs = PyPDFLoader("data/rapport.pdf").load()
# Chaque Document a .page_content (texte) et .metadata (source, page…)
```

### 3. Chunking

Pourquoi découper ? Les embeddings capturent mal les textes trop longs, et on veut n'injecter dans le prompt **que** les passages pertinents.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,      # caractères par chunk
    chunk_overlap=200,    # chevauchement pour ne pas couper le contexte
)
chunks = splitter.split_documents(docs)
```

Règle pratique : commencez avec 1000/200, puis ajustez en mesurant la qualité du retrieval (module 8).

### 4. Embeddings

Un embedding transforme un texte en vecteur numérique : deux textes proches en **sens** ont des vecteurs proches en **distance**. C'est le moteur de la recherche sémantique.

```python
from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vec = embeddings.embed_query("politique de congés")
print(len(vec))  # dimension du vecteur
```

### 5. Vector store avec Chroma

```python
from langchain_chroma import Chroma

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db",
)

# Recherche sémantique
results = vectorstore.similarity_search_with_score("Quelle est la politique de congés ?", k=4)
for doc, score in results:
    print(f"[{score:.3f}] {doc.page_content[:100]}")
```

> 💡 **Et en production ?** Chroma est parfait pour apprendre et prototyper — zéro infra, un simple dossier local. En production, on utilisera **PostgreSQL** (pgvector, recherche hybride, graphe…) : c'est tout l'objet du [module 9](../module-9/README.md), où vous migrerez le projet vers Postgres. Grâce à l'interface commune `VectorStore` de LangChain, ce sera un changement minime dans le code.

## ✏️ Exercices

1. Construire un script `ingest.py` : charger 2-3 PDF de votre choix → chunker → indexer dans Chroma
2. Écrire un script `search.py` : requête utilisateur → top 4 chunks avec scores
3. Expérimenter : refaire l'indexation avec `chunk_size=300` puis `3000`, comparer la pertinence des résultats

## 📦 Livrable (brique du projet)

Un pipeline d'ingestion (`ingest.py`) et de recherche (`search.py`) fonctionnel sur vos propres documents, avec une base Chroma persistée. C'est la couche « connaissance » du projet : le module 4 branchera le LLM dessus.

## ➡️ Module suivant

[Module 4 — Premier pipeline RAG complet](../module-4/README.md)
