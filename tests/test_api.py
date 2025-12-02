import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from unittest.mock import MagicMock, patch

client = TestClient(app)

def test_get_posters():
    response = client.get("/api/posters")
    assert response.status_code == 200
    data = response.json()
    assert "movies" in data
    assert len(data["movies"]) == 14
    assert data["movies"][0]["id"] == "johnny"
    assert "variations" in data["movies"][0]

@patch("app.services.remaker.RemakerClient.swap_face")
def test_swap_faces_mock(mock_swap):
    # Mock the RemakerClient response
    mock_swap.return_value = "http://example.com/result.jpg"
    
    # Create dummy image files
    files = [
        ("user_images", ("person1.jpg", b"fakeimagebytes", "image/jpeg"))
    ]
    
    # Test data
    data = {
        "poster_id": "johnny_v1", # Using a variation ID
        "person_count": 1
    }
    
    with patch("app.api.routes.remaker_client.swap_face") as mock_route_swap:
        mock_route_swap.return_value = "http://example.com/result.jpg"
        
        response = client.post("/api/swap", data=data, files=files)
        
        assert response.status_code == 200
        json_response = response.json()
        assert json_response["success"] is True
        assert json_response["result_url"] == "http://example.com/result.jpg"

def test_swap_faces_invalid_count():
    files = [
        ("user_images", ("person1.jpg", b"fakeimagebytes", "image/jpeg"))
    ]
    data = {
        "poster_id": "johnny_2_v1", # Expects 2
        "person_count": 2 
    }
    
    # Sending 1 file but saying count is 2 (and Tropa expects 2)
    response = client.post("/api/swap", data=data, files=files)
    assert response.status_code == 400
