#!/usr/bin/env python3
"""
Script to seed the database with sample data
Usage: python scripts/seed_data.py
"""

import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.user_service import create_user
from app.services.subject_service import create_subject
from app.services.grade_service import create_grade
from app.schemas.user import UserCreate
from app.schemas.subject import SubjectCreate
from app.schemas.grade import GradeCreate
from app.schemas.common import UserRole, Semester

def seed_database():
    """Seed the database with sample data"""
    db: Session = SessionLocal()
    
    try:
        print("🌱 Seeding database with sample data...")
        
        # Create Admin User
        print("\n📝 Creating admin user...")
        admin_user = UserCreate(
            email="admin@school.com",
            username="admin",
            full_name="System Administrator",
            password="admin123",
            role=UserRole.ADMIN
        )
        admin = create_user(db, admin_user)
        print(f"✅ Created admin: {admin.email}")
        
        # Create Teachers
        print("\n👨‍🏫 Creating teachers...")
        teachers_data = [
            {
                "email": "teacher1@school.com",
                "username": "teacher1",
                "full_name": "John Teacher",
                "password": "teacher123",
                "role": UserRole.TEACHER,
                "teacher_id": "TCH001"
            },
            {
                "email": "teacher2@school.com",
                "username": "teacher2",
                "full_name": "Jane Teacher",
                "password": "teacher123",
                "role": UserRole.TEACHER,
                "teacher_id": "TCH002"
            }
        ]
        
        teachers = []
        for teacher_data in teachers_data:
            teacher_user = UserCreate(**teacher_data)
            teacher = create_user(db, teacher_user)
            teachers.append(teacher)
            print(f"✅ Created teacher: {teacher.email}")
        
        # Create Students
        print("\n👨‍🎓 Creating students...")
        students_data = [
            {
                "email": "student1@school.com",
                "username": "student1",
                "full_name": "Alice Student",
                "password": "student123",
                "role": UserRole.STUDENT,
                "student_id": "2024001"
            },
            {
                "email": "student2@school.com",
                "username": "student2",
                "full_name": "Bob Student",
                "password": "student123",
                "role": UserRole.STUDENT,
                "student_id": "2024002"
            },
            {
                "email": "student3@school.com",
                "username": "student3",
                "full_name": "Charlie Student",
                "password": "student123",
                "role": UserRole.STUDENT,
                "student_id": "2024003"
            }
        ]
        
        students = []
        for student_data in students_data:
            student_user = UserCreate(**student_data)
            student = create_user(db, student_user)
            students.append(student)
            print(f"✅ Created student: {student.email}")
        
        # Create Subjects
        print("\n📚 Creating subjects...")
        subjects_data = [
            {
                "name": "Matematika",
                "code": "MTK001",
                "description": "Mata pelajaran matematika dasar"
            },
            {
                "name": "Bahasa Indonesia",
                "code": "BIN001",
                "description": "Mata pelajaran bahasa Indonesia"
            },
            {
                "name": "Bahasa Inggris",
                "code": "ENG001",
                "description": "Mata pelajaran bahasa Inggris"
            },
            {
                "name": "Fisika",
                "code": "FIS001",
                "description": "Mata pelajaran fisika dasar"
            },
            {
                "name": "Kimia",
                "code": "KIM001",
                "description": "Mata pelajaran kimia dasar"
            }
        ]
        
        subjects = []
        for subject_data in subjects_data:
            subject = create_subject(db, SubjectCreate(**subject_data))
            subjects.append(subject)
            print(f"✅ Created subject: {subject.name}")
        
        # Create Sample Grades
        print("\n📊 Creating sample grades...")
        import random
        
        for student in students:
            for subject in subjects[:3]:  # Each student gets grades for first 3 subjects
                teacher = random.choice(teachers)
                
                # Random grades between 70-95
                tugas = round(random.uniform(70, 95), 1)
                uts = round(random.uniform(70, 95), 1)
                uas = round(random.uniform(70, 95), 1)
                
                grade_data = GradeCreate(
                    student_id=student.id,
                    subject_id=subject.id,
                    semester=Semester.GANJIL,
                    academic_year="2024/2025",
                    tugas=tugas,
                    uts=uts,
                    uas=uas
                )
                
                grade = create_grade(db, grade_data, teacher.id)
                print(f"✅ Created grade for {student.full_name} in {subject.name}: {grade.final_score}")
        
        print("\n🎉 Database seeded successfully!")
        print("\n📋 Summary:")
        print(f"   - 1 Admin user")
        print(f"   - {len(teachers)} Teachers")
        print(f"   - {len(students)} Students")
        print(f"   - {len(subjects)} Subjects")
        print(f"   - Sample grades created")
        
        print("\n🔑 Login Credentials:")
        print("   Admin: admin@school.com / admin123")
        print("   Teacher: teacher1@school.com / teacher123")
        print("   Student: student1@school.com / student123")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()