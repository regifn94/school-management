from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_roles
from app.schemas.grade import RaportResponse
from app.schemas.common import UserRole, Semester
from app.services.raport_service import get_student_raport
from app.models.user import User

router = APIRouter()

@router.get("/{student_id}", response_model=RaportResponse)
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

@router.get("/my/raport", response_model=RaportResponse)
def get_my_raport(
    semester: Semester,
    academic_year: str,
    current_user: User = Depends(require_roles([UserRole.STUDENT])),
    db: Session = Depends(get_db)
):
    """Get current student's raport (Student only)"""
    return get_student_raport(db, current_user.id, semester, academic_year)