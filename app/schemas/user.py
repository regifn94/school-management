from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr
from app.schemas.common import UserRole, TimestampMixin

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.STUDENT

class UserCreate(UserBase):
    password: str
    student_id: Optional[str] = None
    teacher_id: Optional[str] = None

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    student_id: Optional[str] = None
    teacher_id: Optional[str] = None
    is_active: Optional[int] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(UserBase, TimestampMixin):
    id: int
    student_id: Optional[str]
    teacher_id: Optional[str]
    is_active: int

    class Config:
        from_attributes = True

class UserInDB(UserResponse):
    hashed_password: str