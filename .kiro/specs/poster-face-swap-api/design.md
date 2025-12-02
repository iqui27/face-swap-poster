# Design Document - Poster Face Swap API

## Overview

O Poster Face Swap API é um serviço REST que permite substituir rostos em pôsteres de filmes usando deep learning. O sistema roda em CPU ARM (Oracle Cloud Always Free tier) e utiliza InsightFace + ONNX Runtime para detecção e troca de rostos.

### Arquitetura Geral

```
Cliente HTTP → FastAPI → Face Detection → Face Swap → Resposta (imagem processada)
                  ↓
            InsightFace (buffalo_l)
                  ↓
            ONNX Runtime (CPU)
```

### Tecnologias Core

- **Python 3.8+**: Linguagem base
- **FastAPI**: Framework web assíncrono
- **InsightFace**: Biblioteca de análise facial
- **ONNX Runtime**: Inferência de modelos em CPU ARM
- **OpenCV**: Processamento de imagens
- **Pillow**: Manipulação de imagens
- **Uvicorn**: ASGI server

## Architecture

### Componentes Principais

#### 1. API Layer (FastAPI)
Responsável por:
- Receber requisições HTTP multipart/form-data
- Validar inputs (formato, tamanho)
- Orquestrar o pipeline de processamento
- Retornar respostas JSON com imagem processada ou erros

#### 2. Face Detection Service
Responsável por:
- Carregar modelo buffalo_l do InsightFace
- Detectar rostos em imagens (poster e sources)
- Extrair face embeddings e landmarks
- Retornar lista de faces detectadas com coordenadas

#### 3. Face Swap Service
Responsável por:
- Carregar modelo inswapper_128.onnx
- Realizar swap de face usando embeddings
- Aplicar paste_back para integrar rosto na imagem original
- Processar múltiplos swaps sequencialmente

#### 4. Image Processing Utilities
Responsável por:
- Converter entre formatos (PIL ↔ OpenCV ↔ bytes)
- Redimensionar imagens grandes para otimizar performance
- Normalizar inputs (RGB, 8-bit)
- Encodar outputs (PNG, hex/base64)

### Fluxo de Dados

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant FaceDetector
    participant FaceSwapper
    participant ImageUtils

    Client->>API: POST /poster-swap (poster + sources)
    API->>ImageUtils: Converter uploads para OpenCV format
    ImageUtils-->>API: poster_img, source_imgs[]
    
    API->>FaceDetector: Detectar rostos no poster
    FaceDetector-->>API: target_faces[]
    
    loop Para cada source image
        API->>FaceDetector: Detectar rosto na source
        FaceDetector-->>API: source_face
    end
    
    API->>API: Mapear sources → targets
    
    loop Para cada par (source, target)
        API->>FaceSwapper: Swap face
        FaceSwapper-->>API: poster_img atualizado
    end
    
    API->>ImageUtils: Encodar resultado
    ImageUtils-->>API: image_bytes
    API-->>Client: JSON response com imagem
```

## Components and Interfaces

### 1. Main Application (`app.py`)

```python
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import List, Optional
import base64

app = FastAPI(
    title="Poster Face Swap API",
    description="API para trocar rostos em pôsteres de filmes",
    version="1.0.0"
)

# Singletons carregados na inicialização
face_detector: FaceDetector = None
face_swapper: FaceSwapper = None

@app.on_event("startup")
async def startup_event():
    global face_detector, face_swapper
    face_detector = FaceDetector()
    face_swapper = FaceSwapper()

@app.post("/poster-swap")
async def poster_swap(
    poster: UploadFile = File(...),
    sources: List[UploadFile] = File(...),
    mapping: Optional[str] = Form(None)  # JSON: {"0": 0, "1": 1}
):
    """
    Troca múltiplos rostos no pôster.
    
    - poster: Imagem do pôster
    - sources: Lista de imagens com rostos para substituir
    - mapping: JSON mapeando índice source → índice target (opcional)
    """
    pass

@app.get("/health")
async def health_check():
    return {"status": "ok", "models_loaded": True}
```

### 2. Face Detector (`face_detector.py`)

```python
from insightface.app import FaceAnalysis
import cv2
import numpy as np
from typing import List

