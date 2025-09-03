#!/usr/bin/env python3
"""
Fix Pydantic configuration for different versions
"""

import os

def create_config_v2():
    """Create config.py for Pydantic v2"""
    config_v2_content = '''from pydantic_settings import BaseSettings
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
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True
    }

settings = Settings()
'''
    return config_v2_content

def create_config_v1():
    """Create config.py for Pydantic v1"""
    config_v1_content = '''from pydantic import BaseSettings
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
    return config_v1_content

def detect_pydantic_version():
    """Detect Pydantic version"""
    try:
        import pydantic
        version = pydantic.VERSION
        major_version = int(version.split('.')[0])
        print(f"📦 Detected Pydantic version: {version} (v{major_version})")
        return major_version
    except ImportError:
        print("❌ Pydantic not installed")
        return None

def create_compatible_requirements():
    """Create requirements.txt with compatible versions"""
    
    # Try Pydantic v1 first (more stable)
    requirements_v1 = '''fastapi==0.103.2
uvicorn[standard]==0.23.2
sqlalchemy==2.0.21
mysql-connector-python==8.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pydantic==1.10.12
python-dotenv==1.0.0
alembic==1.12.1
'''

    # Pydantic v2 requirements
    requirements_v2 = '''fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
mysql-connector-python==8.2.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pydantic==2.4.2
pydantic-settings==2.0.3
python-dotenv==1.0.0
alembic==1.13.1
'''
    
    return requirements_v1, requirements_v2

def fix_pydantic_config():
    """Fix Pydantic configuration"""
    print("🔧 Fixing Pydantic configuration...")
    
    version = detect_pydantic_version()
    
    if version == 1:
        print("📝 Using Pydantic v1 configuration...")
        config_content = create_config_v1()
    elif version == 2:
        print("📝 Using Pydantic v2 configuration...")
        config_content = create_config_v2()
    else:
        print("❓ Unknown Pydantic version, using v1 configuration...")
        config_content = create_config_v1()
    
    # Write config file
    with open('app/config.py', 'w', encoding='utf-8', newline='\n') as f:
        f.write(config_content)
    
    print("✅ Config file updated!")
    
    # Test import
    try:
        print("🧪 Testing config import...")
        from app.config import settings
        print("✅ Config imported successfully!")
        print(f"📋 App Name: {settings.APP_NAME}")
        return True
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        return False

def main():
    """Main function"""
    print("🛠️  Pydantic Configuration Fix")
    
    # Check current state
    try:
        from app.config import settings
        print("✅ Config already working!")
        return
    except Exception as e:
        print(f"⚠️  Config error: {e}")
    
    # Try to fix
    if fix_pydantic_config():
        print("\n🎉 Configuration fixed successfully!")
        
        # Show requirements options
        req_v1, req_v2 = create_compatible_requirements()
        
        print("\n📦 If you still have issues, try these requirements:")
        print("\n--- For Pydantic v1 (Recommended) ---")
        with open('requirements-v1.txt', 'w') as f:
            f.write(req_v1)
        print("Saved to: requirements-v1.txt")
        print("Install with: pip install -r requirements-v1.txt")
        
        print("\n--- For Pydantic v2 ---")
        with open('requirements-v2.txt', 'w') as f:
            f.write(req_v2)
        print("Saved to: requirements-v2.txt") 
        print("Install with: pip install -r requirements-v2.txt")
        
        print("\n🚀 Next steps:")
        print("1. If config works: uvicorn app.main:app --reload")
        print("2. If still issues: pip install -r requirements-v1.txt")
        
    else:
        print("\n❌ Could not fix automatically.")
        print("💡 Try manually installing Pydantic v1:")
        print("   pip uninstall pydantic pydantic-settings")
        print("   pip install pydantic==1.10.12")

if __name__ == "__main__":
    main()