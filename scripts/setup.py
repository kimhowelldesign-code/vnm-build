#!/usr/bin/env python3
"""
VetNearMe Setup Script
Automates initial setup and verification
"""
import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_python_version():
    """Verify Python version is 3.9+"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"❌ Python 3.9+ required. You have {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_env_file():
    """Check if .env file exists"""
    print("\nChecking environment configuration...")
    if not os.path.exists('.env'):
        print("⚠️  .env file not found")
        print("   Creating .env from .env.example...")
        if os.path.exists('.env.example'):
            subprocess.run(['cp', '.env.example', '.env'])
            print("✅ Created .env file")
            print("⚠️  Please edit .env and add your API keys")
            return False
        else:
            print("❌ .env.example not found")
            return False
    print("✅ .env file exists")
    return True

def check_virtual_env():
    """Check if running in virtual environment"""
    print("\nChecking virtual environment...")
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Running in virtual environment")
        return True
    else:
        print("⚠️  Not running in virtual environment")
        print("   Recommended: python -m venv venv && source venv/bin/activate")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print("\nInstalling dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                      check=True, capture_output=True)
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def initialize_database():
    """Initialize SQLAlchemy database"""
    print("\nInitializing local database...")
    try:
        subprocess.run([sys.executable, 'database/models.py'], check=True)
        print("✅ Database initialized")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to initialize database: {e}")
        return False

def test_imports():
    """Test if key modules can be imported"""
    print("\nTesting module imports...")
    modules = [
        'fastapi',
        'uvicorn',
        'sqlalchemy',
        'sentence_transformers',
        'pinecone'
    ]

    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - not installed")
            all_ok = False

    return all_ok

def check_api_keys():
    """Check if required API keys are set"""
    print("\nChecking API keys in .env...")

    if not os.path.exists('.env'):
        print("❌ .env file not found")
        return False

    from dotenv import load_dotenv
    load_dotenv()

    required_keys = [
        'PINECONE_API_KEY',
        'OPENAI_API_KEY'
    ]

    all_set = True
    for key in required_keys:
        value = os.getenv(key)
        if not value or value.startswith('your_'):
            print(f"⚠️  {key} not set")
            all_set = False
        else:
            print(f"✅ {key} configured")

    return all_set

def main():
    """Run setup checks and initialization"""
    print_header("VetNearMe Content Optimization - Setup")

    # Change to project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    os.chdir(project_root)

    print(f"Project directory: {project_root}\n")

    # Run all checks
    checks = {
        'Python version': check_python_version(),
        'Virtual environment': check_virtual_env(),
        'Environment file': check_env_file(),
    }

    # Install dependencies
    if checks['Python version']:
        print_header("Installing Dependencies")
        checks['Dependencies'] = install_dependencies()

        if checks['Dependencies']:
            checks['Module imports'] = test_imports()

    # Initialize database
    if checks.get('Dependencies', False):
        print_header("Database Setup")
        checks['Database'] = initialize_database()

    # Check API keys
    if checks.get('Environment file', False):
        print_header("API Configuration")
        checks['API keys'] = check_api_keys()

    # Summary
    print_header("Setup Summary")

    all_passed = all(checks.values())

    for check, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"{status} {check}")

    print()

    if all_passed:
        print("🎉 Setup complete! You can now:")
        print()
        print("   1. Run the API:")
        print("      uvicorn api.main:app --reload")
        print()
        print("   2. Initialize Pinecone:")
        print("      python database/init_pinecone.py")
        print()
        print("   3. Run tests:")
        print("      pytest tests/")
        print()
    else:
        print("⚠️  Setup incomplete. Please resolve the issues above.")
        print()
        print("Next steps:")
        if not checks.get('Environment file', True):
            print("   - Edit .env file and add your API keys")
        if not checks.get('Virtual environment', True):
            print("   - Create and activate a virtual environment")
        if not checks.get('Dependencies', True):
            print("   - Install dependencies: pip install -r requirements.txt")
        print()

    print_header("Setup Complete")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
