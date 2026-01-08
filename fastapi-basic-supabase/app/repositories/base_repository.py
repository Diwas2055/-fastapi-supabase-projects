from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, and_, or_
from sqlalchemy.orm import selectinload
from typing import Generic, TypeVar, Optional, List, Dict, Any, Type
from abc import ABC, abstractmethod

from app.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType], ABC):
    """Base repository with common CRUD operations."""

    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    async def create(
        self, obj_in: Dict[str, Any], created_by: Optional[str] = None
    ) -> ModelType:
        """Create a new record."""
        if created_by:
            obj_in["created_by"] = created_by

        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj

    async def get(self, id: str) -> Optional[ModelType]:
        """Get a record by ID."""
        stmt = select(self.model).where(
            and_(self.model.id == id, self.model.is_deleted == False)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
        order_desc: bool = False,
    ) -> List[ModelType]:
        """Get multiple records with filtering and pagination."""
        stmt = select(self.model).where(self.model.is_deleted == False)

        # Apply filters
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    stmt = stmt.where(getattr(self.model, key) == value)

        # Apply ordering
        if order_by and hasattr(self.model, order_by):
            order_column = getattr(self.model, order_by)
            if order_desc:
                stmt = stmt.order_by(order_column.desc())
            else:
                stmt = stmt.order_by(order_column)

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update(
        self, id: str, obj_in: Dict[str, Any], updated_by: Optional[str] = None
    ) -> Optional[ModelType]:
        """Update a record."""
        if updated_by:
            obj_in["updated_by"] = updated_by

        stmt = (
            update(self.model)
            .where(and_(self.model.id == id, self.model.is_deleted == False))
            .values(**obj_in)
            .returning(self.model)
        )

        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.scalar_one_or_none()

    async def delete(self, id: str, soft_delete: bool = True) -> bool:
        """Delete a record (soft delete by default)."""
        if soft_delete:
            stmt = (
                update(self.model)
                .where(and_(self.model.id == id, self.model.is_deleted == False))
                .values(is_deleted=True)
            )
        else:
            stmt = delete(self.model).where(self.model.id == id)

        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0

    async def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count records with optional filters."""
        stmt = select(func.count(self.model.id)).where(self.model.is_deleted == False)

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    stmt = stmt.where(getattr(self.model, key) == value)

        result = await self.db.execute(stmt)
        return result.scalar()

    async def exists(self, id: str) -> bool:
        """Check if a record exists."""
        stmt = select(func.count(self.model.id)).where(
            and_(self.model.id == id, self.model.is_deleted == False)
        )
        result = await self.db.execute(stmt)
        return result.scalar() > 0