class FaceDetector:
    def __init__(self, det_size=(640, 640)):
        self.app = FaceAnalysis(name="buffalo_l")
        self.app.prepare(ctx_id=-1, det_size=det_size)  # ctx_id=-1 = CPU
        
    def detect_faces(self, img: np.ndarray) -> List[Face]:
        """
        Detecta rostos na imagem.
        
        Args:
            img: Imagem em formato OpenCV (BGR)
            
        Returns:
            Lista de objetos Face do InsightFace
        """
        faces = self.app.get(img)
        return faces
    
    def get_largest_face(self, img: np.ndarray):
        """Retorna o maior rosto detectado (útil para source images)"""
        faces = self.detect_faces(img)
        if not faces:
            return None
        return max(faces, key=lambda f: f.bbox[2] * f.bbox[3])
```

### 3. Face Swapper (`face_swapper.py`)

```python
import insightface
import cv2
import numpy as np
from pathlib import Path

class FaceSwapper:
    def __init__(self, model_path="./models/inswapper_128.onnx"):
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Modelo não encontrado: {model_path}")
        
        self.model = insightface.model_zoo.get_model(
            model_path, 
            download=False
        )
    
    def swap_face(
        self, 
        img: np.ndarray, 
        target_face, 
        source_face
    ) -> np.ndarray:
        """
        Troca um rosto na imagem.
        
        Args:
            img: Imagem base (será modificada)
            target_face: Face object do rosto a ser substituído
            source_face: Face object do rosto de origem
            
        Returns:
            Imagem com rosto trocado
        """
        result = self.model.get(img, target_face, source_face, paste_back=True)
        return result
    
    def swap_multiple_faces(
        self,
        img: np.ndarray,
        target_faces: list,
        source_faces: list,
        mapping: dict = None
    ) -> np.ndarray:
        """
        Troca múltiplos rostos seguindo um mapeamento.
        
        Args:
            img: Imagem do pôster
            target_faces: Lista de rostos detectados no pôster
            source_faces: Lista de rostos de origem
            mapping: Dict {source_idx: target_idx}
            
        Returns:
            Imagem com todos os rostos trocados
        """
        result = img.copy()
        
        # Se não há mapping, mapeia sequencialmente
        if mapping is None:
            mapping = {i: i for i in range(min(len(source_faces), len(target_faces)))}
        
        # Ordena por target_idx para processar em ordem consistente
        for source_idx, target_idx in sorted(mapping.items(), key=lambda x: x[1]):
            if target_idx >= len(target_faces):
                continue
            if source_idx >= len(source_faces):
                continue
                
            result = self.swap_face(
                result,
                target_faces[target_idx],
                source_faces[source_idx]
            )
        
        return result
```

### 4. Image Utilities (`image_utils.py`)

```python
import cv2
import numpy as np
from PIL import Image
from io import BytesIO
import base64

class ImageUtils:
    @staticmethod
    def bytes_to_cv2(image_bytes: bytes) -> np.ndarray:
        """Converte bytes para formato OpenCV (BGR)"""
        img = Image.open(BytesIO(image_bytes)).convert("RGB")
        return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    
    @staticmethod
    def cv2_to_bytes(img: np.ndarray, format="PNG") -> bytes:
        """Converte imagem OpenCV para bytes"""
        _, buffer = cv2.imencode(f".{format.lower()}", img)
        return buffer.tobytes()
    
    @staticmethod
    def cv2_to_base64(img: np.ndarray, format="PNG") -> str:
        """Converte imagem OpenCV para base64 string"""
        img_bytes = ImageUtils.cv2_to_bytes(img, format)
        return base64.b64encode(img_bytes).decode('utf-8')
    
    @staticmethod
    def resize_if_large(img: np.ndarray, max_dimension=3840, min_dimension=2048) -> tuple:
        """
        Redimensiona imagem se exceder dimensão máxima.
        Mantém pelo menos min_dimension para preservar qualidade.
        Retorna (imagem_redimensionada, escala_aplicada)
        """
        h, w = img.shape[:2]
        max_side = max(h, w)
        
        # Não redimensiona se estiver dentro dos limites
        if max_side <= max_dimension:
            return img, 1.0
        
        # Calcula escala respeitando dimensão mínima
        scale = max_dimension / max_side
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        # Garante que não fica menor que min_dimension
        if max(new_w, new_h) < min_dimension:
            scale = min_dimension / max_side
            new_w = int(w * scale)
            new_h = int(h * scale)
        
        resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        return resized, scale
    
    @staticmethod
    def validate_image(image_bytes: bytes) -> bool:
        """Valida se bytes representam uma imagem válida"""
        try:
            img = Image.open(BytesIO(image_bytes))
            img.verify()
            return True
        except:
            return False
