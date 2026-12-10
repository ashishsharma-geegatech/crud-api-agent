from typing import List, Optional
from pydantic import BaseModel


class ColumnSpec(BaseModel):
    name: str
    type: str  # e.g., "str", "int", "float", "datetime", "bool", "uuid"
    primary_key: bool = False
    nullable: bool = True
    default: Optional[str] = None
    description: Optional[str] = None


class TableSpec(BaseModel):
    table_name: str  # e.g., "database table name"
    class_name: str  # e.g., "ClassName accroding to table name"
    columns: List[ColumnSpec]