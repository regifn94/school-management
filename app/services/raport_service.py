# Add these functions to your grade_service.py file

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_

from app.models.grade import Grade
from app.models.user import User
from app.models.subject import Subject
from app.schemas.grade import GradeCreate, GradeUpdate, GradeResponse, RaportResponse
from app.schemas.common import Semester

def get_grades(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    semester: Optional[Semester] = None,
    academic_year: Optional[str] = None,
    subject_id: Optional[int] = None,
    student_id: Optional[int] = None
) -> List[Grade]:
    """Get grades with optional filters"""
    query = db.query(Grade).options(
        joinedload(Grade.student),
        joinedload(Grade.teacher),
        joinedload(Grade.subject)
    )
    
    # Apply filters
    filters = []
    if semester:
        filters.append(Grade.semester == semester)
    if academic_year:
        filters.append(Grade.academic_year == academic_year)
    if subject_id:
        filters.append(Grade.subject_id == subject_id)
    if student_id:
        filters.append(Grade.student_id == student_id)
    
    if filters:
        query = query.filter(and_(*filters))
    
    return query.offset(skip).limit(limit).all()

def get_grade_by_id(db: Session, grade_id: int) -> Optional[Grade]:
    """Get a specific grade by ID"""
    return db.query(Grade).options(
        joinedload(Grade.student),
        joinedload(Grade.teacher),
        joinedload(Grade.subject)
    ).filter(Grade.id == grade_id).first()

def create_grade(db: Session, grade_data: GradeCreate, teacher_id: int) -> Grade:
    """Create a new grade"""
    # Calculate final score based on your grading system
    # Adjust these weights according to your institution's policy
    final_score = (
        grade_data.tugas * 0.3 +  # 30% for assignments
        grade_data.uts * 0.35 +   # 35% for midterm
        grade_data.uas * 0.35     # 35% for final exam
    )
    
    # Determine grade letter based on final score
    grade_letter = calculate_grade_letter(final_score)
    
    grade = Grade(
        student_id=grade_data.student_id,
        subject_id=grade_data.subject_id,
        teacher_id=teacher_id,
        semester=grade_data.semester,
        academic_year=grade_data.academic_year,
        tugas=grade_data.tugas,
        uts=grade_data.uts,
        uas=grade_data.uas,
        final_score=round(final_score, 2),
        grade_letter=grade_letter
    )
    
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade

def update_grade(db: Session, grade_id: int, grade_data: GradeUpdate) -> Grade:
    """Update an existing grade"""
    grade = get_grade_by_id(db, grade_id)
    if not grade:
        return None
    
    # Update fields
    update_data = grade_data.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(grade, field, value)
    
    # Recalculate final score if component scores changed
    if any(field in update_data for field in ['tugas', 'uts', 'uas']):
        final_score = (
            grade.tugas * 0.3 +
            grade.uts * 0.35 +
            grade.uas * 0.35
        )
        grade.final_score = round(final_score, 2)
        grade.grade_letter = calculate_grade_letter(final_score)
    
    db.commit()
    db.refresh(grade)
    return grade

def delete_grade(db: Session, grade_id: int) -> bool:
    """Delete a grade"""
    grade = get_grade_by_id(db, grade_id)
    if not grade:
        return False
    
    db.delete(grade)
    db.commit()
    return True

def calculate_grade_letter(final_score: float) -> str:
    """Calculate grade letter based on final score"""
    if final_score >= 85:
        return "A"
    elif final_score >= 70:
        return "B"
    elif final_score >= 60:
        return "C"
    elif final_score >= 50:
        return "D"
    else:
        return "E"

def grade_to_response(db: Session, grade: Grade) -> GradeResponse:
    """Convert Grade model to GradeResponse schema"""
    # Get related data if not already loaded
    if not hasattr(grade, 'student') or grade.student is None:
        student = db.query(User).filter(User.id == grade.student_id).first()
        student_name = student.full_name or student.username if student else "Unknown"
    else:
        student_name = grade.student.full_name or grade.student.username
    
    if not hasattr(grade, 'teacher') or grade.teacher is None:
        teacher = db.query(User).filter(User.id == grade.teacher_id).first()
        teacher_name = teacher.full_name or teacher.username if teacher else "Unknown"
    else:
        teacher_name = grade.teacher.full_name or grade.teacher.username
    
    if not hasattr(grade, 'subject') or grade.subject is None:
        subject = db.query(Subject).filter(Subject.id == grade.subject_id).first()
        subject_name = subject.name if subject else "Unknown"
        subject_code = subject.code if subject else "Unknown"
    else:
        subject_name = grade.subject.name
        subject_code = grade.subject.code
    
    return GradeResponse(
        id=grade.id,
        student_id=grade.student_id,
        student_name=student_name,
        subject_id=grade.subject_id,
        subject_name=subject_name,
        subject_code=subject_code,
        teacher_id=grade.teacher_id,
        teacher_name=teacher_name,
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
    
def get_student_raport(db: Session, student_id: int, semester: Semester, academic_year: str) -> RaportResponse:
    """
    Fetches and compiles a student's raport from the database.
    """
    # Step 1: Find the student
    student = db.query(User).filter(User.id == student_id, User.role == 'STUDENT').first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with ID {student_id} not found."
        )

    # Step 2: Fetch the grades for the specified period
    grades_query = db.query(Grade, Subject)\
        .join(Subject, Grade.subject_id == Subject.id)\
        .filter(
            Grade.student_id == student_id,
            Grade.semester == semester,
            Grade.academic_year == academic_year
        ).all()

    if not grades_query:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No grades found for student {student_id} for {semester.value} {academic_year}."
        )

    # Step 3: Structure the data to match the RaportResponse schema
    subject_grades = []
    total_score = 0
    for grade, subject in grades_query:
        subject_grades.append(SubjectGrade(
            subject_name=subject.name,
            score=grade.score
        ))
        total_score += grade.score

    average_score = total_score / len(subject_grades) if subject_grades else 0

    # Step 4: Assemble the final response object
    raport_data = RaportResponse(
        student_info=StudentInfo(
            id=student.id,
            full_name=student.full_name,
            email=student.email
        ),
        semester=semester,
        academic_year=academic_year,
        subjects=subject_grades,
        total_score=total_score,
        average_score=round(average_score, 2)
    )

    return raport_data