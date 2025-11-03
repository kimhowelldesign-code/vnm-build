"""
Pytest configuration and fixtures for VetNearMe tests
"""
import pytest
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

@pytest.fixture
def test_env():
    """Set up test environment variables"""
    test_vars = {
        'DATABASE_URL': 'sqlite:///:memory:',
        'PINECONE_API_KEY': 'test-key',
        'OPENAI_API_KEY': 'test-key',
        'ENVIRONMENT': 'test'
    }

    # Save original values
    original_values = {}
    for key, value in test_vars.items():
        original_values[key] = os.getenv(key)
        os.environ[key] = value

    yield test_vars

    # Restore original values
    for key, value in original_values.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value

@pytest.fixture
def sample_location():
    """Sample location data for testing"""
    return {
        'city': 'Tampa',
        'state': 'FL',
        'lat': 27.9506,
        'lng': -82.4572
    }

@pytest.fixture
def sample_content():
    """Sample content data for testing"""
    return {
        'post_id': '123',
        'title': 'Emergency Pet Care in Tampa',
        'content': 'When your pet faces a medical emergency in Tampa, knowing where to go can save precious time...',
        'category': 'emergency',
        'climate_zones': ['humid subtropical'],
        'cities_used': ['Tampa']
    }
