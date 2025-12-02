"""
Configuration module for Poster Face Swap API.
Loads settings from environment variables or .env file.
"""

from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List, Dict, Optional

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    REMAKER_API_KEY: str = ""
    
    # Paths
    STATIC_DIR: Path = Path("app/static")
    
    # Movies Configuration
    # Movies Configuration
    MOVIES: List[Dict] = [
        # Adult Movies (1 & 2 Faces)
        {
            "id": "johnny",
            "title": "Meu Nome Não é Johnny",
            "cover": "johnny.jpg",
            "faces": 1,
            "variations": [
                {"id": "johnny_v1", "image": "johnny_v1.jpg", "title": "Variação 1"},
                {"id": "johnny_v2", "image": "johnny_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "johnny_2",
            "title": "Meu Nome Não é Johnny",
            "cover": "johnny.jpg",
            "faces": 2,
            "variations": [
                {"id": "johnny_2_v1", "image": "johnny_2_v1.jpg", "title": "Variação 1"},
                {"id": "johnny_2_v2", "image": "johnny_2_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "cidade",
            "title": "Cidade de Deus",
            "cover": "Cidade_de_Deus.jpg",
            "faces": 1,
            "variations": [
                {"id": "cidade_v1", "image": "ze_pequeno_oficial.jpeg", "title": "Variação 1"},
                {"id": "cidade_v2", "image": "buscape_oficial.jpeg", "title": "Variação 2"}
            ]
        },
        {
            "id": "cidade_2",
            "title": "Cidade de Deus",
            "cover": "Cidade_de_Deus.jpg",
            "faces": 2,
            "variations": [
                {"id": "cidade_2_v1", "image": "cidade_angelica_bucaspe.jpeg", "title": "Angelica e Buscapé"},
                {"id": "cidade_2_v2", "image": "cidade_angelica_bucaspe_dark.jpeg", "title": "Angelica e Buscapé Dark"},
                {"id": "cidade_2_v3", "image": "cidade_angelica_bucaspe_engracado.jpeg", "title": "Angelica e Buscapé. Engraçado"},
            ]
        },
        {
            "id": "carlota",
            "title": "Carlota Joaquina",
            "cover": "carlota.jpg",
            "faces": 1,
            "variations": [
                {"id": "carlota_v1", "image": "carlota_v1.jpg", "title": "Variação 1"},
                {"id": "carlota_v2", "image": "carlota_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "carlota_2",
            "title": "Carlota Joaquina",
            "cover": "carlota.jpg",
            "faces": 2,
            "variations": [
                {"id": "carlota_2_v1", "image": "carlota_2_v1.jpg", "title": "Variação 1"},
                {"id": "carlota_2_v2", "image": "carlota_2_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "bacurau",
            "title": "Bacurau",
            "cover": "bacurau.jpg",
            "faces": 1,
            "variations": [
                {"id": "bacurau_v1", "image": "bacurau_v1.jpg", "title": "Variação 1"},
                {"id": "bacurau_v2", "image": "bacurau_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "bacurau_2",
            "title": "Bacurau",
            "cover": "bacurau.jpg",
            "faces": 2,
            "variations": [
                {"id": "bacurau_2_v1", "image": "bacurau_2_v1.jpg", "title": "Variação 1"},
                {"id": "bacurau_2_v2", "image": "bacurau_2_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "carandiru",
            "title": "Carandiru",
            "cover": "carandiru.jpg",
            "faces": 1,
            "variations": [
                {"id": "carandiru_v1", "image": "carandiru_v1.jpg", "title": "Variação 1"},
                {"id": "carandiru_v2", "image": "carandiru_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "carandiru_2",
            "title": "Carandiru",
            "cover": "carandiru.jpg",
            "faces": 2,
            "variations": [
                {"id": "carandiru_2_v1", "image": "carandiru_2_v1.jpg", "title": "Variação 1"},
                {"id": "carandiru_2_v2", "image": "carandiru_2_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "saneamento",
            "title": "Saneamento Básico",
            "cover": "saneamento.jpg",
            "faces": 1,
            "variations": [
                {"id": "saneamento_v1", "image": "saneamento_v1.jpg", "title": "Variação 1"},
                {"id": "saneamento_v2", "image": "saneamento_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "saneamento_2",
            "title": "Saneamento Básico",
            "cover": "saneamento.jpg",
            "faces": 2,
            "variations": [
                {"id": "saneamento_2_v1", "image": "saneamento_2_v1.jpg", "title": "Variação 1"},
                {"id": "saneamento_2_v2", "image": "saneamento_2_v2.jpg", "title": "Variação 2"}
            ]
        },

        # Kids Movies (1 Face)
        {
            "id": "maluquinho",
            "title": "Menino Maluquinho",
            "cover": "maluquinho.jpg",
            "faces": 1,
            "variations": [
                {"id": "maluquinho_v1", "image": "maluquinho_v1.jpg", "title": "Variação 1"},
                {"id": "maluquinho_v2", "image": "maluquinho_v2.jpg", "title": "Variação 2"}
            ]
        },
        {
            "id": "taina",
            "title": "Tainá",
            "cover": "taina.jpg",
            "faces": 1,
            "variations": [
                {"id": "taina_v1", "image": "taina_v1.jpg", "title": "Variação 1"},
                {"id": "taina_v2", "image": "taina_v2.jpg", "title": "Variação 2"}
            ]
        }
    ]

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ENABLED: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


# Global settings instance
settings = Settings()
