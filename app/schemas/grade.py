# Add these schemas to your grade schema file

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, validator

from app.schemas.common import Semester

class GradeBase(BaseModel):
    student_id: int
    subject_id: int
    semester: Semester
    academic_year: str
    tugas: float = Field(..., ge=0, le=100, description="Assignment score (0-100)")
    uts: float = Field(..., ge=0, le=100, description="Midterm score (0-100)")
    uas: float = Field(..., ge=0, le=100, description="Final exam score (0-100)")

class GradeCreate(GradeBase):
    pass

class GradeUpdate(BaseModel):
    student_id: Optional[int] = None
    subject_id: Optional[int] = None
    semester: Optional[Semester] = None
    academic_year: Optional[str] = None
    tugas: Optional[float] = Field(None, ge=0, le=100)
    uts: Optional[float] = Field(None, ge=0, le=100)
    uas: Optional[float] = Field(None, ge=0, le=100)

class GradeResponse(GradeBase):
    id: int
    student_name: str
    subject_name: str
    subject_code: str
    teacher_id: int
    teacher_name: str
    final_score: float
    grade_letter: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class RaportResponse(BaseModel):
    student_id: int
    student_name: str
    student_number: str
    semester: Semester
    academic_year: str
    grades: List[GradeResponse]
    total_subjects: int
    average_score: float

    class Config:
        from_attributes = True