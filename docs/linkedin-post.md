# Post LinkedIn

Finalizei a primeira versao funcional de uma API RAG com FastAPI, LangGraph, ChromaDB e Gemini.

O projeto permite ingerir PDFs, transformar o conteudo em chunks, persistir os embeddings no ChromaDB e responder perguntas usando um fluxo orquestrado com LangGraph.

Arquitetura principal:

- FastAPI para exposicao da API
- LangGraph para orquestrar o fluxo RAG
- PyPDFLoader para leitura dos PDFs
- ChromaDB como vector database
- HuggingFace Embeddings para vetorizacao
- CrossEncoder para reranking
- Gemini para validacao de contexto e geracao da resposta

Fluxo implementado:

```text
PDF
 -> PyPDFLoader
 -> chunks
 -> embeddings
 -> ChromaDB
 -> retrieval
 -> validacao de contexto
 -> reranking
 -> geracao da resposta
```

Tambem deixei a API com endpoints para ingestao e chat:

```text
POST /documents/ingest
POST /chat
GET /health
```

Um ponto importante da arquitetura: os PDFs enviados nao ficam armazenados localmente. Eles sao usados apenas de forma temporaria para extracao do texto; o armazenamento persistente fica no ChromaDB, com chunks, embeddings e metadados.

Esse projeto foi uma boa oportunidade para trabalhar separacao de responsabilidades entre rotas, schemas, services, repositories, nodes e graph, mantendo a logica de negocio fora da camada de API.

Proximos passos:

- ampliar testes de integracao com documentos reais
- melhorar observabilidade do pipeline
- adicionar avaliacao automatica das respostas
- evoluir filtros por documento, pagina e colecao

#FastAPI #LangGraph #RAG #ChromaDB #Python #LLM #IA #Backend
