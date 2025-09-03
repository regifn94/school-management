#!/usr/bin/env python3
"""
Script to check and recreate missing service files
"""

import os

def create_auth_service():
    """Recreate auth_service.py"""
    content = '''from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.token import RefreshToken
from app.core.security import verify_password, create_access_token, create_refresh_token, hash_token
from app.services.user_service import get_user_by_email, get_user_by_id
from app.config import settings

def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def create_tokens_for_user(db: Session, user: User) -> dict:
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    # Create refresh token
    refresh_token = create_refresh_token()
    save_refresh_token(db, user.id, refresh_token)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

def save_refresh_token(db: Session, user_id: int, refresh_token: str):
    # Delete old refresh tokens for this user
    db.query(RefreshToken).filter(RefreshToken.user_id == user_id).delete()
    
    # Save new refresh token
    token_hash = hash_token(refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    db_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at
    )
    db.add(db_token)
    db.commit()

def verify_refresh_token(db: Session, refresh_token: str) -> Optional[User]:
    token_hash = hash_token(refresh_token)
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token_hash == token_hash,
        RefreshToken.is_revoked == 0,
        RefreshToken.expires_at > datetime.utcnow()
    ).first()
    
    if not db_token:
        return None
    
    return get_user_by_id(db, db_token.user_id)

def revoke_user_tokens(db: Session, user_id: int):
    db.query(RefreshToken).filter(RefreshToken.user_id == user_id).update({"is_revoked": 1})
    db.commit()
'''
    return content

def create_user_service():
    """Recreate user_service.py"""
    content = '''from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.schemas.common import UserRole
from app.core.security import get_password_hash

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()

def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()

def get_users(
    db: Session, 
    role: Optional[UserRole] = None,
    skip: int = 0, 
    limit: int = 100
) -> List[User]:
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    return query.offset(skip).limit(limit).all()

def create_user(db: Session, user: UserCreate) -> User:
    # Check if email already exists
    if get_user_by_email(db, user.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    if get_user_by_username(db, user.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Validate student_id and teacher_id based on role
    if user.role == UserRole.STUDENT and user.student_id:
        existing_student = db.query(User).filter(User.student_id == user.student_id).first()
        if existing_student:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student ID already exists"
            )
    
    if user.role == UserRole.TEACHER and user.teacher_id:
        existing_teacher = db.query(User).filter(User.teacher_id == user.teacher_id).first()
        if existing_teacher:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Teacher ID already exists"
            )
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role,
        student_id=user.student_id if user.role == UserRole.STUDENT else None,
        teacher_id=user.teacher_id if user.role == UserRole.TEACHER else None
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    user = get_user_by_id(db, user_id)
    if not user:
        return None
    
    update_data = user_update.dict(exclude_unset=True)
    
    # Check email uniqueness if email is being updated
    if "email" in update_data and update_data["email"] != user.email:
        if get_user_by_email(db, update_data["email"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Check username uniqueness if username is being updated
    if "username" in update_data and update_data["username"] != user.username:
        if get_user_by_username(db, update_data["username"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
    
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user_id: int) -> bool:
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    
    db.delete(user)
    db.commit()
    return True
'''
    return content

def create_file_safely(filepath, content):
    """Create file with safe encoding"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f"✅ Created: {filepath}")

def main():
    """Main function to recreate service files"""
    print("🔧 Recreating service files...")
    
    # Check if files exist and their content
    services_to_check = [
        ('app/services/auth_service.py', create_auth_service()),
        ('app/services/user_service.py', create_user_service()),
    ]
    
    for filepath, content in services_to_check:
        if not os.path.exists(filepath):
            print(f"❌ Missing: {filepath}")
            create_file_safely(filepath, content)
        else:
            # Check if file has content
            with open(filepath, 'r', encoding='utf-8') as f:
                existing_content = f.read().strip()
            
            if len(existing_content) < 100:  # File is too small/empty
                print(f"⚠️  File too small, recreating: {filepath}")
                create_file_safely(filepath, content)
            else:
                print(f"✅ File exists and has content: {filepath}")
    
    print("\n🧪 Testing imports...")
    
    try:
        from app.services.auth_service import authenticate_user, create_tokens_for_user
        print("✅ Auth service functions imported successfully!")
        
        from app.services.user_service import get_user_by_email, create_user
        print("✅ User service functions imported successfully!")
        
        from app.api.v1.router import api_router
        print("✅ API router imported successfully!")
        
        from app.main import app
        print("✅ Main app imported successfully!")
        
        print("\n🎉 All service files fixed and working!")
        print("🚀 Ready to run: uvicorn app.main:app --reload")
        
    except Exception as e:
        print(f"❌ Import error: {e}")

if __name__ == "__main__":
    main()