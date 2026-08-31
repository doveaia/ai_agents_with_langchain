# Module 7 — FastAPI : exposer le RAG en API

## 🎯 Objectifs

À la fin de ce module, vous saurez :

- [ ] Créer une application FastAPI structurée (routers, schémas Pydantic, lifespan)
- [ ] Exposer le graphe RAG via `POST /chat` (réponse + sources)
- [ ] Streamer la réponse en **SSE** (Server-Sent Events)
- [ ] Gérer les sessions de conversation via le `thread_id` LangGraph
- [ ] Ajouter un endpoint d'ingestion de documents (`POST /documents`)
- [ ] Tester l'API avec `pytest` et `httpx`

## 📖 Contenu

### 1. Installation

```bash
uv add "fastapi[standard]" uvicorn
uv add --dev pytest httpx
```

### 2. Structure du projet

```
app/
├── main.py          # création de l'app, lifespan (chargement du graphe RAG)
├── schemas.py       # modèles Pydantic (requêtes/réponses)
├── routers/
│   ├── chat.py      # POST /chat, POST /chat/stream
│   └── documents.py # POST /documents (upload + ingestion)
└── rag/             # le code des modules 3-6
```

### 3. Schémas

```python
from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
    session_id: str  # devient le thread_id LangGraph

class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    session_id: str
```

### 4. Endpoint de chat

```python
from fastapi import APIRouter

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    config = {"configurable": {"thread_id": req.session_id}}
    result = await rag_app.ainvoke({"question": req.question, "attempts": 0}, config)
    return ChatResponse(
        answer=result["answer"],
        sources=[d.metadata.get("source", "?") for d in result["documents"]],
        session_id=req.session_id,
    )
```

### 5. Streaming SSE

```python
from fastapi.responses import StreamingResponse

@router.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    async def gen():
        config = {"configurable": {"thread_id": req.session_id}}
        async for msg, _ in rag_app.astream(
            {"question": req.question, "attempts": 0}, config, stream_mode="messages"
        ):
            if msg.content:
                yield f"data: {msg.content}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")
```

### 6. Lancer et tester

```bash
uv run fastapi dev app/main.py
# Swagger UI : http://localhost:8000/docs

curl -X POST localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quelle est la politique de congés ?", "session_id": "demo"}'
```

## ✏️ Exercices

1. Implémenter `/chat` et `/chat/stream` sur votre graphe du module 6
2. Implémenter `POST /documents` : upload d'un PDF → ingestion dans Chroma → nombre de chunks créés
3. Ajouter `GET /health` et la gestion d'erreurs (429/500 du fournisseur LLM → réponse propre)
4. Écrire 3 tests pytest : réponse OK, question hors périmètre, mémoire de session

## 📦 Livrable

Une API FastAPI complète et testée exposant le RAG agentique, avec streaming et ingestion à chaud.

## ➡️ Module suivant

[Module 8 — Observabilité avec Arize Phoenix](../module-8/README.md)
