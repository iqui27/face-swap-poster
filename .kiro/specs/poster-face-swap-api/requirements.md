# Requirements Document

## Introduction

Este documento especifica os requisitos para um sistema de troca de rostos em pôsteres de filmes (Face Swap API). O sistema será implantado em uma VM ARM da Oracle Cloud (Always Free tier: 2 OCPUs + 12 GB RAM) e utilizará modelos de deep learning via InsightFace e ONNX Runtime para detectar e substituir rostos em imagens de pôsteres.

## Glossary

- **Face Swap API**: O sistema completo que expõe endpoints HTTP para realizar troca de rostos em imagens
- **InsightFace**: Biblioteca Python de análise facial baseada em deep learning
- **ONNX Runtime**: Runtime de inferência para modelos de machine learning no formato ONNX
- **Source Face**: O rosto de origem que será usado para substituir o rosto no pôster
- **Target Face**: O rosto no pôster que será substituído pelo Source Face
- **Poster Image**: Imagem de pôster de filme que contém um ou mais rostos a serem substituídos
- **Face Detection**: Processo de identificar e localizar rostos em uma imagem
- **Face Embedding**: Representação vetorial de características faciais
- **ARM Architecture**: Arquitetura de processador RISC utilizada pela Oracle Ampere A1
- **Always Free Tier**: Camada gratuita permanente da Oracle Cloud Infrastructure

## Requirements

### Requirement 1

**User Story:** Como desenvolvedor de aplicações, eu quero uma API REST que aceite upload de imagens, para que eu possa integrar funcionalidade de face swap em minha aplicação

#### Acceptance Criteria

1. THE Face Swap API SHALL expose um endpoint HTTP POST em `/poster-swap`
2. WHEN o endpoint recebe requisição, THE Face Swap API SHALL accept dois arquivos de imagem como multipart/form-data
3. THE Face Swap API SHALL return uma resposta JSON contendo a imagem processada ou mensagem de erro
4. THE Face Swap API SHALL listen na porta 8000 em todas as interfaces de rede
5. THE Face Swap API SHALL utilize FastAPI como framework web

### Requirement 2

**User Story:** Como usuário da API, eu quero enviar uma foto do meu rosto e um pôster, para que o sistema substitua o rosto do pôster pelo meu

#### Acceptance Criteria

1. WHEN o usuário envia imagem source e poster, THE Face Swap API SHALL detect rostos em ambas as imagens
2. IF nenhum rosto é detectado na imagem source, THEN THE Face Swap API SHALL return erro com mensagem "nenhum rosto na foto de origem"
3. IF nenhum rosto é detectado no poster, THEN THE Face Swap API SHALL return erro com mensagem "nenhum rosto no poster"
4. WHEN rostos são detectados em ambas imagens, THE Face Swap API SHALL extract face embeddings da source face
5. THE Face Swap API SHALL perform face swap utilizando o modelo inswapper_128.onnx

### Requirement 3

**User Story:** Como administrador do sistema, eu quero que a API rode eficientemente em CPU ARM, para que eu possa utilizar o Always Free tier da Oracle sem custos

#### Acceptance Criteria

1. THE Face Swap API SHALL utilize ONNX Runtime em modo CPU para inferência
2. THE Face Swap API SHALL load modelos de face detection e face swap uma única vez na inicialização
3. WHILE processando requisições, THE Face Swap API SHALL reuse instâncias carregadas dos modelos
4. THE Face Swap API SHALL operate dentro dos limites de 2 OCPUs e 12 GB RAM
5. WHEN imagens grandes são recebidas, THE Face Swap API SHALL process com det_size configurável para otimizar performance

### Requirement 4

**User Story:** Como usuário da API, eu quero trocar múltiplos rostos no pôster com diferentes pessoas, para que eu possa personalizar todos os personagens do pôster

#### Acceptance Criteria

1. WHERE o pôster contém múltiplos rostos, THE Face Swap API SHALL detect todos os rostos presentes
2. THE Face Swap API SHALL accept múltiplas imagens source identificadas por índice ou nome
3. WHEN múltiplas source faces são fornecidas, THE Face Swap API SHALL map cada source face para um target face específico no pôster
4. THE Face Swap API SHALL accept mapeamento explícito entre source faces e target faces via parâmetros
5. IF número de source faces excede número de target faces, THEN THE Face Swap API SHALL return erro com mensagem descritiva
6. WHEN apenas uma source face é fornecida para pôster com múltiplos rostos, THE Face Swap API SHALL swap apenas o primeiro rosto detectado
7. THE Face Swap API SHALL return informação sobre quantidade de rostos detectados e trocados

### Requirement 5

**User Story:** Como desenvolvedor, eu quero que a API processe diferentes formatos de imagem, para que usuários possam enviar JPG, PNG ou outros formatos comuns

#### Acceptance Criteria

1. THE Face Swap API SHALL accept imagens nos formatos JPEG, PNG, e BMP
2. WHEN imagem é recebida, THE Face Swap API SHALL convert para formato RGB de 8 bits
3. THE Face Swap API SHALL utilize OpenCV para processamento de imagens
4. THE Face Swap API SHALL return imagem resultante em formato PNG
5. THE Face Swap API SHALL encode resposta como bytes hexadecimais ou base64

### Requirement 6

**User Story:** Como administrador, eu quero que o ambiente seja facilmente configurável e reproduzível, para que eu possa fazer deploy em novas VMs quando necessário

#### Acceptance Criteria

1. THE Face Swap API SHALL utilize Python virtual environment para isolamento de dependências
2. THE Face Swap API SHALL provide arquivo requirements.txt com todas as dependências Python
3. THE Face Swap API SHALL store modelos ONNX em diretório `./models` configurável
4. THE Face Swap API SHALL load configurações de ambiente via variáveis ou arquivo de configuração
5. THE Face Swap API SHALL log eventos importantes e erros para stdout

### Requirement 7

**User Story:** Como usuário da API, eu quero receber mensagens de erro claras quando algo falha, para que eu possa corrigir minha requisição

#### Acceptance Criteria

1. WHEN erro ocorre durante processamento, THE Face Swap API SHALL return código HTTP apropriado (4xx para erro cliente, 5xx para erro servidor)
2. THE Face Swap API SHALL return mensagens de erro em português no formato JSON
3. IF arquivo enviado não é imagem válida, THEN THE Face Swap API SHALL return erro 400 com mensagem descritiva
4. IF modelo não está carregado, THEN THE Face Swap API SHALL return erro 500 com mensagem de configuração
5. THE Face Swap API SHALL include stack trace em logs mas não na resposta ao cliente

### Requirement 8

**User Story:** Como desenvolvedor, eu quero documentação automática da API, para que eu possa testar endpoints facilmente

#### Acceptance Criteria

1. THE Face Swap API SHALL expose documentação Swagger UI em `/docs`
2. THE Face Swap API SHALL expose documentação ReDoc em `/redoc`
3. THE Face Swap API SHALL include exemplos de requisição na documentação
4. THE Face Swap API SHALL document todos os parâmetros e formatos de resposta
5. WHERE FastAPI está rodando, THE Face Swap API SHALL enable CORS para permitir testes do browser
