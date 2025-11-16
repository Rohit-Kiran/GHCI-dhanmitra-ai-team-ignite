#!/usr/bin/env python3
"""
DhanMitra Backend - Quick Start Script
Automated setup and launch for development
"""

import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def check_python_version():
    """Check if Python version is 3.8+"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required, you have {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_mysql():
    """Check if MySQL is installed and running"""
    print("\n🗄️  Checking MySQL...")
    try:
        result = subprocess.run(
            ['mysql', '--version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"✅ MySQL installed: {result.stdout.strip()}")
            return True
        else:
            print("❌ MySQL not found")
            return False
    except FileNotFoundError:
        print("❌ MySQL not found. Please install MySQL 8.0+")
        return False


def check_dependencies():
    """Check if required Python packages are installed"""
    print("\n📦 Checking dependencies...")
    required = [
        'flask',
        'flask_sqlalchemy',
        'pymysql',
        'flask_cors',
        'sqlalchemy'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


def check_env_file():
    """Check if .env file exists"""
    print("\n⚙️  Checking configuration...")
    env_path = Path('.env')
    
    if not env_path.exists():
        print("❌ .env file not found")
        print("Creating .env from .env.example...")
        
        example_path = Path('.env.example')
        if example_path.exists():
            import shutil
            shutil.copy(example_path, env_path)
            print("✅ Created .env file")
            print("⚠️  Please edit .env and update MySQL credentials!")
            return False
        else:
            print("❌ .env.example not found")
            return False
    
    print("✅ .env file exists")
    return True


def check_database():
    """Check if database exists"""
    print("\n🔍 Checking database...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    db_name = os.getenv('DB_NAME', 'dhanmitra')
    db_user = os.getenv('DB_USER', 'root')
    db_pass = os.getenv('DB_PASS', '')
    db_host = os.getenv('DB_HOST', 'localhost')
    
    try:
        import pymysql
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_pass
        )
        
        cursor = connection.cursor()
        cursor.execute("SHOW DATABASES LIKE %s", (db_name,))
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if result:
            print(f"✅ Database '{db_name}' exists")
            return True
        else:
            print(f"⚠️  Database '{db_name}' not found")
            print(f"\nCreate it with:")
            print(f"  mysql -u {db_user} -p")
            print(f"  CREATE DATABASE {db_name};")
            return False
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("\nPlease check:")
        print("  1. MySQL is running")
        print("  2. Credentials in .env are correct")
        return False


def initialize_database():
    """Initialize database with manage.py"""
    print("\n🔧 Initializing database...")
    
    try:
        result = subprocess.run(
            [sys.executable, 'manage.py', 'setup'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(result.stdout)
            print("✅ Database initialized successfully")
            return True
        else:
            print(f"❌ Database initialization failed:\n{result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False


def start_server():
    """Start Flask development server"""
    print_header("Starting Flask Server")
    
    print("🚀 Starting server on http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([sys.executable, '-m', 'app'])
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped")


def main():
    """Main setup flow"""
    print_header("DhanMitra Backend - Quick Start")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check MySQL
    mysql_ok = check_mysql()
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️  Please install dependencies first:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    
    # Check .env
    env_ok = check_env_file()
    
    if not env_ok:
        print("\n⚠️  Please configure .env file before continuing")
        sys.exit(1)
    
    if not mysql_ok:
        print("\n⚠️  Please install and start MySQL before continuing")
        sys.exit(1)
    
    # Check database
    db_exists = check_database()
    
    if not db_exists:
        print("\n❓ Would you like to initialize the database now? (y/n): ", end='')
        response = input().strip().lower()
        
        if response == 'y':
            if not initialize_database():
                sys.exit(1)
        else:
            print("\n⚠️  Please initialize database before starting server:")
            print("   python manage.py setup")
            sys.exit(1)
    
    print_header("All checks passed! ✅")
    
    # Start server
    print("❓ Start the development server? (y/n): ", end='')
    response = input().strip().lower()
    
    if response == 'y':
        start_server()
    else:
        print("\n✅ Setup complete! Start server when ready:")
        print("   python -m app")


if __name__ == '__main__':
    main()
