# QuestRAG

Sistema RAG para geracao de cadernos de questoes para concursos publicos.

O projeto combina FastAPI, LangGraph, LangChain, ChromaDB Cloud, embeddings HuggingFace, reranker CrossEncoder e Gemini para ingerir PDFs, recuperar contexto, validar se o material sustenta o pedido do usuario e gerar respostas com base nas fontes indexadas.

## Estado Atual

Implementado:

- API FastAPI com `/health`, `/documents/ingest` e `/chat`
- Ingestao de PDFs via arquivo temporario, sem persistir o PDF localmente
- Normalizacao de metadados com `source`, `page` e `chunk_id`
- Indexacao de chunks no ChromaDB Cloud
- Busca vetorial com LangChain Chroma
- Grafo LangGraph com retrieve, validacao, fallback, rerank e geracao
- Validacao estruturada de contexto com Gemini e heuristica local de apoio
- Retentativas de recuperacao quando o contexto nao e suficiente
- Reranking com CrossEncoder
- Geracao final com Gemini `gemini-2.5-flash`
- Frontend estatico para upload de PDF e chat
- Servidor local do frontend com proxy para a API
- Testes unitarios com mocks para rotas, ingestao, chunking, organizacao de retrieval, validacao e roteamento
- Script auxiliar para gerar documentacao do projeto em vault Obsidian

Ainda exige validacao externa antes de uso em producao:

- Credenciais reais do ChromaDB Cloud
- `GEMINI_API_KEY` valida
- Download/cache local dos modelos de embedding e rerank
- Teste ponta a ponta com PDF real
- Revisao de seguranca, CORS, autenticacao, limites de upload e observabilidade

## Arquitetura

```text
Upload de PDF
 -> FastAPI /documents/ingest
 -> arquivo temporario
 -> PyPDFLoader
 -> normalizacao de metadata
 -> chunker
 -> ChromaDB Cloud

Pergunta do usuario
 -> FastAPI /chat
 -> retrieve_node
 -> validate_context_node
 -> fallback_node, se o contexto for insuficiente
 -> nova tentativa de retrieve, enquanto houver max_attempts
 -> rerank_node
 -> generate_node
 -> resposta com fontes e metadados de validacao
```

O PDF enviado pela API nao e persistido localmente. Ele e salvo apenas em diretorio temporario durante a leitura e removido no final da requisicao. O armazenamento permanente dos chunks, embeddings e metadados acontece no ChromaDB.

## Estrutura

```text
app/
  api/routes/       Rotas FastAPI
  core/             Configuracoes e componentes compartilhados
  graphs/           Orquestracao LangGraph
  integrations/     Clientes e integracoes externas
  models/           Entidades de dominio reservadas
  nodes/            Etapas executaveis do fluxo RAG
  prompts/          Prompts reutilizaveis
  rag/              Loaders e chunking
  repositories/     Acesso a dados e vectorstore
  schemas/          Contratos Pydantic
  services/         Regras e coordenacao de negocio
  state/            Estado compartilhado do grafo
  utils/            Utilitarios

frontend/
  index.html        Interface web
  app.js            Logica de chat, upload e health check
  style.css         Estilos responsivos
  serve.py          Servidor local com proxy para o backend

tests/
  test_api_routes.py
  test_rag_units.py

scripts/
  generate_obsidian_project_docs.py
```

## Variaveis de Ambiente

Copie `.env.example` para `.env` e preencha:

```env
GEMINI_API_KEY=
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
RERANKER_MODEL=BAAI/bge-reranker-base
CHROMA_API_KEY=
CHROMA_TENANT=
CHROMA_DATABASE=
CHROMA_COLLECTION_NAME=rag_documents
```

Aliases aceitos em `settings.py`:

- `CHROMA_API_KEY` ou `CHROMA_DB_KEY`
- `CHROMA_TENANT` ou `TENANT`
- `CHROMA_DATABASE` ou `DATABASE`

## Como Rodar a API

