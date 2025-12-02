# Implementation Plan

- [x] 1. Configurar estrutura do projeto e ambiente
  - Criar estrutura de diretórios (app/, models/, tests/)
  - Criar arquivo requirements.txt com todas as dependências
  - Criar arquivo .env.example com variáveis de configuração
  - Criar README.md com instruções de setup
  - _Requirements: 6.1, 6.2, 6.3_

- [x] 2. Implementar módulo de configuração
  - Criar config.py com classe Settings usando Pydantic
  - Definir variáveis de ambiente para paths, det_size, limites de imagem
  - Implementar carregamento de configurações do arquivo .env
  - _Requirements: 6.3, 6.4_

- [ ] 3. Implementar utilitários de processamento de imagem
  - Criar image_utils.py com classe ImageUtils
  - Implementar bytes_to_cv2() para converter uploads em formato OpenCV
  - Implementar cv2_to_bytes() e cv2_to_base64() para encoding de resposta
  - Implementar resize_if_large() com suporte a min_dimension=2048 e max_dimension=3840
  - Implementar validate_image() para validação de uploads
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 3.5_

- [ ]* 3.1 Escrever testes unitários para image_utils
  - Testar conversões de formato (bytes ↔ cv2 ↔ base64)
  - Testar redimensionamento com imagens 2K e 4K
  - Testar validação de imagens válidas e inválidas
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [ ] 4. Implementar serviço de detecção de rostos
  - Criar face_detector.py com classe FaceDetector
  - Implementar __init__() para carregar modelo buffalo_l do InsightFace
  - Implementar detect_faces() para detectar todos os rostos em uma imagem
  - Implementar get_largest_face() para extrair o maior rosto (útil para sources)
  - Configurar ctx_id=-1 para forçar uso de CPU
  - _Requirements: 2.1, 2.4, 3.1, 3.2, 3.5_

- [ ]* 4.1 Escrever testes para face_detector
  - Testar detecção em imagem com 0 rostos
  - Testar detecção em imagem com 1 rosto
  - Testar detecção em imagem com múltiplos rostos
  - Testar get_largest_face()
  - _Requirements: 2.1, 2.4_

- [ ] 5. Implementar serviço de troca de rostos
  - Criar face_swapper.py com classe FaceSwapper
  - Implementar __init__() para carregar modelo inswapper_128.onnx
  - Implementar swap_face() para trocar um único rosto
  - Implementar swap_multiple_faces() com suporte a mapeamento customizado
  - Adicionar validação de índices no mapeamento
  - _Requirements: 2.5, 4.1, 4.2, 4.3, 4.4_

- [ ]* 5.1 Escrever testes para face_swapper
  - Testar swap de um único rosto
  - Testar swap de múltiplos rostos com mapeamento sequencial
  - Testar swap com mapeamento customizado
  - Testar comportamento com índices inválidos
  - _Requirements: 2.5, 4.3, 4.4_

- [ ] 6. Implementar modelos de dados da API
  - Criar models.py com classes Pydantic
  - Implementar SwapMapping para mapeamento de rostos
  - Implementar SwapResponse com campos success, image, faces_detected, faces_swapped
  - Implementar ErrorResponse para respostas de erro
  - _Requirements: 7.2, 7.3_

- [ ] 7. Implementar sistema de exceções customizadas
  - Criar exceptions.py com hierarquia de exceções
  - Implementar FaceSwapException como exceção base
  - Implementar NoFaceDetectedException, InvalidImageException, ModelNotLoadedException
  - Implementar InvalidMappingException para erros de mapeamento
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ] 8. Implementar aplicação FastAPI principal
  - Criar app.py com instância FastAPI
  - Configurar metadados da API (title, description, version)
  - Implementar startup_event() para carregar modelos na inicialização
  - Criar singletons globais para face_detector e face_swapper
  - Configurar CORS se habilitado nas configurações
  - _Requirements: 1.1, 1.4, 1.5, 3.1, 3.2, 3.3, 8.5_

