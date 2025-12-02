import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from app.services.remaker import RemakerClient
import os

@pytest.fixture
def anyio_backend():
    return 'asyncio'

@pytest.mark.anyio
async def test_swap_face_single():
    client = RemakerClient()
    client.api_key = "test_key"
    
    with patch("app.services.remaker.httpx.AsyncClient") as mock_client:
        mock_post_response = MagicMock()
        mock_post_response.status_code = 200
        mock_post_response.json.return_value = {"code": 100000, "result": {"job_id": "job123"}}
        mock_post = AsyncMock(return_value=mock_post_response)
        
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {"code": 100000, "result": {"output_image_url": ["http://result.com/img.jpg"]}}
        mock_get = AsyncMock(return_value=mock_get_response)
        
        mock_instance = mock_client.return_value
        mock_instance.__aenter__.return_value = mock_instance
        mock_instance.post = mock_post
        mock_instance.get = mock_get
        
        # Create dummy files
        with open("dummy_target.jpg", "wb") as f: f.write(b"target")
        with open("dummy_source.jpg", "wb") as f: f.write(b"source")
        
        try:
            result = await client.swap_face("dummy_target.jpg", ["dummy_source.jpg"])
            
            assert result == "http://result.com/img.jpg"
            # Verify POST called to create-job
            assert mock_post.called
            args, kwargs = mock_post.call_args
            assert "/face-swap/create-job" in args[0]
            assert "target_image" in kwargs["files"]
            assert "swap_image" in kwargs["files"]
            
        finally:
            if os.path.exists("dummy_target.jpg"): os.remove("dummy_target.jpg")
            if os.path.exists("dummy_source.jpg"): os.remove("dummy_source.jpg")

@pytest.mark.anyio
async def test_swap_face_multiple_manual():
    client = RemakerClient()
    client.api_key = "test_key"
    
    with patch("app.services.remaker.httpx.AsyncClient") as mock_client:
        mock_post_response = MagicMock()
        mock_post_response.status_code = 200
        mock_post_response.json.return_value = {"code": 100000, "result": {"job_id": "job456"}}
        mock_post = AsyncMock(return_value=mock_post_response)
        
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {"code": 100000, "result": {"output_image_url": ["http://result.com/multi.jpg"]}}
        mock_get_response.content = b"dummy_image_content"
        mock_get = AsyncMock(return_value=mock_get_response)
        
        mock_instance = mock_client.return_value
        mock_instance.__aenter__.return_value = mock_instance
        mock_instance.post = mock_post
        mock_instance.get = mock_get
        
        with open("dummy_target.jpg", "wb") as f: f.write(b"target")
        with open("dummy_source1.jpg", "wb") as f: f.write(b"source1")
        with open("dummy_source2.jpg", "wb") as f: f.write(b"source2")
        
        # Mock PIL
        with patch("app.services.remaker.Image") as mock_image:
            mock_img_instance = MagicMock()
            mock_img_instance.size = (100, 100)
            # Mock save to actually create files so _swap_single can open them
            def side_effect_save(path, *args, **kwargs):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(b"dummy_split_content")
            
            mock_crop = MagicMock()
            mock_crop.save.side_effect = side_effect_save
            mock_img_instance.crop.return_value = mock_crop

            mock_image.open.return_value.__enter__.return_value = mock_img_instance
            mock_image.new.return_value = mock_img_instance
            
            try:
                result = await client.swap_face("dummy_target.jpg", ["dummy_source1.jpg", "dummy_source2.jpg"], use_multiswap=False)
                
                # Should return a local path because it stitches manually
                assert "/static/results/" in result
                
            finally:
                if os.path.exists("dummy_target.jpg"): os.remove("dummy_target.jpg")
                if os.path.exists("dummy_source1.jpg"): os.remove("dummy_source1.jpg")
                if os.path.exists("dummy_source2.jpg"): os.remove("dummy_source2.jpg")

@pytest.mark.anyio
async def test_swap_face_multiple_native():
    client = RemakerClient()
    client.api_key = "test_key"
    
    with patch("app.services.remaker.httpx.AsyncClient") as mock_client:
        mock_post_response = MagicMock()
        mock_post_response.status_code = 200
        mock_post_response.json.return_value = {"code": 100000, "result": {"job_id": "job789"}}
        mock_post = AsyncMock(return_value=mock_post_response)
        
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {"code": 100000, "result": {"output_image_url": ["http://result.com/native_multi.jpg"]}}
        mock_get = AsyncMock(return_value=mock_get_response)
        
        mock_instance = mock_client.return_value
        mock_instance.__aenter__.return_value = mock_instance
        mock_instance.post = mock_post
        mock_instance.get = mock_get
        
        with open("dummy_target.jpg", "wb") as f: f.write(b"target")
        with open("dummy_source1.jpg", "wb") as f: f.write(b"source1")
        with open("dummy_source2.jpg", "wb") as f: f.write(b"source2")
        
        try:
            result = await client.swap_face("dummy_target.jpg", ["dummy_source1.jpg", "dummy_source2.jpg"], use_multiswap=True)
            
            assert result == "http://result.com/native_multi.jpg"
            # Verify POST called to create-job with multiple files
            assert mock_post.called
            args, kwargs = mock_post.call_args
            assert "/face-swap/create-job" in args[0]
            
            # Check if multiple swap_image files were passed
            files = kwargs["files"]
            # files is a list of tuples: [('target_image', file), ('swap_image', file), ('swap_image', file)]
            swap_images = [f for k, f in files if k == "swap_image"]
            assert len(swap_images) == 2
            
        finally:
            if os.path.exists("dummy_target.jpg"): os.remove("dummy_target.jpg")
            if os.path.exists("dummy_source1.jpg"): os.remove("dummy_source1.jpg")
            if os.path.exists("dummy_source2.jpg"): os.remove("dummy_source2.jpg")
