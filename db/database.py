"""
Database schema definitions for the Prompt Management System using SQLModel.
Includes templates, versioning, and execution logs.
"""
from typing import Optional, List, Dict, Any, Annotated
from datetime import datetime
from sqlmodel import SQLModel, Field, create_engine, Session, JSON, Column

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


# 1. Ensure your URL uses aiosqlite
sqlite_url = "sqlite+aiosqlite:///./prompt_management.db"

# 2. Use create_async_engine
engine = create_async_engine(sqlite_url, echo=True)

# 3. Use an Async session maker
async_session_maker = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# 4. Use 'async def' and 'async with'
async def get_session():
    async with async_session_maker() as session:
        yield session


PrimaryKey = Annotated[Optional[int], Field(default=None, primary_key=True)]


class PromptTemplate(SQLModel, table=True):
    """Represents a high-level prompt category or use case."""
    id: PrimaryKey
    name: Annotated[str, Field(index=True)]
    category: str
    description: Optional[str] = None

class PromptVersion(SQLModel, table=True):
    """Represents a specific iteration of a prompt template with its system and user instructions."""
    id: PrimaryKey
    template_id: Annotated[int, Field(foreign_key="prompttemplate.id")]
    version: str
    label: Optional[str] = None
    system_prompt: str
    user_template: str
    variables: Annotated[Dict[str, Any], Field(default={}, sa_column=Column(JSON))]
    change_notes: Optional[str] = None
    created_at: Annotated[datetime, Field(default_factory=datetime.utcnow)]

class PromptRun(SQLModel, table=True):
    """Records the execution details and results of a specific prompt version."""
    id: PrimaryKey
    version_id: Annotated[int, Field(foreign_key="promptversion.id")]
    filled_prompt: str
    field_values: Annotated[Dict[str, Any], Field(default={}, sa_column=Column(JSON))]
    response: Optional[str] = None
    model_used: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    created_at: Annotated[datetime, Field(default_factory=datetime.utcnow)]
