import re
from typing import Optional

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength
    Returns (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
    return True, None

def validate_student_id(student_id: str) -> bool:
    """Validate student ID format (assuming numeric, 6-10 digits)"""
    if not student_id.isdigit():
        return False
    return 6 <= len(student_id) <= 10

def validate_teacher_id(teacher_id: str) -> bool:
    """Validate teacher ID format (assuming alphanumeric, 6-12 characters)"""
    if not re.match(r'^[A-Za-z0-9]+$', teacher_id):
        return False
    return 6 <= len(teacher_id) <= 12

def validate_subject_code(code: str) -> bool:
    """Validate subject code format (e.g., MTK001, ENG101)"""
    pattern = r'^[A-Z]{2,4}\d{3}$'
    return bool(re.match(pattern, code))

def validate_academic_year(academic_year: str) -> bool:
    """Validate academic year format (e.g., 2023/2024)"""
    pattern = r'^\d{4}/\d{4}$'
    if not re.match(pattern, academic_year):
        return False
    
    years = academic_year.split('/')
    start_year = int(years[0])
    end_year = int(years[1])
    
    return end_year == start_year + 1

def validate_grade_score(score: float) -> bool:
    """Validate grade score (0-100)"""
    return 0 <= score <= 100