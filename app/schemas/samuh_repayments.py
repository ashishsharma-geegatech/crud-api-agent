from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class SamuhRepaymentsBase(BaseModel):
    """Base Pydantic schema for SamuhRepayments with shared fields."""
    loan_id: UUID
    amount_paid: float = Field(..., description="Amount paid towards repayment", gt=0)
    payment_mode: Optional[str] = Field(default="CASH", max_length=20)
    collected_at: datetime


class SamuhRepaymentsCreate(SamuhRepaymentsBase):
    """Schema for creating a new SamuhRepayments record."""
    pass


class SamuhRepaymentsUpdate(BaseModel):
    """Schema for updating a SamuhRepayments record (all fields optional)."""
    loan_id: Optional[UUID] = None
    amount_paid: Optional[float] = Field(default=None, gt=0)
    payment_mode: Optional[str] = Field(default=None, max_length=20)
    collected_at: Optional[datetime] = None


class SamuhRepaymentsResponse(SamuhRepaymentsBase):
    """Schema for returning SamuhRepayments details."""
    id: UUID
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# Aliases to support both singular and plural imports
SamuhRepaymentBase = SamuhRepaymentsBase
SamuhRepaymentCreate = SamuhRepaymentsCreate
SamuhRepaymentUpdate = SamuhRepaymentsUpdate
SamuhRepaymentResponse = SamuhRepaymentsResponse