- [ ] 9. Implementar endpoint /poster-swap
  - Criar rota POST /poster-swap no app.py
  - Aceitar parâmetros: poster (UploadFile), sources (List[UploadFile]), mapping (Optional[str])
  - Validar tamanho dos uploads (MAX_UPLOAD_SIZE)
  - Converter uploads para formato OpenCV usando ImageUtils
  - Detectar rostos no poster e em todas as sources
  - Retornar erro se nenhum rosto for detectado (Requirements 2.2, 2.3)
  - Processar mapeamento JSON se fornecido, senão usar mapeamento sequencial
  - Executar swap_multiple_faces() com mapeamento
  - Encodar resultado em base64 ou hex conforme configuração
  - Retornar SwapResponse com imagem e metadados
  - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5, 4.2, 4.3, 4.5, 4.6, 4.7, 5.4, 5.5_

- [ ] 10. Implementar tratamento de erros na API
  - Criar exception handlers para cada tipo de exceção customizada
  - Implementar handler para NoFaceDetectedException (status 400)
  - Implementar handler para InvalidImageException (status 400)
  - Implementar handler para ModelNotLoadedException (status 500)
  - Implementar handler para InvalidMappingException (status 400)
  - Garantir que stack traces vão para logs mas não para resposta do cliente
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ] 11. Implementar endpoint /health
  - Criar rota GET /health no app.py
  - Retornar status "ok" e verificar se modelos estão carregados
  - Incluir informações sobre versão e configuração
  - _Requirements: 6.5_

- [ ] 12. Implementar logging estruturado
  - Configurar logging Python para stdout
  - Adicionar logs em pontos críticos (startup, detecção, swap, erros)
  - Incluir informações de timing para profiling
  - Garantir que logs incluem request_id para rastreamento
  - _Requirements: 6.5, 7.5_

- [ ] 13. Adicionar documentação automática da API
  - Configurar Swagger UI em /docs (já incluído no FastAPI)
  - Configurar ReDoc em /redoc (já incluído no FastAPI)
  - Adicionar exemplos de requisição nos docstrings dos endpoints
  - Documentar todos os parâmetros e formatos de resposta
  - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ]* 14. Escrever testes de integração da API
  - Criar test_api.py com pytest e pytest-asyncio
  - Testar POST /poster-swap com 1 source e 1 target
  - Testar POST /poster-swap com múltiplas sources e mapeamento
  - Testar erro quando nenhum rosto é detectado
  - Testar erro quando arquivo não é imagem válida
  - Testar erro com mapeamento inválido
  - Testar GET /health
  - _Requirements: 1.1, 1.2, 2.2, 2.3, 4.4, 7.3_

- [ ] 15. Criar script de setup para Oracle Cloud VM
  - Criar setup.sh com comandos de instalação
  - Incluir apt update/upgrade e instalação de build-essentials
  - Incluir criação de venv e instalação de dependências
  - Incluir criação de diretório models/
  - Adicionar instruções para download do modelo inswapper_128.onnx
  - _Requirements: 6.1, 6.2_

- [ ] 16. Criar arquivo systemd service
  - Criar poster-face-swap.service para rodar como daemon
  - Configurar WorkingDirectory, User, Environment
  - Configurar ExecStart com uvicorn
  - Configurar Restart=always para auto-recovery
  - Adicionar instruções de instalação no README
  - _Requirements: 6.4_

- [ ] 17. Otimizar para processamento de imagens 2K
  - Ajustar MAX_IMAGE_DIMENSION para 3840 no config
  - Ajustar MIN_PROCESSING_DIMENSION para 2048 no config
  - Configurar MAX_UPLOAD_SIZE para 15MB
  - Implementar garbage collection explícito após cada requisição
  - Adicionar logging de uso de memória
  - _Requirements: 3.4, 3.5_

- [ ]* 18. Criar testes de performance
  - Criar test_performance.py com testes de carga
  - Medir tempo de resposta para imagem 2048x3072
  - Medir uso de memória durante processamento
  - Verificar que memória não excede 10GB
  - Documentar resultados no README
  - _Requirements: 3.4_

- [ ] 19. Adicionar validação de segurança
  - Implementar validação de tipo MIME dos uploads
  - Implementar limite de tamanho de arquivo
  - Sanitizar nomes de arquivo se salvos em disco
  - Adicionar rate limiting básico (opcional, pode usar slowapi)
  - _Requirements: 1.2, 5.1_

- [ ] 20. Finalizar documentação
  - Completar README.md com instruções de instalação
  - Adicionar exemplos de uso com curl
  - Documentar formato do mapeamento JSON
  - Adicionar seção de troubleshooting
  - Incluir nota sobre licença InsightFace
  - _Requirements: 6.1, 8.3_
