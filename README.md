# School Management API

A comprehensive school management system built with FastAPI, featuring authentication, role-based access control, and grade management.

## Features

- 🔐 **Authentication & Authorization**
  - JWT tokens with refresh token mechanism
  - Role-based access control (Student, Teacher, Admin)
  - Secure password hashing

- 👥 **User Management**
  - Student, Teacher, and Admin roles
  - User registration and profile management
  - Student ID and Teacher ID validation

- 📚 **Subject Management**
  - Create and manage subjects
  - Subject code validation
  - Subject descriptions

- 📊 **Grade Management**
  - Multi-component grading (Tugas, UTS, UAS)
  - Automatic final score calculation
  - Grade letter assignment (A, B+, B, C+, C, D, E)

- 📋 **Raport System**
  - Generate student report cards
  - Semester-based grade reports
  - GPA calculation

## Tech Stack

- **Backend**: FastAPI
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT tokens
- **Password Hashing**: bcrypt
- **Validation**: Pydantic
- **Containerization**: Docker & Docker Compose

## Project Structure

```
school_management_api/
├── app/
│   ├── api/v1/endpoints/     # API endpoints
│   ├── core/                 # Core functionality
│   ├── models/               # Database models
│   ├── schemas/              # Pydantic schemas
│   ├── services/             # Business logic
│   └── utils/                # Utilities
├── scripts/                  # Utility scripts
├── tests/                    # Test files
├── docker-compose.yml        # Docker configuration
├── Dockerfile               # Docker image definition
└── requirements.txt         # Python dependencies
```

## Quick Start

### 1. Using Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd school_management_api

# Copy environment file
cp .env.example .env

# Start the services
docker-compose up --build

# The API will be available at http://localhost:8000
# Database admin at http://localhost:8080 (Adminer)
```

### 2. Manual Setup

```bash
# Clone and setup virtual environment
git clone <repository-url>
cd school_management_api
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your database credentials

# Start MySQL database (or use Docker)
docker-compose up mysql -d

# Run the application
uvicorn app.main:app --reload
```

### 3. Seed Sample Data

```bash
# Create admin user
python scripts/create_admin.py

# Seed database with sample data
python scripts/seed_data.py
```

## API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Authentication

### Register User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
-H "Content-Type: application/json" \
-d '{
  "email": "student@school.com",
  "username": "student1",
  "password": "password123",
  "full_name": "John Student",
  "role": "STUDENT",
  "student_id": "2024001"
}'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
-H "Content-Type: application/json" \
-d '{
  "email": "student@school.com",
  "password": "password123"
}'
```

### Use Protected Endpoints

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Sample Usage

### Create Subject (Teacher/Admin)

```bash
curl -X POST "http://localhost:8000/api/v1/subjects/" \
-H "Authorization: Bearer YOUR_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "name": "Mathematics",
  "code": "MTK001",
  "description": "Basic Mathematics"
}'
```

### Add Grade (Teacher/Admin)

```bash
curl -X POST "http://localhost:8000/api/v1/grades/" \
-H "Authorization: Bearer YOUR_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "student_id": 1,
  "subject_id": 1,
  "semester": "GANJIL",
  "academic_year": "2024/2025",
  "tugas": 85.0,
  "uts": 78.0,
  "uas": 82.0
}'
```

### Get Student Raport

```bash
curl -X GET "http://localhost:8000/api/v1/raport/my/raport?semester=GANJIL&academic_year=2024/2025" \
-H "Authorization: Bearer STUDENT_TOKEN"
```

## User Roles & Permissions

### Student 👨‍🎓
- View own profile
- View own grades
- View own raport
- View subjects

### Teacher 👨‍🏫
- All student permissions
- Create/manage subjects
- Create/update/delete grades (own)
- View all students
- View grades for own subjects

### Admin 👨‍💼
- All teacher permissions
- Manage all users
- Manage all grades
- Full system access

## Grade Calculation

- **Components**: Tugas (30%), UTS (30%), UAS (40%)
- **Grade Letters**:
  - A: ≥85
  - B+: ≥80
  - B: ≥75
  - C+: ≥70
  - C: ≥65
  - D: ≥50
  - E: <50

## Environment Variables

```bash
# Database
DATABASE_URL=mysql+mysqlconnector://user:password@localhost:3306/school_db

# JWT
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# App
DEBUG=false
ALLOWED_ORIGINS=["http://localhost:3000"]
```

## Testing

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run with coverage
pytest --cov=app
```

## Development

```bash
# Code formatting
black app/
isort app/

# Type checking
mypy app/

# Linting
flake8 app/
```

## Production Deployment

1. Update environment variables in `.env`
2. Use a production WSGI server like Gunicorn
3. Set up reverse proxy (Nginx)
4. Configure SSL certificates
5. Set up database backups
6. Monitor application logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support, please open an issue on GitHub or contact the development team.