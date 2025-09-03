import enum
from datetime import datetime
from pydantic import BaseModel

class UserRole(str, enum.Enum):
    STUDENT = "STUDENT"
    TEACHER = "TEACHER"
    ADMIN = "ADMIN"

class Semester(str, enum.Enum):
    GANJIL = "GANJIL"
    GENAP = "GENAP"

class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime

class ResponseMessage(BaseModel):
    message: str