# Add these endpoints to your grades router file

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.deps import get_db, get_current_user, require_roles
from app.schemas.grade import GradeResponse, GradeCreate, GradeUpdate, RaportResponse
from app.schemas.common import UserRole, Semester
from app.services.raport_service import get_student_raport
from app.services.grade_service import (
    get_grades,
    get_grade_by_id,
    create_grade,
    update_grade,
    delete_grade,
    grade_to_response
)
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=List[GradeResponse])
def list_grades(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    semester: Optional[Semester] = None,
    academic_year: Optional[str] = None,
    subject_id: Optional[int] = None,
    student_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all grades with optional filters (Admin/Teacher can view all, Students can only view their own)"""
    
    # For students, only show their own grades
    if current_user.role == UserRole.STUDENT:
        student_id = current_user.id
    
    grades = get_grades(
        db=db,
        skip=skip,
        limit=limit,
        semester=semester,
        academic_year=academic_year,
        subject_id=subject_id,
        student_id=student_id
    )
    
    return [grade_to_response(db, grade) for grade in grades]

@router.post("/", response_model=GradeResponse)
def create_new_grade(
    grade_data: GradeCreate,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Create a new grade (Admin/Teacher only)"""
    
    # If user is a teacher, ensure they can only create grades for subjects they teach
    if current_user.role == UserRole.TEACHER:
        # You might want to add validation here to ensure the teacher teaches this subject
        pass
    
    grade = create_grade(db=db, grade_data=grade_data, teacher_id=current_user.id)
    return grade_to_response(db, grade)

@router.get("/{grade_id}", response_model=GradeResponse)
def get_grade(
    grade_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific grade by ID"""
    
    grade = get_grade_by_id(db, grade_id)
    if not grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade not found"
        )
    
    # Students can only view their own grades
    if current_user.role == UserRole.STUDENT and grade.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Students can only view their own grades"
        )
    
    # Teachers can only view grades for subjects they teach (optional - implement if needed)
    # if current_user.role == UserRole.TEACHER and grade.teacher_id != current_user.id:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Teachers can only view grades they created"
    #     )
    
    return grade_to_response(db, grade)

@router.put("/{grade_id}", response_model=GradeResponse)
def update_existing_grade(
    grade_id: int,
    grade_data: GradeUpdate,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Update a grade (Admin/Teacher only)"""
    
    existing_grade = get_grade_by_id(db, grade_id)
    if not existing_grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade not found"
        )
    
    # Teachers can only update grades they created
    if current_user.role == UserRole.TEACHER and existing_grade.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teachers can only update grades they created"
        )
    
    updated_grade = update_grade(db=db, grade_id=grade_id, grade_data=grade_data)
    return grade_to_response(db, updated_grade)

@router.delete("/{grade_id}")
def delete_existing_grade(
    grade_id: int,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Delete a grade (Admin/Teacher only)"""
    
    existing_grade = get_grade_by_id(db, grade_id)
    if not existing_grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade not found"
        )
    
    # Teachers can only delete grades they created
    if current_user.role == UserRole.TEACHER and existing_grade.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teachers can only delete grades they created"
        )
    
    delete_grade(db=db, grade_id=grade_id)
    return {"message": "Grade deleted successfully"}

# Keep your existing raport endpoints
@router.get("/raport/{student_id}", response_model=RaportResponse)
def get_raport_by_student_id(
    student_id: int,
    semester: Semester,
    academic_year: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get student raport by student ID (Admin/Teacher can view any, Students can only view their own)"""
    # Check permissions
    if current_user.role == UserRole.STUDENT and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Students can only view their own raport"
        )
    
    return get_student_raport(db, student_id, semester, academic_year)

@router.get("/raport/my/current", response_model=RaportResponse)
def get_my_raport(
    semester: Semester,
    academic_year: str,
    current_user: User = Depends(require_roles([UserRole.STUDENT])),
    db: Session = Depends(get_db)
):
    """Get current student's raport (Student only)"""
    return get_student_raport(db, current_user.id, semester, academic_year)