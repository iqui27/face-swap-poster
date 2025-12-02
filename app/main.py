from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import routes
import os

app = FastAPI(title="Poster Face Swap API")

# CORS
if settings.CORS_ENABLED:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Create static directories if they don't exist
os.makedirs("app/static/posters", exist_ok=True)
os.makedirs("app/static/uploads", exist_ok=True)
os.makedirs("app/static/js", exist_ok=True)
os.makedirs("app/static/css", exist_ok=True)

# Mount Static Files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include Routes
app.include_router(routes.router, prefix="/api")

from fastapi.responses import FileResponse

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")
