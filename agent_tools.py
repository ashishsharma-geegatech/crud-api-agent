# File to check the validation
# Tools to validate syntax so it can catch errors autonomously.
import ast
import os
from typing import Dict, Any


def validate_python_code(code: str) -> Dict[str, Any]:
    """Validates if code contains valid Python syntax via Abstract Syntax Tree."""
    try:
        ast.parse(code)
        return {"valid": True, "error": None}
    except SyntaxError as e:
        return {
            "valid": False,
            "error": f"SyntaxError at line {e.lineno}, offset {e.offset}: {e.msg}",
        }


def save_code_to_file(filepath: str, code: str) -> str:
    """Saves valid code to a specific filepath in the project."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(code.strip() + "\n")
    return f"File successfully written to: {filepath}"