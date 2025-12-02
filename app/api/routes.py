from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
from app.config import settings
from app.services.remaker import RemakerClient
import shutil
import os
import uuid

router = APIRouter()
remaker_client = RemakerClient()

@router.get("/posters")
async def get_posters():
    """Returns the list of available movies (formerly posters)."""
    return {"movies": settings.MOVIES}

@router.post("/swap")
async def swap_faces(
    poster_id: str = Form(...), # This will now be the variation ID
    person_count: int = Form(...),
    user_images: List[UploadFile] = File(...),
    use_multiswap: bool = Form(False)
):
    """
    Handles the face swap request.
    """
    # 1. Find the variation in the nested structure
    variation = None
    movie = None
    
    for m in settings.MOVIES:
        for v in m["variations"]:
            if v["id"] == poster_id:
                variation = v
                movie = m
                break
        if variation:
            break
            
    if not variation:
        raise HTTPException(status_code=404, detail="Variation not found")

    # 2. Validate Person Count
    if len(user_images) != person_count:
         raise HTTPException(status_code=400, detail=f"Expected {person_count} images, got {len(user_images)}")

    # 3. Save User Images
    upload_dir = "app/static/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    saved_user_image_paths = []
    for image in user_images:
        file_path = f"{upload_dir}/{uuid.uuid4()}_{image.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        saved_user_image_paths.append(file_path)

    # 4. Get Poster Image Path (Variation Image)
    poster_path = f"app/static/posters/{variation['image']}"
    if not os.path.exists(poster_path):
        print(f"ERROR: Poster not found at {poster_path}")
        return {
            "success": False,
            "message": f"Imagem do poster não encontrada: {variation['image']}"
        }

    # 5. Call Remaker API
    result_url = await remaker_client.swap_face(poster_path, saved_user_image_paths, use_multiswap=use_multiswap)
    
    if result_url:
        return {
            "success": True,
            "result_url": result_url,
            "message": "Swap successful"
        }
    else:
        print("API Call failed.")
        return {
            "success": False,
            "message": "Falha na troca de rosto (Erro na API ou Chave inválida). Verifique o terminal para mais detalhes."
        }
