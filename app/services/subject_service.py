from typing import Optional, List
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
