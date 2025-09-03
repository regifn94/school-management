from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_roles
from app.schemas.subject import SubjectCreate, SubjectUpdate, SubjectResponse
from app.schemas.common import UserRole, ResponseMessage
from app.services.subject_service import (
    create_subject,
    get_subjects,
    get_subject_by_id,
    update_subject,
    delete_subject
)
from app.models.user import User

router = APIRouter()

@router.post("/", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
def create_new_subject(
    subject: SubjectCreate,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Create a new subject (Admin/Teacher only)"""
    return create_subject(db, subject)

@router.get("/", response_model=List[SubjectResponse])
def get_all_subjects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all subjects"""
    return get_subjects(db, skip=skip, limit=limit)

@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get subject by ID"""
    subject = get_subject_by_id(db, subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    return subject

@router.put("/{subject_id}", response_model=SubjectResponse)
def update_subject_info(
    subject_id: int,
    subject_update: SubjectUpdate,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Update subject information (Admin/Teacher only)"""
    subject = update_subject(db, subject_id, subject_update)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    return subject

@router.delete("/{subject_id}", response_model=ResponseMessage)
def delete_subject_by_id(
    subject_id: int,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Delete subject (Admin/Teacher only)"""
    if not delete_subject(db, subject_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    return ResponseMessage(message="Subject deleted successfully")