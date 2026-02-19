from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from routers import documents, chat
from services import vector_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure Qdrant collection exists on startup
    try:
        vector_service.ensure_collection()
        print("✅ Qdrant collection ready.")
    except Exception as e:
        print(f"⚠️  Could not connect to Qdrant on startup: {e}")
    yield


app = FastAPI(
    title="AI Knowledge Base API",
    description="RAG-powered document Q&A backend using FastAPI, Qdrant, and Google Gemini.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/", tags=["health"])
async def root():
    return {"status": "ok", "message": "AI Knowledge Base API is running."}


@app.get("/health", tags=["health"])
async def health():
    return {"status": "healthy"}
