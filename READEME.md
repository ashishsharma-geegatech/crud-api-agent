NVIDIA Password:- Qwertyasd@123
NVIDIA APIKEY :- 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

# create folder
mkdir crud-agent
cd crud-agent

# Install vertual envirment
python -m venv venv

# Start service command
.\venv\Scripts\activate   # On Windows

# Install dependencies
pip install pydantic fastapi sqlalchemy google-genai uvicorn

# Start the FastAPI backend:
uvicorn app.main:app --reload


# Normal promt
create table name Users. column name id(primary key), name, email, password, created_at, updated_at

# New Task
# 1. migrtae after succesfully create table

# Flow Diagram
[User Input: Schema / SQL / Fields]
                 │
                 ▼
  ┌──────────────────────────────┐
  │      1. Schema Parser        │ ── Extracts table names, columns, datatypes, PKs, nullability
  └──────────────┬───────────────┘
                 │
                 ▼
  ┌──────────────────────────────┐
  │     2. LLM Reasoning Agent   │ ── Plans required files (Model, Schema, Router, Service)
  └──────────────┬───────────────┘
                 │
       Tool Calls / ReAct Loop
       ├─► generate_pydantic_schema()
       ├─► generate_sqlalchemy_model()
       ├─► generate_crud_service()
       ├─► generate_fastapi_router()
       │
                 ▼
  ┌──────────────────────────────┐
  │   3. Syntax & AST Validator  │ ── Parses Python AST to verify no syntax/import errors
  │      (Self-Correction Loop)  │ ── If error: feeds trace back to LLM to auto-fix
  └──────────────┬───────────────┘
                 │ (Passed)
                 ▼
  ┌──────────────────────────────┐
  │       4. Disk Writer         │ ── Writes to app/models/, app/schemas/, app/api/v1/...
  └──────────────────────────────┘