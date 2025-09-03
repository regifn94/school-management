from typing import Optional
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
