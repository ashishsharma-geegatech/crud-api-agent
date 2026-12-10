import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, String, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class SamuhRepayments(Base, TimestampMixin):
    __tablename__ = "samuh_repayments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    loan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )
    amount_paid: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )
    payment_mode: Mapped[Optional[str]] = mapped_column(
        String(20),
        default="CASH",
        nullable=True,
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )


# Alias to support both singular and plural imports
SamuhRepayment = SamuhRepayments
