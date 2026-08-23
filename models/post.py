from datetime import datetime

from uuid import UUID, uuid4

from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import UserModel


class PostModel(Base):
    __tablename__ = "posts"
    
    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key= True,
        default=uuid4
    )
    author_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    author: Mapped["UserModel"] = relationship(
        back_populates="posts"
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )
    slug: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    image_url: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )
    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )