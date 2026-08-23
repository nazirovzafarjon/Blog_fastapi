from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PostBase(BaseModel):
    title: str = Field(min_length=5, max_length=255)
    content: str = Field(min_length=20, max_length=10000)
    image_url: str | None = None
    
    
class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    image_url: str | None = None
    
    
class PostResponse(PostBase):
    id: UUID
    author_id: UUID
    is_published: bool
    is_archived: bool
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)