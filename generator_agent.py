# generator_agent.py
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from schema_spec import TableSpec, ColumnSpec
from agent_tools import validate_python_code, save_code_to_file
from prompt_templates import SYSTEM_PROMPT

load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it to your .env file or environment variables."
    )

client = genai.Client()


def generate_component_with_retry(
    prompt: str,
    target_filepath: str,
    max_retries: int = 4,
    primary_model: str = "gemini-3.5-flash",
    fallback_model: str = "gemini-3.5-flash-lite",
) -> str:
    current_prompt = prompt
    models_to_try = [primary_model, fallback_model]

    for model_name in models_to_try:
        for syntax_attempt in range(3):
            response = None
            for attempt in range(max_retries):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            temperature=0.1,
                        ),
                        contents=current_prompt,
                    )
                    break
                except APIError as e:
                    if e.code == 503:
                        if attempt < max_retries - 1:
                            wait_time = (2 ** (attempt + 1))
                            print(f"503 busy on {model_name}. Retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})...")
                            time.sleep(wait_time)
                            continue
                        elif model_name != models_to_try[-1]:
                            print(f"{model_name} unavailable after {max_retries} attempts. Switching to fallback model: {fallback_model}...")
                            break
                    if model_name == models_to_try[-1] or e.code != 503:
                        raise e

            if response is None:
                # Move to the fallback model in models_to_try
                break

            code = response.text.replace("```python", "").replace("```", "").strip()

            validation = validate_python_code(code)
            if validation["valid"]:
                save_code_to_file(target_filepath, code)
                print(f" [PASS] Validated & Created: {target_filepath}")
                return code
            else:
                print(f" [RETRY {syntax_attempt + 1}] Syntax error in {target_filepath}: {validation['error']}")
                current_prompt = f"""
The following code had a Python syntax error:
Error: {validation['error']}

Original Code:
{code}

Fix all syntax errors and regenerate the complete, clean code.
"""

    raise RuntimeError(f"Failed to generate valid code for {target_filepath} after trying models: {models_to_try}")


def register_router_in_v1(table_name: str, project_root: str):
    """Automatically registers new table endpoint router in app/api/v1/router.py so it shows in docs."""
    router_file = os.path.join(project_root, "app", "api", "v1", "router.py")
    if not os.path.exists(router_file):
        return

    with open(router_file, "r", encoding="utf-8") as f:
        content = f.read()

    import_line = f"from app.api.v1.endpoints import {table_name}"
    include_line = f"api_router.include_router({table_name}.router)"

    if import_line not in content:
        if "api_router = APIRouter()" in content:
            content = content.replace("api_router = APIRouter()", f"{import_line}\napi_router = APIRouter()")
        else:
            content = f"{import_line}\n" + content

    if include_line not in content:
        content = content.strip() + f"\n{include_line}\n"

    with open(router_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f" [ROUTER] Registered {table_name} router in {router_file}")


def run_crud_generator(spec: TableSpec, project_root: str):
    print(f"\n Generating CRUD for: {spec.class_name} ({spec.table_name})...")

    # 1. Generate Pydantic Schemas
    schema_prompt = f"""
Create Pydantic V2 schemas for entity '{spec.class_name}'.
Table Name: '{spec.table_name}'
Columns: {spec.model_dump_json(indent=2)}

Output classes:
- {spec.class_name}Base
- {spec.class_name}Create (inherits Base)
- {spec.class_name}Update (all fields Optional)
- {spec.class_name}Response (inherits Base, adds ID, created_at, model_config)
"""
    schema_path = os.path.join(
        project_root, "app", "schemas", f"{spec.table_name}.py"
    )
    generate_component_with_retry(schema_prompt, schema_path)

    # 2. Generate SQLAlchemy ORM Model
    model_prompt = f"""
Create an Async SQLAlchemy 2.0 Model class '{spec.class_name}' for table '{spec.table_name}'.
Inherit from `app.db.base.Base` and `app.db.base.TimestampMixin`.
Columns: {spec.model_dump_json(indent=2)}
"""
    model_path = os.path.join(
        project_root, "app", "models", f"{spec.table_name}.py"
    )
    generate_component_with_retry(model_prompt, model_path)

    # 3. Generate FastAPI Router Endpoints
    router_prompt = f"""
Create a FastAPI async APIRouter for '{spec.class_name}'.
- Router prefix: "/{spec.table_name.replace('_', '-')}"
- Tags: ["{spec.class_name}"]
- Schemas are at: app.schemas.{spec.table_name}
- Model is at: app.models.{spec.table_name}
- DB dependency is: `get_db` from `app.api.deps`

Implement:
1. POST / (Create)
2. GET / (List with skip/limit pagination)
3. GET /{{id}} (Get by ID)
4. PUT /{{id}} (Full update)
5. DELETE /{{id}} (Delete)
"""
    router_path = os.path.join(
        project_root, "app", "api", "v1", "endpoints", f"{spec.table_name}.py"
    )
    generate_component_with_retry(router_prompt, router_path)

    # 4. Auto-register in v1 router
    try:
        register_router_in_v1(spec.table_name, project_root)
    except Exception as e:
        print(f"Warning: could not auto-register router in v1: {e}")


# --- Example Run ---
"""if __name__ == "__main__":
    sample_table = TableSpec(
        table_name="samuh_center_codes",
        class_name="SamuhCenter",
        columns=[
            ColumnSpec(
                name="id",
                type="uuid",
                primary_key=True,
                description="Primary key UUID",
            ),
            ColumnSpec(
                name="center_name",
                type="str",
                nullable=False,
                description="Center Title",
            ),
            ColumnSpec(
                name="center_code",
                type="str",
                nullable=False,
                description="Unique identifier string",
            ),
            ColumnSpec(
                name="max_members",
                type="int",
                default="30",
                description="Max borrower capacity",
            ),
            ColumnSpec(
                name="is_active",
                type="bool",
                default="True",
                description="Active status",
            ),
        ],
    )

    # Point to your local project directory
    run_crud_generator(
        sample_table, project_root="C:\\ashish-sharma\\crud-agent"
    )"""
