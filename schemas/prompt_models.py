from pydantic import BaseModel, model_validator
from typing import Optional, List, Dict, Any, Self
from datetime import datetime

# --- Template Schemas ---

class PromptTemplateBase(BaseModel):
    name: str
    category: str
    description: Optional[str] = None

class PromptTemplateCreate(PromptTemplateBase):
    pass

class PromptTemplateRead(PromptTemplateBase):
    id: int

    class Config:
        from_attributes = True

# --- Version Schemas ---

class PromptVersionBase(BaseModel):
    template_id: int
    version: str
    label: Optional[str] = None
    system_prompt: str
    user_template: str
    variables: Dict[str, Any] = {}
    change_notes: Optional[str] = None

class PromptVersionCreate(PromptVersionBase):
    pass

class PromptVersionRead(PromptVersionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Run Schemas ---

class PromptRunBase(BaseModel):
    version_id: int
    field_values: Dict[str, Any] = {}
    filled_prompt: Optional[str] = None


class PromptRunCreate(PromptRunBase):
    pass


class PromptRunRead(PromptRunBase):
    id: int
    created_at: datetime
    response: str
    model_used: str
    input_tokens: float
    output_tokens: float
    latency_ms: float


# --- Comparison Schemas ---

class CompareRequest(BaseModel):
    version_id_1: int
    version_id_2: int
    field_values: Dict[str, Any]

class VersionSummary(BaseModel):
    id: int
    version: str
    response: str
    latency: float
    model: str
    token_consumed: str

    
class PromptComparisonResponse(BaseModel):
    version_1: VersionSummary
    version_2: VersionSummary
    is_different: bool
