from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.samuh_repayments import SamuhRepayment
from app.schemas.samuh_repayments import (
    SamuhRepaymentCreate,
    SamuhRepaymentResponse,
    SamuhRepaymentUpdate,
)

router = APIRouter(
    prefix="/samuh-repayments",
    tags=["SamuhRepayments"],
)


@router.post(
    "/",
    response_model=SamuhRepaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new Samuh repayment",
)
async def create_samuh_repayment(
    repayment_in: SamuhRepaymentCreate,
    db: AsyncSession = Depends(get_db),
) -> SamuhRepayment:
    """Create a new Samuh repayment record."""
    db_obj = SamuhRepayment(**repayment_in.model_dump())
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj


@router.get(
    "/",
    response_model=List[SamuhRepaymentResponse],
    status_code=status.HTTP_200_OK,
    summary="List Samuh repayments with pagination",
)
async def list_samuh_repayments(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of records to return"),
    db: AsyncSession = Depends(get_db),
) -> List[SamuhRepayment]:
    """Retrieve a paginated list of Samuh repayments."""
    stmt = select(SamuhRepayment).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get(
    "/{repayment_id}",
    response_model=SamuhRepaymentResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a Samuh repayment by ID",
)
async def get_samuh_repayment(
    repayment_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> SamuhRepayment:
    """Retrieve details of a specific Samuh repayment by ID."""
    stmt = select(SamuhRepayment).where(SamuhRepayment.id == repayment_id)
    result = await db.execute(stmt)
    db_obj = result.scalar_one_or_none()

    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Samuh repayment record not found",
        )

    return db_obj


@router.put(
    "/{repayment_id}",
    response_model=SamuhRepaymentResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a Samuh repayment",
)
async def update_samuh_repayment(
    repayment_id: UUID,
    repayment_in: SamuhRepaymentUpdate,
    db: AsyncSession = Depends(get_db),
) -> SamuhRepayment:
    """Update fields of an existing Samuh repayment record."""
    stmt = select(SamuhRepayment).where(SamuhRepayment.id == repayment_id)
    result = await db.execute(stmt)
    db_obj = result.scalar_one_or_none()

    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Samuh repayment record not found",
        )

    update_data = repayment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_obj, field, value)

    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj


@router.delete(
    "/{repayment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a Samuh repayment",
)
async def delete_samuh_repayment(
    repayment_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a Samuh repayment record by ID."""
    stmt = select(SamuhRepayment).where(SamuhRepayment.id == repayment_id)
    result = await db.execute(stmt)
    db_obj = result.scalar_one_or_none()

    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Samuh repayment record not found",
        )

    await db.delete(db_obj)
    await db.commit()