```

### 5. Configuration (`config.py`)

```python
from pydantic import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # Paths
    MODEL_DIR: Path = Path("./models")
    INSWAPPER_MODEL: str = "inswapper_128.onnx"
    
    # Face Detection
    DET_SIZE: tuple = (640, 640)
    DETECTION_MODEL: str = "buffalo_l"
    
    # Image Processing
    MAX_IMAGE_DIMENSION: int = 3840  # Suporta até 4K
    MIN_PROCESSING_DIMENSION: int = 2048  # Não redimensiona abaixo de 2K
    OUTPUT_FORMAT: str = "PNG"
    RESPONSE_ENCODING: str = "base64"  # "base64" ou "hex"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ENABLED: bool = True
    
    # Performance
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## Data Models

### Request Models

```python
from pydantic import BaseModel, Field
from typing import Optional, Dict

class SwapMapping(BaseModel):
    """Mapeamento entre source faces e target faces"""
    mapping: Dict[int, int] = Field(
        default={},
        description="Mapeamento {source_index: target_index}"
    )

class SwapResponse(BaseModel):
    """Resposta da API"""
    success: bool
    image: Optional[str] = None  # base64 ou hex
    faces_detected: int = 0
    faces_swapped: int = 0
    message: Optional[str] = None
    
class ErrorResponse(BaseModel):
    """Resposta de erro"""
    success: bool = False
    error: str
    details: Optional[str] = None
```

### Internal Models

```python
from dataclasses import dataclass
import numpy as np

@dataclass
class ProcessedImage:
    """Imagem processada com metadados"""
    data: np.ndarray
    original_size: tuple
    scale_factor: float
    format: str

@dataclass
class DetectionResult:
    """Resultado de detecção de rostos"""
    faces: list
    count: int
    image_size: tuple
```

## Error Handling

### Hierarquia de Exceções

```python
class FaceSwapException(Exception):
    """Exceção base"""
    pass

class NoFaceDetectedException(FaceSwapException):
    """Nenhum rosto detectado"""
    pass

class InvalidImageException(FaceSwapException):
    """Imagem inválida"""
    pass

class ModelNotLoadedException(FaceSwapException):
    """Modelo não carregado"""
    pass

class InvalidMappingException(FaceSwapException):
    """Mapeamento inválido"""
    pass
```

### Error Handler Middleware

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(NoFaceDetectedException)
async def no_face_handler(request: Request, exc: NoFaceDetectedException):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error="Nenhum rosto detectado",
            details=str(exc)
        ).dict()
    )

@app.exception_handler(InvalidImageException)
async def invalid_image_handler(request: Request, exc: InvalidImageException):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error="Imagem inválida",
            details=str(exc)
        ).dict()
    )

@app.exception_handler(ModelNotLoadedException)
async def model_not_loaded_handler(request: Request, exc: ModelNotLoadedException):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Modelo não carregado",
            details="Erro de configuração do servidor"
        ).dict()
    )
