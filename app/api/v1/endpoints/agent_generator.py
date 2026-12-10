import os
import time
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.genai.errors import APIError

from schema_spec import TableSpec
from generator_agent import run_crud_generator

load_dotenv()

router = APIRouter(prefix="/agent", tags=["Agent Generator"])

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it to your .env file or environment variables."
    )

client = genai.Client(api_key=api_key)


class GenerateRequest(BaseModel):
    prompt: str


def generate_content_with_fallback(
    client, contents, config, primary_model="gemini-3.5-flash", fallback_model="gemini-3.5-flash-lite", max_retries=3
):
    """Retries on 503 high-demand errors, then falls back to an alternate model if still unavailable."""
    models_to_try = [primary_model, fallback_model]

    for model_name in models_to_try:
        for attempt in range(max_retries):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
            except APIError as e:
                if e.code == 503 and attempt < max_retries - 1:
                    wait_time = (2 ** attempt) + 1
                    print(f"503 on {model_name}. Retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})...")
                    time.sleep(wait_time)
                else:
                    if model_name == models_to_try[-1]:
                        raise e
                    print(f"{model_name} unavailable. Switching to fallback model: {fallback_model}...")
                    break


@router.post("/generate-crud", status_code=status.HTTP_200_OK)
async def generate_crud_from_browser(payload: GenerateRequest):
    if not payload.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt/schema cannot be empty")

    parse_prompt = f"""
    Parse the following SQL DDL or user text description into a TableSpec JSON object:
    {payload.prompt}
    """

    try:
        response = generate_content_with_fallback(
            client=client,
            contents=parse_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TableSpec,
            ),
        )
        table_spec = TableSpec.model_validate_json(response.text)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse table schema: {str(e)}")

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    try:
        run_crud_generator(table_spec, project_root=project_root)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Code generation error: {str(e)}")

    return {
        "status": "success",
        "table_name": table_spec.table_name,
        "class_name": table_spec.class_name,
        "target_project": project_root,
        "generated_files": [
            f"app/models/{table_spec.table_name}.py",
            f"app/schemas/{table_spec.table_name}.py",
            f"app/api/v1/endpoints/{table_spec.table_name}.py"
        ]
    }