```powershell
venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

Resposta:

```json
{
  "status": "ok"
}
```

## Como Rodar o Frontend

Com a API rodando em `127.0.0.1:8000`, execute:

```powershell
venv\Scripts\python.exe frontend\serve.py
```

Acesse:

```text
http://127.0.0.1:3000
```

O servidor do frontend entrega os arquivos estaticos e faz proxy para:

- `/health`
- `/chat`
- `/documents/ingest`

## Ingerir PDF

```powershell
curl -X POST "http://127.0.0.1:8000/documents/ingest" `
  -F "file=@C:\caminho\arquivo.pdf"
```

Resposta esperada:

```json
{
  "filename": "arquivo.pdf",
  "document_source": "arquivo.pdf",
  "chunks_count": 12,
  "status": "indexed"
}
```

Regras atuais:

- O endpoint aceita apenas arquivos com extensao `.pdf`
- O nome salvo em `document_source` usa o nome seguro do arquivo enviado
- O arquivo temporario e removido ao final da requisicao

## Fazer Pergunta

```powershell
curl -X POST "http://127.0.0.1:8000/chat" `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"Crie 5 questoes sobre o conteudo do documento\",\"max_attempts\":3}"
```

Resposta esperada:

```json
{
  "question": "Crie 5 questoes sobre o conteudo do documento",
  "response": "...",
  "context": ["..."],
  "sources": ["arquivo.pdf"],
  "chunk_id": ["..."],
  "retrieval_attempts": 1,
  "max_attempts": 3,
  "retrieval_score": [0.82],
  "reranked_score": [0.76],
  "valid_context": true,
  "validation_confidence": 0.9,
  "validation_reason": "O contexto recuperado contem trechos relacionados ao tema solicitado.",
  "validation_answerability": "sufficient",
  "validation_evidence": ["trecho relevante"]
}
```

Campos de validacao:

- `valid_context`: indica se o contexto foi aceito para geracao
- `validation_answerability`: pode ser `sufficient`, `partial` ou `insufficient`
- `validation_confidence`: confianca numerica entre `0.0` e `1.0`
- `validation_reason`: justificativa curta da decisao
- `validation_evidence`: trechos usados como evidencia

## Fluxo de Validacao

O `validate_context_node` combina duas estrategias:

- Validacao local: compara termos da pergunta com termos dos contextos recuperados e usa scores de retrieval como apoio.
- Validacao com Gemini: pede uma resposta JSON estruturada contendo `answerability`, `confidence`, `reason` e `evidence`.

Um contexto e aceito quando:

- `answerability` e `sufficient`, `confidence >= 0.65` e ha evidencias; ou
- `answerability` e `partial`, `confidence >= 0.45` e ha evidencias.

Se o Gemini falhar, a validacao local pode aprovar o contexto quando houver evidencia suficiente. Caso contrario, o fluxo segue para fallback.

## Fallback e Retentativas

Quando o contexto e rejeitado:

- O contexto recuperado e registrado em `context_excluded`
- Os dados transitorios da tentativa sao limpos
- O grafo tenta recuperar novamente enquanto `retrieval_attempts < max_attempts`
- Ao atingir o limite, a resposta informa que o contexto nao contem informacoes suficientes para criar um caderno confiavel

## Reranking

O `rerank_node` usa o servico `score_query_passage_pairs`, baseado em CrossEncoder, para pontuar pares pergunta-contexto.

Comportamento atual:

- Ordena os contextos por `rerank_score`
- Mantem ate 8 contextos com score maior ou igual a `0.0`
- Se nenhum contexto passar pelo filtro, usa os 5 melhores contextos como fallback

## Testes

Os testes locais usam mocks para validar partes do sistema sem depender de ChromaDB Cloud, Gemini ou download real de modelos.

```powershell
venv\Scripts\python.exe -m unittest discover -s tests
```

Cobertura atual dos testes:

- Rotas de chat e ingestao
- Uso de arquivo temporario na ingestao
- Chunking com preservacao de metadados
- Organizacao de documentos recuperados
- Validacao estruturada de contexto
- Parsing de resposta JSON da validacao
- Decisoes de roteamento apos validacao

## Limitacoes Conhecidas

- Nao ha autenticacao nos endpoints
- Nao ha limite explicito de tamanho de upload no codigo da rota
- O frontend e estatico e voltado para desenvolvimento local
- A API depende de servicos externos e credenciais para execucao ponta a ponta
- Arquivos em `models/`, alguns `repositories/` e algumas integracoes LLM ainda estao reservados para evolucao futura
