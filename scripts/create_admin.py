#!/usr/bin/env python3
"""
Script to create an admin user
Usage: python scripts/create_admin.py
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.user_service import create_user
from app.schemas.user import UserCreate
from app.schemas.common import UserRole

def create_admin_user():
    """Create an admin user"""
    db: Session = SessionLocal()
    
    try:
        print("Creating admin user...")
        
        # Get admin details
        email = input("Enter admin email: ").strip()
        username = input("Enter admin username: ").strip()
        full_name = input("Enter admin full name: ").strip()
        password = input("Enter admin password: ").strip()
        
        if not all([email, username, password]):
            print("Error: Email, username, and password are required!")
            return
        
        # Create admin user
        admin_user = UserCreate(
            email=email,
            username=username,
            full_name=full_name,
            password=password,
            role=UserRole.ADMIN
        )
        
        created_user = create_user(db, admin_user)
        
        print(f"✅ Admin user created successfully!")
        print(f"   ID: {created_user.id}")
        print(f"   Email: {created_user.email}")
        print(f"   Username: {created_user.username}")
        print(f"   Role: {created_user.role}")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()