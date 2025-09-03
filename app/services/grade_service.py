from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from app.models.grade import Grade
from app.models.user import User
from app.models.subject import Subject
from app.schemas.grade import GradeCreate, GradeUpdate, GradeResponse
from app.schemas.common import UserRole, Semester
from app.services.user_service import get_user_by_id
from app.services.subject_service import get_subject_by_id

def calculate_final_score_and_grade(tugas: float, uts: float, uas: float) -> tuple[float, str]:
    """Calculate final score and grade letter based on components"""
    # Bobot: Tugas 30%, UTS 30%, UAS 40%
    final_score = (tugas * 0.3) + (uts * 0.3) + (uas * 0.4)
    
    if final_score >= 85:
        grade_letter = "A"
    elif final_score >= 80:
        grade_letter = "B+"
    elif final_score >= 75:
        grade_letter = "B"
    elif final_score >= 70:
        grade_letter = "C+"
    elif final_score >= 65:
        grade_letter = "C"
    elif final_score >= 50:
        grade_letter = "D"
    else:
        grade_letter = "E"
    
    return round(final_score, 2), grade_letter

def get_grade_by_id(db: Session, grade_id: int) -> Optional[Grade]:
    return db.query(Grade).filter(Grade.id == grade_id).first()

def get_grades(
    db: Session,
    student_id: Optional[int] = None,
    teacher_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    semester: Optional[Semester] = None,
    academic_year: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Grade]:
    query = db.query(Grade)
    
    if student_id:
        query = query.filter(Grade.student_id == student_id)
    if teacher_id:
        query = query.filter(Grade.teacher_id == teacher_id)
    if subject_id:
        query = query.filter(Grade.subject_id == subject_id)
    if semester:
        query = query.filter(Grade.semester == semester)
    if academic_year:
        query = query.filter(Grade.academic_year == academic_year)
    
    return query.offset(skip).limit(limit).all()

def create_grade(db: Session, grade: GradeCreate, teacher_id: int) -> Grade:
    # Verify student exists and has STUDENT role
    student = get_user_by_id(db, grade.student_id)
    if not student or student.role != UserRole.STUDENT:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Verify subject exists
    subject = get_subject_by_id(db, grade.subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    
    # Check if grade already exists
    existing_grade = db.query(Grade).filter(
        Grade.student_id == grade.student_id,
        Grade.subject_id == grade.subject_id,
        Grade.semester == grade.semester,
        Grade.academic_year == grade.academic_year
    ).first()
    
    if existing_grade:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grade already exists for this student, subject, semester, and academic year"
        )
    
    # Calculate final score and grade letter
    final_score, grade_letter = calculate_final_score_and_grade(
        grade.tugas, grade.uts, grade.uas
    )
    
    db_grade = Grade(
        student_id=grade.student_id,
        teacher_id=teacher_id,
        subject_id=grade.subject_id,
        semester=grade.semester,
        academic_year=grade.academic_year,
        tugas=grade.tugas,
        uts=grade.uts,
        uas=grade.uas,
        final_score=final_score,
        grade_letter=grade_letter
    )
    
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    return db_grade

def update_grade(db: Session, grade_id: int, grade_update: GradeUpdate) -> Optional[Grade]:
    grade = get_grade_by_id(db, grade_id)
    if not grade:
        return None
    
    # Update grade fields
    update_data = grade_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grade, field, value)
    
    # Recalculate final score and grade letter
    final_score, grade_letter = calculate_final_score_and_grade(
        grade.tugas, grade.uts, grade.uas
    )
    grade.final_score = final_score
    grade.grade_letter = grade_letter
    grade.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(grade)
    return grade

def delete_grade(db: Session, grade_id: int) -> bool:
    grade = get_grade_by_id(db, grade_id)
    if not grade:
        return False
    
    db.delete(grade)
    db.commit()
    return True

def grade_to_response(db: Session, grade: Grade) -> GradeResponse:
    """Convert Grade model to GradeResponse"""
    student = get_user_by_id(db, grade.student_id)
    teacher = get_user_by_id(db, grade.teacher_id)
    subject = get_subject_by_id(db, grade.subject_id)
    
    return GradeResponse(
        id=grade.id,
        student_id=grade.student_id,
        student_name=student.full_name or student.username,
        teacher_id=grade.teacher_id,
        teacher_name=teacher.full_name or teacher.username,
        subject_id=grade.subject_id,
        subject_name=subject.name,
        subject_code=subject.code,
        semester=grade.semester,
        academic_year=grade.academic_year,
        tugas=grade.tugas,
        uts=grade.uts,
        uas=grade.uas,
        final_score=grade.final_score,
        grade_letter=grade.grade_letter,
        created_at=grade.created_at,
        updated_at=grade.updated_at
    )
