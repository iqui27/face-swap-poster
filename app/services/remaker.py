import httpx
from typing import List, Optional, Any
from app.config import settings
import asyncio
import zipfile
import io
import os
try:
    from PIL import Image
except ImportError:
    Image = None

class RemakerClient:
    def __init__(self):
        self.api_key = settings.REMAKER_API_KEY
        self.base_url = "https://developer.remaker.ai/api/remaker/v1"

    async def swap_face(self, target_image_path: str, source_image_paths: List[str], use_multiswap: bool = False) -> Optional[str]:
        """
        Swaps faces in the target image using source images.
        Handles both single (1 person) and multiple (2 people) face swaps.
        """
        print(f"DEBUG: Starting swap_face. Target: {target_image_path}, Sources: {source_image_paths}, Use Multiswap: {use_multiswap}")
        
        if not self.api_key:
            print("ERROR: REMAKER_API_KEY is not set.")
            return None

        if not os.path.exists(target_image_path):
            print(f"ERROR: Target image not found at {target_image_path}")
            return None

        try:
            if len(source_image_paths) == 1:
                print("DEBUG: Mode = Single Face Swap")
                return await self._swap_single(target_image_path, source_image_paths[0])
            else:
                if use_multiswap:
                    print("DEBUG: Mode = Native Multi Face Swap")
                    return await self._swap_multiple_native(target_image_path, source_image_paths)
                else:
                    print("DEBUG: Mode = Manual Multi Face Swap (Split & Stitch)")
                    return await self._swap_multiple(target_image_path, source_image_paths)
        except Exception as e:
            print(f"EXCEPTION in swap_face: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def _swap_single(self, target_path: str, source_path: str) -> Optional[str]:
        """Handles 1-person face swap."""
        url = f"{self.base_url}/face-swap/create-job"
        headers = {"Authorization": self.api_key}
        
        print(f"DEBUG: Sending POST to {url}")
        async with httpx.AsyncClient() as client:
            # Prepare files
            try:
                files = {
                    "target_image": open(target_path, "rb"),
                    "swap_image": open(source_path, "rb")
                }
            except FileNotFoundError as e:
                print(f"ERROR: File not found during open: {e}")
                return None
            
            try:
                response = await client.post(url, headers=headers, files=files, timeout=60.0)
            finally:
                # Close files
                files["target_image"].close()
                files["swap_image"].close()
            
            print(f"DEBUG: API Response Status: {response.status_code}")
            print(f"DEBUG: API Response Body: {response.text}")

            if response.status_code == 200:
                data = response.json()
                if data.get("code") == 100000 and "result" in data:
                    job_id = data["result"]["job_id"]
                    print(f"DEBUG: Job created. ID: {job_id}")
                    return await self._poll_job(job_id, "face-swap")
                else:
                    print(f"ERROR: Remaker API Error (Create): {data}")
            else:
                print(f"ERROR: Remaker API HTTP Error: {response.status_code} - {response.text}")
        return None

    async def _swap_multiple_native(self, target_path: str, source_paths: List[str]) -> Optional[str]:
        """
        Handles multi-person face swap using Remaker's native multiple face swap API.
        
        Process:
        1. Detect faces in target image to get coordinates
        2. Sort faces by X position (left to right)
        3. Create a ZIP file with source images (matching face order)
        4. Call create-swap with target_image and model_face (ZIP)
        """
        print(f"DEBUG: Starting Native Multi-Swap")
        print(f"DEBUG: Number of source images: {len(source_paths)}")
        
        # Step 1: Detect faces in target image
        print("DEBUG: Step 1 - Detecting faces in target image...")
        face_coords = await self._detect_faces(target_path)
        
        if not face_coords:
            print("ERROR: Failed to detect faces in target image")
            return None
        
        print(f"DEBUG: Detected {len(face_coords)} faces")
        print(f"DEBUG: Face coordinates (raw): {face_coords}")
        
        # Sort faces by X position (left to right) to ensure consistent ordering
        # Each coord is [x1, y1, x2, y2] - sort by x1 (left edge)
        sorted_face_indices = sorted(range(len(face_coords)), key=lambda i: face_coords[i][0])
        print(f"DEBUG: Face order (left to right): {sorted_face_indices}")
        
        if len(face_coords) != len(source_paths):
            print(f"WARNING: Number of detected faces ({len(face_coords)}) != source images ({len(source_paths)})")
        
        # Step 2: Create ZIP file with source images in the ORIGINAL detection order
        # The API expects files named by their position in the detection order
        print("DEBUG: Step 2 - Creating ZIP file with source images...")
        zip_buffer = io.BytesIO()
        
        try:
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Map source images to face positions
                # source_paths[0] = person on the left -> goes to the leftmost face
                # source_paths[1] = person on the right -> goes to the rightmost face
                for source_idx, face_idx in enumerate(sorted_face_indices):
                    if source_idx >= len(source_paths):
                        break
                    src_path = source_paths[source_idx]
                    if not os.path.exists(src_path):
                        print(f"ERROR: Source image not found: {src_path}")
                        return None
                    # Name file by the ORIGINAL face detection index
                    filename = f"{face_idx}.jpg"
                    zip_file.write(src_path, filename)
                    print(f"DEBUG: Added {src_path} as {filename} to ZIP (source {source_idx} -> face {face_idx})")
            
            zip_buffer.seek(0)
            print(f"DEBUG: ZIP file created, size: {len(zip_buffer.getvalue())} bytes")
            
        except Exception as e:
            print(f"ERROR: Failed to create ZIP file: {e}")
            return None
        
        # Step 3: Call create-swap API
        print("DEBUG: Step 3 - Calling create-swap API...")
        url = f"{self.base_url}/face-detect/create-swap"
        headers = {"Authorization": self.api_key}
        
        async with httpx.AsyncClient() as client:
            try:
                target_file = open(target_path, "rb")
                files = {
                    "target_image": ("target.jpg", target_file, "image/jpeg"),
                    "model_face": ("faces.zip", zip_buffer, "application/zip")
                }
                
                response = await client.post(url, headers=headers, files=files, timeout=60.0)
                target_file.close()
                
            except Exception as e:
                print(f"ERROR: Failed to call create-swap API: {e}")
                return None
            
            print(f"DEBUG: API Response Status: {response.status_code}")
            print(f"DEBUG: API Response Body: {response.text}")

            if response.status_code == 200:
                data = response.json()
                if data.get("code") == 100000 and "result" in data:
                    job_id = data["result"]["job_id"]
                    print(f"DEBUG: Multi-swap job created. ID: {job_id}")
                    # Poll using face-detect endpoint
                    return await self._poll_job(job_id, "face-detect/face-detect")
                else:
                    print(f"ERROR: Remaker API Error (Create): {data}")
            else:
                print(f"ERROR: Remaker API HTTP Error: {response.status_code} - {response.text}")
        
        return None

    async def _swap_multiple(self, target_path: str, source_paths: List[str]) -> Optional[str]:
        """
        Handles 2-person face swap by manually splitting the image, 
        swapping each half individually, and stitching them back.
        """
        print("DEBUG: Starting Manual Multi-Swap (Split & Stitch)")
        
        if Image is None:
            print("ERROR: Pillow library not found. Cannot perform manual multi-swap.")
            return None
        
        # Ensure results directory exists
        results_dir = "app/static/results"
        os.makedirs(results_dir, exist_ok=True)
        
        left_path = f"{results_dir}/temp_left.jpg"
        right_path = f"{results_dir}/temp_right.jpg"

        try:
            # 1. Open Target Image
            with Image.open(target_path) as img:
                width, height = img.size
                half_width = width // 2
                
                # 2. Split Image
                left_part = img.crop((0, 0, half_width, height))
                right_part = img.crop((half_width, 0, width, height))
                
                # 3. Save Temp Halves
                left_part.save(left_path)
                right_part.save(right_path)
                
                print(f"DEBUG: Split image into {left_path} and {right_path}")

            # 4. Swap Faces Individually
            # Assuming source_paths[0] is for Left, source_paths[1] is for Right
            # (User photo 0 -> Left, User photo 1 -> Right)
            
            print("DEBUG: Swapping Left Side...")
            left_result_url = await self._swap_single(left_path, source_paths[0])
            if not left_result_url:
                print("ERROR: Failed to swap left side.")
                return None
                
            print("DEBUG: Swapping Right Side...")
            right_result_url = await self._swap_single(right_path, source_paths[1])
            if not right_result_url:
                print("ERROR: Failed to swap right side.")
                return None

            # 5. Download Results
            print("DEBUG: Downloading results to stitch...")
            async with httpx.AsyncClient() as client:
                left_resp = await client.get(left_result_url)
                right_resp = await client.get(right_result_url)
                
                if left_resp.status_code != 200 or right_resp.status_code != 200:
                    print("ERROR: Failed to download swap results.")
                    return None
                
                left_img_bytes = io.BytesIO(left_resp.content)
                right_img_bytes = io.BytesIO(right_resp.content)

            # 6. Stitch Images
            with Image.open(left_img_bytes) as left_res_img, Image.open(right_img_bytes) as right_res_img:
                # Resize if necessary (API might change dimensions slightly, though unlikely for swap)
                # But to be safe, we create a new canvas of original size
                
                final_img = Image.new('RGB', (width, height))
                
                # Resize halves to match original split dimensions if needed
                left_res_img = left_res_img.resize((half_width, height))
                right_res_img = right_res_img.resize((width - half_width, height))
                
                final_img.paste(left_res_img, (0, 0))
                final_img.paste(right_res_img, (half_width, 0))
                
                # 7. Save Final Result
                import uuid
                filename = f"swap_{uuid.uuid4()}.jpg"
                final_path = f"{results_dir}/{filename}"
                final_img.save(final_path)
                
                print(f"DEBUG: Stitched image saved to {final_path}")
                
                # Return URL path relative to server
                return f"/static/results/{filename}"

        except Exception as e:
            print(f"EXCEPTION in _swap_multiple: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            # Cleanup temp files
            if os.path.exists(left_path): os.remove(left_path)
            if os.path.exists(right_path): os.remove(right_path)

    async def _detect_faces(self, target_path: str) -> Optional[List]:
        """Detects faces in the target image."""
        url = f"{self.base_url}/face-detect/create-detect"
        headers = {"Authorization": self.api_key}
        
        print(f"DEBUG: Detecting faces in {target_path}")
        async with httpx.AsyncClient() as client:
            try:
                files = {"target_image": open(target_path, "rb")}
                response = await client.post(url, headers=headers, files=files, timeout=30.0)
                files["target_image"].close()
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("code") == 100000 and "result" in data:
                        job_id = data["result"]["job_id"]
                        # Poll for detection result
                        result = await self._poll_job(job_id, "face-detect/face-detect")
                        # The result of detection poll is slightly different, it returns coordinates
                        # But _poll_job returns output_image_url[0] which is NOT what we want here.
                        # We need the raw result from _poll_job or modify _poll_job to return full result.
                        # Let's modify _poll_job to be more generic or handle detection specifically.
                        # Actually, _poll_job returns the URL of the processed image usually.
                        # For detection, it returns coordinates?
                        # The doc says: "output_image_url": [ [ [x,y,w,h], ... ] ]
                        # So it returns a list of lists of coordinates?
                        # Wait, the doc says "output_image_url": [ [ [coords], [coords] ] ]
                        # It seems it returns the coordinates IN PLACE of the URL?
                        # Let's inspect the _poll_job logic.
                        return result
                    else:
                        print(f"ERROR: Detect API Error: {data}")
                else:
                    print(f"ERROR: Detect HTTP Error: {response.status_code}")
            except Exception as e:
                print(f"ERROR: Exception in detect_faces: {e}")
        return None

    async def _poll_job(self, job_id: str, endpoint_prefix: str, max_attempts: int = 60, interval: float = 3.0) -> Optional[Any]:
        """Polls the job status until completion."""
        url = f"{self.base_url}/{endpoint_prefix}/{job_id}"
        headers = {"Authorization": self.api_key}
        
        print(f"DEBUG: Polling {url} (max {max_attempts} attempts, {interval}s interval)")
        async with httpx.AsyncClient() as client:
            for i in range(max_attempts): 
                response = await client.get(url, headers=headers, timeout=15.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("code") == 100000 and "result" in data:
                        result = data["result"]
                        
                        # Handle Detection Result (List of coordinates)
                        if "output_image_url" in result:
                            outputs = result["output_image_url"]
                            # Detection returns [[coords], [coords]]
                            # Swap returns [url]
                            if isinstance(outputs, list) and len(outputs) > 0:
                                # Check if it's a list of lists (coordinates) or list of strings (URL)
                                first_item = outputs[0]
                                if isinstance(first_item, list):
                                    # It's coordinates (Detection)
                                    # The API returns [ [ [x,y,w,h], ... ] ] - nested?
                                    # Let's return the whole list
                                    print(f"DEBUG: Detection Success! Found {len(first_item)} faces.")
                                    return first_item
                                elif isinstance(first_item, str):
                                    # It's a URL (Swap)
                                    print(f"DEBUG: Swap Success! Result URL: {first_item}")
                                    return first_item
                            
                            print(f"DEBUG: Polling attempt {i}: output_image_url empty or invalid format: {result}")
                        else:
                            print(f"DEBUG: Polling attempt {i}: waiting for result...")
                    elif data.get("code") == 300102:
                        print(f"DEBUG: Polling attempt {i}: Job processing (300102)...")
                    else:
                        print(f"ERROR: Polling Error: {data}")
                        return None
                else:
                    print(f"ERROR: Polling HTTP Error: {response.status_code}")
                
                await asyncio.sleep(interval) 
                
        print("ERROR: Polling timed out.")
        return None
