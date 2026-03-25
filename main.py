from fastapi import FastAPI, Request, Depends, APIRouter, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, create_engine, SQLModel, select
from typing import List
import time
from contextlib import asynccontextmanager
from routers import prompts

# Import models from database.py
from db.database import PromptTemplate, PromptVersion, PromptRun

# Database setup (SQLite for local development)
sqlite_url = "sqlite:///./prompt_management.db"
engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

router = APIRouter()

app = FastAPI(
    title="Prompt Management System",
    description="API for managing prompt templates, versions, and execution logs.",
    version="1.0.0",
    lifespan=lifespan
)

# --- Middleware ---

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# --- Routers / Endpoints ---


@router.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": time.time()}


app.include_router(router)
app.include_router(prompts.router)



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)