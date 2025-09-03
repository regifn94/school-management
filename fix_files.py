import os

def create_clean_file(filepath, content):
    """Create a clean file without null bytes"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f"✅ Created: {filepath}")

# Clean __init__.py files
files_to_create = {
    'app/__init__.py': '"""School Management API"""\n__version__ = "1.0.0"\n',
    'app/api/__init__.py': '"""API endpoints"""\n',
    'app/api/v1/__init__.py': '"""API version 1"""\n',
    'app/core/__init__.py': '"""Core functionality"""\n',
    'app/models/__init__.py': '''"""Database models"""

from .user import User
from .subject import Subject
from .grade import Grade
from .token import RefreshToken

__all__ = ["User", "Subject", "Grade", "RefreshToken"]
''',
    'app/schemas/__init__.py': '"""Pydantic schemas"""\n',
    'app/services/__init__.py': '"""Business logic services"""\n',
    'app/utils/__init__.py': '"""Utility functions"""\n',
    'app/api/v1/endpoints/__init__.py': '''"""API endpoint modules"""

from . import auth
from . import users
from . import subjects
from . import grades
from . import raport

__all__ = ["auth", "users", "subjects", "grades", "raport"]
''',
}

# Create all files
for filepath, content in files_to_create.items():
    create_clean_file(filepath, content)

print("\n🎉 All files created successfully!")