```

## Testing Strategy

### 1. Unit Tests

**Componentes a testar:**
- `ImageUtils`: conversões de formato, validação, redimensionamento
- `FaceDetector`: detecção em imagens com 0, 1, múltiplos rostos
- `FaceSwapper`: swap individual e múltiplo
- `Config`: carregamento de configurações

**Ferramentas:**
- pytest
- pytest-asyncio (para testes de endpoints)
- Imagens de teste fixture (rostos sintéticos ou dataset público)

### 2. Integration Tests

**Cenários:**
- Upload de poster + 1 source → 1 swap
- Upload de poster + múltiplas sources → múltiplos swaps
- Upload de imagem sem rosto → erro apropriado
- Upload de arquivo não-imagem → erro apropriado
- Mapeamento inválido → erro apropriado

### 3. Performance Tests

**Métricas:**
- Tempo de resposta para imagem 2048x3072 (pôster 2K típico)
- Uso de memória durante processamento (deve ficar < 10GB)
- Throughput (requisições/segundo) - esperado: 0.1-0.5 req/s em CPU ARM
- Tempo de detecção vs tempo de swap (profiling)

**Ferramentas:**
- locust ou Apache Bench para load testing
- memory_profiler para análise de memória

### 4. Manual Testing

**Checklist:**
- [ ] Testar com pôsteres reais de filmes
- [ ] Testar com diferentes resoluções (480p até 4K)
- [ ] Testar com diferentes formatos (JPG, PNG, BMP)
- [ ] Testar Swagger UI em /docs
- [ ] Testar CORS do browser
- [ ] Verificar logs de erro

## Deployment Considerations

### Oracle Cloud VM Setup

**Specs da VM:**
- Shape: VM.Standard.A1.Flex
- OCPUs: 2
- RAM: 12 GB
- Storage: 50 GB boot volume
- OS: Ubuntu 22.04 ARM64
- IP: 146.235.43.228
- User: opc

**Acesso SSH:**
```bash
ssh -i "/Users/hrocha/Documents/SSH Oracle/oci_ed25519" opc@146.235.43.228
```

**Instalação:**
```bash
# System packages
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-venv python3-pip git build-essential

# Python environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip

# Dependencies
pip install fastapi uvicorn[standard]
pip install onnxruntime  # ARM-compatible CPU version
pip install insightface opencv-python pillow
```

**Modelo Download:**
```bash
mkdir -p models
# Download inswapper_128.onnx para ./models/
# Nota: verificar licença InsightFace para uso comercial
```

### Running the Service

**Development:**
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

**Production (com systemd):**
```ini
[Unit]
Description=Poster Face Swap API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/poster-face-swap-api
Environment="PATH=/home/ubuntu/poster-face-swap-api/venv/bin"
ExecStart=/home/ubuntu/poster-face-swap-api/venv/bin/uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1
Restart=always

[Install]
WantedBy=multi-user.target
```

### Firewall Configuration

```bash
# Oracle Cloud: abrir porta 8000 no Security List
# VM: configurar iptables ou ufw
sudo ufw allow 8000/tcp
```

### Monitoring

**Logs:**
- Usar logging Python para stdout
- Coletar com journalctl (systemd)

**Health Check:**
- Endpoint `/health` para monitoramento
- Verificar se modelos estão carregados

### Performance Optimization

**Para CPU ARM com imagens 2K:**
1. Manter `det_size=(640, 640)` para boa detecção em alta resolução
2. Processar imagens 2K nativamente (2048px) sem redimensionamento
3. Limitar upload a 15MB para suportar PNG de alta qualidade
4. Usar apenas 1 worker do Uvicorn (evitar overhead de memória)
5. Considerar cache de embeddings para sources frequentes
6. Usar interpolação LANCZOS4 se precisar redimensionar (melhor qualidade)

**Memory Management para imagens grandes:**
- Processar imagens sequencialmente (não em paralelo)
- Liberar memória explicitamente após cada requisição (`del img; gc.collect()`)
- Monitorar uso de RAM com `htop` (não deve exceder 10GB dos 12GB disponíveis)
- Considerar swap de 2GB como buffer de segurança
- Processar no máximo 1 requisição por vez (sem concorrência)

## Security Considerations

1. **Input Validation:**
   - Validar tipo MIME dos uploads
   - Limitar tamanho de arquivo
   - Sanitizar nomes de arquivo

2. **Rate Limiting:**
   - Implementar rate limiting por IP
   - Usar slowapi ou similar

3. **CORS:**
   - Configurar origins permitidas
   - Não usar "*" em produção

4. **Licensing:**
   - Verificar licença InsightFace para uso comercial
   - Documentar restrições de uso dos modelos

## Future Enhancements

1. **Batch Processing:** Processar múltiplos pôsteres em uma requisição
2. **Async Processing:** Queue system para processamento assíncrono
3. **Caching:** Cache de face embeddings para sources frequentes
4. **GPU Support:** Suporte opcional para GPU (se migrar para instância paga)
5. **Face Quality Check:** Validar qualidade do rosto antes de swap
6. **Preview Mode:** Retornar preview com bounding boxes antes do swap
7. **Storage Integration:** Salvar resultados em Object Storage da Oracle
