#!/usr/bin/env python3
"""
Emergency fix script to recreate all corrupted files
"""

import os

def create_file_safely(filepath, content):
    """Create file with safe encoding"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Remove file if exists
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"🗑️  Removed corrupted: {filepath}")
    
    # Create new clean file
    with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f"✅ Created clean: {filepath}")

def main():
    print("🚨 Emergency fix: Recreating all critical files...")
    
    # 1. Fix main.py
    main_content = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.v1.router import api_router
from app.core.database import Base, engine

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="A comprehensive school management system with authentication, user roles, and grade management"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
def create_tables():
    """Create database tables on startup"""
    Base.metadata.create_all(bind=engine)

@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": settings.APP_NAME}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
    
    # 2. Fix config.py
    config_content = '''from pydantic import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "mysql+mysqlconnector://user:password@localhost:3306/school_db"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # App
    APP_NAME: str = "School Management API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
'''
    
    # 3. Fix router.py
    router_content = '''from fastapi import APIRouter

# Import endpoints directly to avoid circular imports
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.subjects import router as subjects_router
from app.api.v1.endpoints.grades import router as grades_router
from app.api.v1.endpoints.raport import router as raport_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users_router, prefix="/users", tags=["User Management"])
api_router.include_router(subjects_router, prefix="/subjects", tags=["Subject Management"])
api_router.include_router(grades_router, prefix="/grades", tags=["Grade Management"])
api_router.include_router(raport_router, prefix="/raport", tags=["Raport"])
'''
    
    # 4. Fix all __init__.py files
    init_files = {
        'app/__init__.py': '''"""School Management API"""
__version__ = "1.0.0"
''',
        'app/core/__init__.py': '''"""Core functionality"""
''',
        'app/models/__init__.py': '''"""Database models"""

from .user import User
from .subject import Subject
from .grade import Grade
from .token import RefreshToken

__all__ = ["User", "Subject", "Grade", "RefreshToken"]
''',
        'app/schemas/__init__.py': '''"""Pydantic schemas"""
''',
        'app/api/__init__.py': '''"""API endpoints"""
''',
        'app/api/v1/__init__.py': '''"""API version 1"""
''',
        'app/api/v1/endpoints/__init__.py': '''"""API endpoint modules"""

from . import auth
from . import users
from . import subjects
from . import grades
from . import raport

__all__ = ["auth", "users", "subjects", "grades", "raport"]
''',
        'app/services/__init__.py': '''"""Business logic services"""
''',
        'app/utils/__init__.py': '''"""Utility functions"""
''',
        'scripts/__init__.py': '''"""Utility scripts"""
''',
        'tests/__init__.py': '''"""Test modules"""
''',
    }
    
    # Create all files
    create_file_safely('app/main.py', main_content)
    create_file_safely('app/config.py', config_content)
    create_file_safely('app/api/v1/router.py', router_content)
    
    for filepath, content in init_files.items():
        create_file_safely(filepath, content)
    
    print("\n🧪 Testing imports...")
    
    # Test imports step by step
    try:
        print("Testing config import...")
        from app.config import settings
        print("✅ Config imported")
        
        print("Testing database import...")
        from app.core.database import Base, engine
        print("✅ Database imported")
        
        print("Testing endpoints import...")
        from app.api.v1.endpoints import auth, users, subjects, grades, raport
        print("✅ Endpoints imported")
        
        print("Testing router import...")
        from app.api.v1.router import api_router
        print("✅ Router imported")
        
        print("Testing main app import...")
        from app.main import app
        print("✅ Main app imported")
        
        print("\n🎉 All imports successful! You can now run:")
        print("   uvicorn app.main:app --reload")
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        print("\nThere might be other corrupted files. Check the specific error above.")

if __name__ == "__main__":
    main()