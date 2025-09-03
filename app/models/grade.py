from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base
from app.schemas.common import Semester

class Grade(Base):
    __tablename__ = "grades"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    semester = Column(Enum(Semester), nullable=False)
    academic_year = Column(String(20), nullable=False)
    
    # Nilai komponen
    tugas = Column(Float, default=0.0)
    uts = Column(Float, default=0.0)
    uas = Column(Float, default=0.0)
    final_score = Column(Float, default=0.0)
    grade_letter = Column(String(2))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("User", foreign_keys=[student_id], back_populates="grades_as_student")
    teacher = relationship("User", foreign_keys=[teacher_id], back_populates="grades_as_teacher")
    subject = relationship("Subject", back_populates="grades")