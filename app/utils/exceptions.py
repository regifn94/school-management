from fastapi import HTTPException, status

class SchoolManagementException(HTTPException):
    """Base exception for school management system"""
    pass

class UserNotFoundException(SchoolManagementException):
    def __init__(self, detail: str = "User not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class UserAlreadyExistsException(SchoolManagementException):
    def __init__(self, detail: str = "User already exists"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class SubjectNotFoundException(SchoolManagementException):
    def __init__(self, detail: str = "Subject not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class SubjectAlreadyExistsException(SchoolManagementException):
    def __init__(self, detail: str = "Subject already exists"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class GradeNotFoundException(SchoolManagementException):
    def __init__(self, detail: str = "Grade not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class GradeAlreadyExistsException(SchoolManagementException):
    def __init__(self, detail: str = "Grade already exists"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class InsufficientPermissionsException(SchoolManagementException):
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)

class InvalidCredentialsException(SchoolManagementException):
    def __init__(self, detail: str = "Invalid credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )