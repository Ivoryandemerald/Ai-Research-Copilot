from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from bhashasentry.pipeline import BhashaSentryPipeline
from bhashasentry.data.dataset_loader import DatasetLoader
from bhashasentry.config import SupportedLanguage, LANGUAGE_METADATA
from bhashasentry.core.types import AuditTrace

app = FastAPI(
    title="BhashaSentry Research API",
    description="Multilingual Evidence Reliability & Cross-Lingual Hallucination Detection in RAG",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = BhashaSentryPipeline()
loader = DatasetLoader()
passages = loader.load_passages()
pipeline.index_knowledge_base(passages)

class QueryRequest(BaseModel):
    query: str = Field(..., description="User query in any of 11 supported languages")
    language: Optional[str] = Field(None, description="Optional ISO code (e.g. te, ta, hi, en)")

class HealthResponse(BaseModel):
    status: str
    version: str
    supported_languages: int
    indexed_documents: int

@app.get("/health", response_model=HealthResponse)
def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "supported_languages": len(LANGUAGE_METADATA),
        "indexed_documents": len(passages)
    }

@app.get("/api/v1/languages")
def get_supported_languages():
    return {
        "languages": [
            {
                "code": k.value,
                "name": v["name"],
                "family": v["family"].value,
                "script": v["script"],
                "resource_level": v["resource_level"]
            }
            for k, v in LANGUAGE_METADATA.items()
        ]
    }

@app.post("/api/v1/query")
def process_query_endpoint(req: QueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
        
    lang = SupportedLanguage(req.language) if req.language else None
    trace = pipeline.process_query(req.query, lang)
    return trace.model_dump()
