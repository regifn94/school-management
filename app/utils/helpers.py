from typing import Dict, Any, List
from datetime import datetime
from app.schemas.common import UserRole

def format_response(
    success: bool,
    message: str,
    data: Any = None,
    errors: List[str] = None
) -> Dict[str, Any]:
    """Format standard API response"""
    response = {
        "success": success,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }
    
    if data is not None:
        response["data"] = data
    
    if errors:
        response["errors"] = errors
    
    return response

def get_role_hierarchy() -> Dict[UserRole, int]:
    """Get role hierarchy for permission checking"""
    return {
        UserRole.STUDENT: 1,
        UserRole.TEACHER: 2,
        UserRole.ADMIN: 3
    }

def has_higher_or_equal_role(user_role: UserRole, required_role: UserRole) -> bool:
    """Check if user role has higher or equal privilege"""
    hierarchy = get_role_hierarchy()
    return hierarchy.get(user_role, 0) >= hierarchy.get(required_role, 0)

def generate_student_id(year: int, sequence: int) -> str:
    """Generate student ID based on year and sequence"""
    return f"{year}{sequence:04d}"

def generate_teacher_id(prefix: str, sequence: int) -> str:
    """Generate teacher ID with prefix and sequence"""
    return f"{prefix}{sequence:04d}"

def calculate_gpa(grades: List[float]) -> float:
    """Calculate GPA from list of grades"""
    if not grades:
        return 0.0
    
    # Convert numerical grades to GPA scale (4.0)
    gpa_points = []
    for grade in grades:
        if grade >= 85:
            gpa_points.append(4.0)
        elif grade >= 80:
            gpa_points.append(3.5)
        elif grade >= 75:
            gpa_points.append(3.0)
        elif grade >= 70:
            gpa_points.append(2.5)
        elif grade >= 65:
            gpa_points.append(2.0)
        elif grade >= 50:
            gpa_points.append(1.0)
        else:
            gpa_points.append(0.0)
    
    return round(sum(gpa_points) / len(gpa_points), 2)

def get_grade_status(final_score: float) -> str:
    """Get grade status (Pass/Fail) based on final score"""
    return "PASS" if final_score >= 65 else "FAIL"

def format_academic_year(start_year: int) -> str:
    """Format academic year string"""
    return f"{start_year}/{start_year + 1}"

def parse_academic_year(academic_year: str) -> tuple[int, int]:
    """Parse academic year string to start and end years"""
    years = academic_year.split('/')
    return int(years[0]), int(years[1])