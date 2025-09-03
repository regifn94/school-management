from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_roles
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.common import UserRole, ResponseMessage
from app.services.user_service import get_users, get_user_by_id, update_user, delete_user
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=List[UserResponse])
def get_all_users(
    role: Optional[UserRole] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Get all users (Admin only)"""
    return get_users(db, role=role, skip=skip, limit=limit)

@router.get("/students", response_model=List[UserResponse])
def get_all_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.TEACHER])),
    db: Session = Depends(get_db)
):
    """Get all students (Admin/Teacher only)"""
    return get_users(db, role=UserRole.STUDENT, skip=skip, limit=limit)

@router.get("/teachers", response_model=List[UserResponse])
def get_all_teachers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Get all teachers (Admin only)"""
    return get_users(db, role=UserRole.TEACHER, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Get user by ID (Admin only)"""
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user_info(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Update user information (Admin only)"""
    user = update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.delete("/{user_id}", response_model=ResponseMessage)
def delete_user_account(
    user_id: int,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Delete user account (Admin only)"""
    if not delete_user(db, user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return ResponseMessage(message="User deleted successfully")