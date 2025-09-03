from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.schemas.common import Semester, TimestampMixin

class GradeBase(BaseModel):
    student_id: int
    subject_id: int
    semester: Semester
    academic_year: str

class GradeCreate(GradeBase):
    tugas: float = Field(ge=0, le=100)
    uts: float = Field(ge=0, le=100)
    uas: float = Field(ge=0, le=100)

class GradeUpdate(BaseModel):
    tugas: Optional[float] = Field(None, ge=0, le=100)
    uts: Optional[float] = Field(None, ge=0, le=100)
    uas: Optional[float] = Field(None, ge=0, le=100)

class GradeResponse(GradeBase, TimestampMixin):
    id: int
    teacher_id: int
    student_name: str
    teacher_name: str
    subject_name: str
    subject_code: str
    tugas: float
    uts: float
    uas: float
    final_score: float
    grade_letter: Optional[str]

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