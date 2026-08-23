from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, EmailStr
from models.user import UserModel

class UserBase(BaseModel):
    full_name: str = Field(
        min_length=3,
        max_length=255
    )
    username: str = Field(
        min_length=3,
        max_length=255,
    )
    email: EmailStr
    profile_image: str | None = None
    
    
class UserCreate(UserBase):
    password: str = Field(
        min_length=3,
        max_length=128
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = Field(
        default=None,
        min_length=3,
        max_length=255
    )
    username: str | None = Field(
        default=None,
        min_length=3,
        max_length=255
    )
    email: EmailStr | None = None
    profile_image: str | None = None
    

class UserResponse(UserBase):
    id: UUID
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"