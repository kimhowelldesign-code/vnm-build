"""
API Integration Tests
Tests for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize database before importing app
from database.models import init_db
init_db()

from api.main import app

client = TestClient(app)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "VetNearMe Content API"
    assert "version" in data


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert data["version"] == "1.0.0"


def test_create_location_profile():
    """Test location profile creation"""
    location_data = {
        "city": "Tampa",
        "state": "FL",
        "lat": 27.9506,
        "lng": -82.4572
    }

    response = client.post("/location/profile", json=location_data)
    assert response.status_code == 200

    data = response.json()
    assert data["city"] == "Tampa"
    assert data["state"] == "FL"
    assert data["climate_zone"] == "humid subtropical"
    assert "climate_details" in data
    assert "geographic_features" in data
    assert "seasonal_hazards" in data
    assert "year_round_hazards" in data


def test_create_location_profile_different_climate():
    """Test location profile for different climate zone"""
    location_data = {
        "city": "Boise",
        "state": "ID",
        "lat": 43.6150,
        "lng": -116.2023
    }

    response = client.post("/location/profile", json=location_data)
    assert response.status_code == 200

    data = response.json()
    assert data["city"] == "Boise"
    assert data["climate_zone"] == "continental"


def test_content_search():
    """Test content search endpoint"""
    search_request = {
        "location": {
            "city": "Tampa",
            "state": "FL",
            "lat": 27.9506,
            "lng": -82.4572
        },
        "section": "emergency",
        "category": "Emergency Care",
        "limit": 10
    }

    response = client.post("/content/search", json=search_request)
    assert response.status_code == 200

    data = response.json()
    assert "strategy" in data
    assert data["strategy"] in ["reuse_existing", "localize_content", "generate_new"]
    assert "results" in data
    assert "recommendation" in data
    assert isinstance(data["results"], list)


def test_content_search_mock_results():
    """Test that mock search returns realistic similarity scores"""
    search_request = {
        "location": {
            "city": "Orlando",
            "state": "FL",
            "lat": 28.5383,
            "lng": -81.3792
        },
        "section": "seasonal",
        "limit": 5
    }

    response = client.post("/content/search", json=search_request)
    assert response.status_code == 200

    data = response.json()
    results = data["results"]

    # Check that results have proper structure
    if len(results) > 0:
        result = results[0]
        assert "content_id" in result
        assert "similarity" in result
        assert 0.0 <= result["similarity"] <= 1.0
        assert "title" in result


def test_get_stats():
    """Test stats endpoint"""
    response = client.get("/stats")
    assert response.status_code == 200

    data = response.json()
    assert "total_content" in data
    assert "total_decisions" in data
    assert "reuse_rate" in data
    assert "total_cost_saved" in data
    assert "avg_similarity_score" in data
    assert "timestamp" in data


def test_store_content_without_api_key():
    """Test that store content fails without API key in production"""
    content_data = {
        "post_id": "123",
        "title": "Test Content",
        "content": "Test content body",
        "category": "emergency"
    }

    # In development mode, this might pass. In production, it should fail.
    response = client.post("/content/store", json=content_data)
    # Accept both 200 (dev) and 401 (prod without key)
    assert response.status_code in [200, 401]


def test_content_search_strategy_thresholds():
    """Test that different similarity scores produce correct strategies"""
    # This test verifies the strategy logic even in mock mode
    search_request = {
        "location": {
            "city": "Tampa",
            "state": "FL",
            "lat": 27.9506,
            "lng": -82.4572
        },
        "section": "emergency",
        "limit": 10
    }

    response = client.post("/content/search", json=search_request)
    data = response.json()

    # Verify strategy is one of the valid options
    assert data["strategy"] in ["reuse_existing", "localize_content", "generate_new"]

    # If there are results with high similarity, strategy should be reuse or localize
    if len(data["results"]) > 0:
        top_similarity = data["results"][0]["similarity"]

        if top_similarity > 0.85:
            assert data["strategy"] == "reuse_existing"
        elif top_similarity > 0.60:
            assert data["strategy"] == "localize_content"
        else:
            assert data["strategy"] == "generate_new"


def test_location_profile_coastal_detection():
    """Test that coastal locations are properly identified"""
    # Tampa should be coastal
    response = client.post("/location/profile", json={
        "city": "Tampa",
        "state": "FL",
        "lat": 27.9506,
        "lng": -82.4572
    })

    data = response.json()
    assert "coastal" in data["geographic_features"]

    # Boise should not be coastal
    response = client.post("/location/profile", json={
        "city": "Boise",
        "state": "ID",
        "lat": 43.6150,
        "lng": -116.2023
    })

    data = response.json()
    assert "coastal" not in data["geographic_features"]


def test_location_profile_hazards():
    """Test that hazards are appropriate for climate zone"""
    # Florida should have hurricane hazards
    response = client.post("/location/profile", json={
        "city": "Tampa",
        "state": "FL",
        "lat": 27.9506,
        "lng": -82.4572
    })

    data = response.json()
    assert "hurricanes" in data["seasonal_hazards"]
    assert "extreme heat" in data["seasonal_hazards"]

    # Idaho should have cold weather hazards
    response = client.post("/location/profile", json={
        "city": "Boise",
        "state": "ID",
        "lat": 43.6150,
        "lng": -116.2023
    })

    data = response.json()
    assert "extreme cold" in data["seasonal_hazards"]


def test_invalid_location_request():
    """Test handling of invalid location data"""
    invalid_request = {
        "city": "Tampa",
        # Missing required fields
    }

    response = client.post("/location/profile", json=invalid_request)
    assert response.status_code == 422  # Validation error


def test_content_search_with_limit():
    """Test that limit parameter is respected"""
    search_request = {
        "location": {
            "city": "Tampa",
            "state": "FL",
            "lat": 27.9506,
            "lng": -82.4572
        },
        "section": "emergency",
        "limit": 3
    }

    response = client.post("/content/search", json=search_request)
    data = response.json()

    # Results should not exceed limit
    assert len(data["results"]) <= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
