#!/usr/bin/env python3
"""
Complete service fix with all missing functions
"""

import os

def create_complete_services():
    """Create complete service files with all required functions"""
    print("🔧 Creating complete service files...")
    
    # Complete subject_service.py
    subject_service_content = '''from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectUpdate

def get_subject_by_id(db: Session, subject_id: int) -> Optional[Subject]:
    return db.query(Subject).filter(Subject.id == subject_id).first()

def get_subject_by_code(db: Session, code: str) -> Optional[Subject]:
    return db.query(Subject).filter(Subject.code == code).first()

def get_subjects(db: Session, skip: int = 0, limit: int = 100) -> List[Subject]:
    return db.query(Subject).offset(skip).limit(limit).all()

def create_subject(db: Session, subject: SubjectCreate) -> Subject:
    # Check if subject code already exists
    existing_subject = get_subject_by_code(db, subject.code)
    if existing_subject:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject code already exists"
        )
    
    db_subject = Subject(**subject.dict())
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject

def update_subject(db: Session, subject_id: int, subject_update: SubjectUpdate) -> Optional[Subject]:
    subject = get_subject_by_id(db, subject_id)
    if not subject:
        return None
    
    update_data = subject_update.dict(exclude_unset=True)
    
    # Check code uniqueness if code is being updated
    if "code" in update_data and update_data["code"] != subject.code:
        if get_subject_by_code(db, update_data["code"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subject code already exists"
            )
    
    for field, value in update_data.items():
        setattr(subject, field, value)
    
    db.commit()
    db.refresh(subject)
    return subject

def delete_subject(db: Session, subject_id: int) -> bool:
    subject = get_subject_by_id(db, subject_id)
    if not subject:
        return False
    
    # Check if subject has grades
    from app.models.grade import Grade
    existing_grades = db.query(Grade).filter(Grade.subject_id == subject_id).first()
    if existing_grades:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete subject with existing grades"
        )
    
    db.delete(subject)
    db.commit()
    return True
'''

    # Complete grade_service.py
    grade_service_content = '''from typing import Optional, List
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
'''

    # Complete raport_service.py
    raport_service_content = '''from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.grade import Grade
from app.schemas.grade import RaportResponse, GradeResponse
from app.schemas.common import UserRole, Semester
from app.services.user_service import get_user_by_id
from app.services.grade_service import grade_to_response

def get_student_raport(
    db: Session,
    student_id: int,
    semester: Semester,
    academic_year: str
) -> RaportResponse:
    # Verify student exists
    student = get_user_by_id(db, student_id)
    if not student or student.role != UserRole.STUDENT:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Get all grades for the student in the specified semester and academic year
    grades = db.query(Grade).filter(
        Grade.student_id == student_id,
        Grade.semester == semester,
        Grade.academic_year == academic_year
    ).all()
    
    if not grades:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No grades found for this student in the specified semester and academic year"
        )
    
    # Convert grades to response format
    grade_responses = []
    total_score = 0.0
    
    for grade in grades:
        grade_response = grade_to_response(db, grade)
        grade_responses.append(grade_response)
        total_score += grade.final_score
    
    average_score = round(total_score / len(grades), 2) if grades else 0.0
    
    return RaportResponse(
        student_id=student.id,
        student_name=student.full_name or student.username,
        student_number=student.student_id or "",
        semester=semester,
        academic_year=academic_year,
        grades=grade_responses,
        total_subjects=len(grades),
        average_score=average_score
    )
'''

    # Write all files
    services_to_create = {
        'app/services/subject_service.py': subject_service_content,
        'app/services/grade_service.py': grade_service_content,
        'app/services/raport_service.py': raport_service_content
    }
    
    for filepath, content in services_to_create.items():
        with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        print(f"✅ Updated: {filepath}")
    
    print("\n🧪 Testing all imports...")
    
    try:
        # Test all service imports
        from app.services.auth_service import authenticate_user, create_tokens_for_user
        print("✅ Auth service OK")
        
        from app.services.user_service import get_user_by_email, create_user
        print("✅ User service OK")
        
        from app.services.subject_service import get_subject_by_id, create_subject, update_subject
        print("✅ Subject service OK")
        
        from app.services.grade_service import get_grade_by_id, create_grade, grade_to_response
        print("✅ Grade service OK")
        
        from app.services.raport_service import get_student_raport
        print("✅ Raport service OK")
        
        # Test main imports
        from app.api.v1.router import api_router
        print("✅ API router OK")
        
        from app.main import app
        print("✅ Main app OK")
        
        print("\n🎉 All service files are complete and working!")
        print("🚀 Ready to run: uvicorn app.main:app --reload")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

if __name__ == "__main__":
    create_complete_services()