# Poster Face Swap

Aplicação web para trocar rostos em pôsteres de filmes brasileiros usando a API Remaker.

## Características

- Troca de rostos em pôsteres de filmes
- Suporte para swap único (1 pessoa) e múltiplo (2+ pessoas)
- Interface web responsiva
- Integração com API Remaker para processamento de alta qualidade
- Multiswap nativo usando detecção de rostos e ZIP

## Modos de Operação

### Single Swap
Para pôsteres com 1 pessoa. Usa o endpoint `/face-swap/create-job`.

### Multi Swap (Nativo)
Para pôsteres com 2+ pessoas. Processo:
1. Detecta rostos na imagem target (`/face-detect/create-detect`)
2. Ordena rostos por posição X (esquerda → direita)
3. Cria ZIP com imagens source na ordem dos rostos
4. Executa swap (`/face-detect/create-swap`)

### Multi Swap (Manual - Split & Stitch)
Alternativa que divide a imagem, faz swap individual e junta.

## Requisitos

- Python 3.8+
- Conta na [Remaker AI](https://remaker.ai) com API Key
- Pillow (para multiswap manual)

## Instalação

### 1. Clonar o repositório

```bash
git clone <repository-url>
cd poster-face-swap
```

### 2. Criar ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite `.env` e adicione sua API Key:
```
REMAKER_API_KEY=sua_api_key_aqui
```

## Uso

### Iniciar servidor

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Acesse http://localhost:8000 no navegador.

## API Endpoints

### GET /api/posters
Retorna lista de filmes/pôsteres disponíveis.

### POST /api/swap
Executa a troca de rostos.

**Parâmetros (form-data):**
- `poster_id` (string): ID da variação do pôster
- `person_count` (int): Número de pessoas no pôster
- `user_images` (files): Imagens dos rostos para substituir
- `use_multiswap` (bool): Usar multiswap nativo (default: false)

**Exemplo:**
```bash
curl -X POST "http://localhost:8000/api/swap" \
  -F "poster_id=cidade_de_deus_duo" \
  -F "person_count=2" \
  -F "user_images=@face1.jpg" \
  -F "user_images=@face2.jpg" \
  -F "use_multiswap=true"
```

## Estrutura do Projeto

```
poster-face-swap/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configurações e lista de filmes
│   ├── api/
│   │   └── routes.py        # Endpoints da API
│   ├── services/
│   │   └── remaker.py       # Cliente da API Remaker
│   └── static/
│       ├── index.html       # Interface web
│       ├── css/style.css
│       ├── js/app.js
│       ├── posters/         # Imagens dos pôsteres
│       ├── uploads/         # Uploads temporários
│       └── results/         # Resultados processados
├── tests/
│   ├── test_api.py
│   └── test_remaker.py
├── .env
├── requirements.txt
└── README.md
```

## Configuração de Filmes

Os filmes são configurados em `app/config.py`. Cada filme pode ter múltiplas variações:

```python
MOVIES = [
    {
        "id": "cidade_de_deus",
        "title": "Cidade de Deus",
        "variations": [
            {
                "id": "cidade_de_deus_solo",
                "name": "Buscapé",
                "image": "buscape_oficial.jpeg",
                "person_count": 1
            },
            {
                "id": "cidade_de_deus_duo", 
                "name": "Buscapé e Zé Pequeno",
                "image": "cidade_angelica_bucaspe.jpeg",
                "person_count": 2
            }
        ]
    }
]
```

## Troubleshooting

### Erro: "REMAKER_API_KEY is not set"
Configure a variável de ambiente com sua API key.

### Multiswap troca só um rosto
- Verifique se `use_multiswap=true` está sendo enviado
- Confira os logs de debug para ver as coordenadas detectadas
- A ordem das imagens deve corresponder à posição dos rostos (esquerda → direita)

### Timeout no polling
O multiswap pode demorar mais. O sistema aguarda até 3 minutos (60 tentativas × 3s).

### Erro 404 na API
Verifique se sua API key é válida e tem créditos disponíveis.

## Licença

MIT
