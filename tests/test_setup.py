"""
Integration test to verify complete setup
"""
import pytest
import os
import sys

def test_database_file_exists():
    """Test that database file was created"""
    db_path = 'database/vetnearme.db'
    assert os.path.exists(db_path), f"Database file not found at {db_path}"
    assert os.path.getsize(db_path) > 0, "Database file is empty"

def test_env_file_exists():
    """Test that .env file was created"""
    assert os.path.exists('.env'), ".env file not found"

def test_required_packages():
    """Test that all required packages can be imported"""
    required_packages = [
        'fastapi',
        'uvicorn',
        'sqlalchemy',
        'pandas',
        'pinecone',
        'sentence_transformers',
    ]
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            pytest.fail(f"Required package '{package}' not installed")

def test_database_models():
    """Test that database models can be imported"""
    from database import (
        ContentMapping,
        LocationProfile,
        ContentStrategy,
        SystemMetrics
    )
    
    assert ContentMapping.__tablename__ == 'content_mappings'
    assert LocationProfile.__tablename__ == 'location_profiles'
    assert ContentStrategy.__tablename__ == 'content_strategies'
    assert SystemMetrics.__tablename__ == 'system_metrics'

def test_database_connection():
    """Test database connection"""
    from database.models import SessionLocal, ContentMapping
    
    db = SessionLocal()
    try:
        count = db.query(ContentMapping).count()
        assert count == 0, "Database should be empty initially"
    finally:
        db.close()

def test_project_structure():
    """Test that all required directories exist"""
    required_dirs = [
        'api',
        'database',
        'scripts',
        'tests',
        'docs',
        'wordpress-plugin',
        'make-blueprints'
    ]
    
    for dir_name in required_dirs:
        assert os.path.isdir(dir_name), f"Directory '{dir_name}' not found"

def test_required_files():
    """Test that all required files exist"""
    required_files = [
        'requirements.txt',
        'README.md',
        '.gitignore',
        '.env.example',
        'Makefile',
        'database/models.py',
        'database/init_pinecone.py',
        'database/__init__.py'
    ]
    
    for file_path in required_files:
        assert os.path.exists(file_path), f"Required file '{file_path}' not found"
