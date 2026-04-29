# QuestRAG

Sistema RAG para geracao de cadernos de questoes para concursos publicos, com ingestao de PDFs, indexacao em ChromaDB e resposta com recuperacao de contexto usando FastAPI, LangGraph, LangChain, embeddings HuggingFace, reranker CrossEncoder e Gemini.

## Arquitetura

```text
PDF upload
 -> arquivo temporario
 -> PyPDFLoader
 -> Document(page_content, metadata)
 -> chunker
 -> ChromaDB

Pergunta
 -> retrieve_node
 -> validate_context_node
 -> rerank_node
 -> generate_node
 -> resposta com fontes
```

O PDF enviado pela API nao e persistido localmente. Ele e salvo apenas em diretorio temporario durante a leitura. O armazenamento permanente dos chunks, embeddings e metadados acontece no ChromaDB.

## Estrutura

```text
app/
  api/routes/       Rotas FastAPI
  core/             Configuracoes e componentes compartilhados
  graphs/           Grafo LangGraph
  nodes/            Etapas do fluxo RAG
  prompts/          Prompts reutilizaveis
  rag/              Loaders e chunking
  repositories/     Acesso a ChromaDB/vectorstore
  schemas/          Contratos Pydantic
  services/         Regras de negocio
  state/            Estado compartilhado do grafo
  utils/            Utilitarios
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

## Como Rodar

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

## Fazer Pergunta

```powershell
curl -X POST "http://127.0.0.1:8000/chat" `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"Explique o conteudo principal do documento\",\"max_attempts\":3}"
```

Resposta esperada:

```json
{
  "question": "Explique o conteudo principal do documento",
  "response": "...",
  "context": ["..."],
  "sources": ["arquivo.pdf"],
  "chunk_id": ["..."],
  "retrieval_attempts": 1,
  "max_attempts": 3,
  "retrieval_score": [0.82],
  "reranked_score": [0.76],
  "valid_context": true
}
```

## Testes

Os testes locais usam mocks para validar API, ingestao e organizacao do contexto sem depender de ChromaDB, Gemini ou download de modelos.

```powershell
venv\Scripts\python.exe -m unittest discover -s tests
```

## Status

Implementado:

- API FastAPI com `/health`, `/documents/ingest` e `/chat`
- Ingestao de PDF via arquivo temporario
- Indexacao dos chunks no ChromaDB
- Grafo LangGraph com retrieve, validate, rerank, generate e fallback
- Metadados padronizados com `source`, `page` e `chunk_id`
- Testes locais com mocks

Validacao externa necessaria antes de producao:

- Credenciais reais do ChromaDB Cloud
- `GEMINI_API_KEY` valida
- Download/cache dos modelos de embedding e rerank
- Teste ponta a ponta com PDF real
