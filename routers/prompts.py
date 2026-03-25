import time
import asyncio
import os
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from db.database import get_session, PromptTemplate, PromptVersion, PromptRun
from schemas.prompt_models import (
    PromptTemplateCreate, PromptTemplateRead,
    PromptVersionCreate, PromptVersionRead, 
    PromptRunCreate, PromptRunRead,
    PromptComparisonResponse, CompareRequest
)
from services.template_engine import fill_template
from google import genai
from google.genai import types

from services.utils import get_summary
from services.gemini import call_gemini_api, GEMINI_MODEL_ID


router = APIRouter(prefix="/api/prompts", tags=["Prompts"])



# --- Template Endpoints ---

@router.get("/templates", response_model=List[PromptTemplateRead])
async def list_templates(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PromptTemplate))
    return result.scalars().all()
    
@router.post("/templates", response_model=PromptTemplateRead)
async def create_template(template: PromptTemplateCreate, session: AsyncSession = Depends(get_session)):
    db_template = PromptTemplate.model_validate(template)
    session.add(db_template)
    await session.commit()
    await session.refresh(db_template)
    return db_template

# --- Version Endpoints ---

@router.post("/versions", response_model=PromptVersionRead)
async def create_version(version: PromptVersionCreate, session: AsyncSession = Depends(get_session)):
    db_version = PromptVersion.model_validate(version)
    session.add(db_version)
    await session.commit()
    await session.refresh(db_version)
    return db_version

@router.get("/versions", response_model=List[PromptVersionRead])
async def list_versions(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PromptVersion))
    return result.scalars().all()

@router.get("/versions/{template_id}", response_model=List[PromptVersionRead])
async def get_versions(template_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PromptVersion).where(PromptVersion.template_id == template_id))
    return result.scalars().all()

# --- Run Endpoints ---

@router.post("/runs", response_model=PromptRunRead)
async def log_run(run: PromptRunCreate, session: AsyncSession = Depends(get_session)):
    # 1. Fetch the version from DB
    result = await session.execute(select(PromptVersion).where(PromptVersion.id == run.version_id))
    version_record = result.scalar_one_or_none()
    if not version_record:
        raise HTTPException(status_code=404, detail="Prompt version not found")

    # 2. Fill templates
    filled_system_prompt = fill_template(version_record.system_prompt, run.field_values)
    filled_user_prompt = fill_template(version_record.user_template, run.field_values)

    # 3. Call Gemini API
    
    start_time = time.perf_counter()
    try:
        api_response = await call_gemini_api(
            contents=filled_user_prompt,
            system_instruction=filled_system_prompt,
            temperature=0.2            
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI API Error: {str(e)}")
    
    latency_ms = int((time.perf_counter() - start_time) * 1000)

    # 4. Prepare DB model
    db_run = PromptRun(
        version_id=run.version_id,
        filled_prompt=filled_user_prompt,
        field_values=run.field_values,
        response=api_response["response"].text,
        model_used=GEMINI_MODEL_ID,
        input_tokens=api_response["response"].usage_metadata.prompt_token_count,
        output_tokens=api_response["response"].usage_metadata.candidates_token_count,
        latency_ms=api_response["latency"]
    )

    session.add(db_run)
    await session.commit()
    await session.refresh(db_run)
    return db_run



@router.get("/runs", response_model=List[PromptRunRead])
async def list_runs(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PromptRun))
    return result.scalars().all()

# --- Comparison Endpoints ---

@router.post("/compare", response_model=PromptComparisonResponse)
async def compare_versions(compare_request: CompareRequest, session: AsyncSession = Depends(get_session)):
    v1 = await session.get(PromptVersion, compare_request.version_id_1) 
    v2 = await session.get(PromptVersion, compare_request.version_id_2)
    
    if not v1 or not v2:
        raise HTTPException(status_code=404, detail="One or both versions not found")


    version_1_llm_response = call_gemini_api(
        contents=v1.user_template,
        system_instruction=v1.system_prompt,
        temperature=0.2
    )
    version_2_llm_response = call_gemini_api(
        contents=v2.user_template,
        system_instruction=v2.system_prompt,
        temperature=0.2
    )

    api_calls = await asyncio.gather(version_1_llm_response, version_2_llm_response)


    summary_1 = get_summary(v1, api_calls[0])
    summary_2 = get_summary(v2, api_calls[1])

    return PromptComparisonResponse(
        is_different=summary_1.response != summary_2.response,
        version_1=summary_1,
        version_2=summary_2
    )
