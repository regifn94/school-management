from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base
from app.schemas.common import UserRole

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    student_id = Column(String(20), unique=True, nullable=True)
    teacher_id = Column(String(20), unique=True, nullable=True)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    grades_as_student = relationship("Grade", foreign_keys="Grade.student_id", back_populates="student")
    grades_as_teacher = relationship("Grade", foreign_keys="Grade.teacher_id", back_populates="teacher")