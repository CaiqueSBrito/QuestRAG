# QuestRAG

[![Tests](https://github.com/CaiqueSBrito/QuestRAG/actions/workflows/tests.yml/badge.svg)](https://github.com/CaiqueSBrito/QuestRAG/actions/workflows/tests.yml)

Turn a study PDF into practice questions with a commented answer key in Brazilian Portuguese. QuestRAG returns the passages, chunk IDs and scores behind the answer so you can check what the model used.

On [18 labeled questions](evaluation/questions.json) about Brazil's Consumer Defense Code, the cross-encoder moved the correct passage into first place on **18/18 queries**, up from **10/18** with vector search alone. In a larger [140-chunk, 11-document test](#multi-document-retrieval-and-latency), it moved Hit@1 from **23/42 to 41/42**. [Reproduce the comparison](#retrieval-evaluation) locally without an LLM key.

## One real request

I uploaded [sample.pdf](evaluation/sample.pdf) (20 chunks), then called `POST /chat` (HTTP 200). This run used local Chroma, CPU inference and `google/gemini-2.5-flash-lite` through OpenRouter. Both routes ran in-process through FastAPI's TestClient, without mocks. Ingestion has since moved to a background job, and chunk IDs now start with the tenant name.

**Request**

> Crie uma questão de verdadeiro ou falso sobre o prazo máximo para sanar um vício do produto, conforme o art. 18, § 1º do CDC. Cite o prazo no gabarito.

**Generated statement**

> De acordo com o Art. 18, § 1º do Código de Defesa do Consumidor, o prazo máximo que o fornecedor tem para sanar um vício em produto durável ou não durável é de 15 dias.

**Answer key**

> Falso. O prazo máximo para que o fornecedor sane o vício do produto é de 30 dias, conforme estabelecido no Art. 18, § 1º do Código de Defesa do Consumidor. Caso o vício não seja sanado nesse período, o consumidor pode exigir a substituição do produto, a restituição da quantia paga ou o abatimento proporcional do preço. (sample.pdf)

**How to check it:** the first reranked chunk (`8dadbdd5121f3e3b`, PDF page 15) contains “Não sendo o vício sanado no prazo máximo de trinta dias”. Validation returned `sufficient` on the first retrieval attempt. The model deliberately used a false statement for the quiz; the answer key corrects it. Wording can vary between runs.

## Retrieval evaluation

```bash
# From the repository root, with Python 3.12
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m evaluation.retrieval
```

The first run downloads the tokenizer and model weights. The [evaluation script](evaluation/retrieval.py) builds an in-memory Chroma index, prints the rank for each question and compares both orderings of the same candidate pool. It does not write to your application index or call an LLM.

| Hit rate | Vector search | After reranking | Change |
| --- | ---: | ---: | ---: |
| Hit@1 | 10/18 (55.6%) | 18/18 (100%) | +44.4 pp |
| Hit@3 | 13/18 (72.2%) | 18/18 (100%) | +27.8 pp |
| Hit@5 | 16/18 (88.9%) | 18/18 (100%) | +11.1 pp |

A hit means at least one of the first *k* chunks contains the labeled evidence **on the labeled PDF page**. Matching ignores whitespace and case. Overlapping chunks can both qualify; a label that no longer matches the PDF stops the run. For example, the evidence about liability for perishable products (Art. 13) moved from rank 4 to rank 1.

- **Corpus:** a 20-page study PDF prepared from selected excerpts of [Lei nº 8.078/1990](https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm), one article per page. It is not the official publication or the complete statute.
- **Models:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` for normalized embeddings and `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` for pair scoring.
- **Scope:** 20 chunks and a candidate limit of 20 mean every passage was available to the reranker. This small, single-document benchmark measures ordering, not recall over a large corpus, generated answer quality or performance on unseen domains.

### Multi-document retrieval and latency

The single-PDF test above cannot show what happens when the right passage never reaches the reranker. This one can: 11 documents and 140 chunks compete for the same 20 candidate slots. Ten are synthetic Portuguese university regulations that cover identical topics with different values, so a passage from the wrong university is a plausible wrong answer.

| 42 questions | Vector search | After reranking |
| --- | ---: | ---: |
| Hit@1 | 23/42 (54.8%) | 41/42 (97.6%) |
| Hit@3 | 30/42 (71.4%) | 41/42 (97.6%) |
| Hit@5 | 34/42 (81.0%) | 41/42 (97.6%) |
| Correct passage among 20 candidates | 41/42 (97.6%) | n/a |

The one miss is a first-stage failure. "Monografia" and "avaliadores" did not retrieve the passage that says "trabalho" and "banca", and a reranker cannot recover a passage it never receives. Improving that case means better first-stage retrieval, not a better reranker.

On an Intel Core 5 210H, without a GPU, the median query took 15 ms to retrieve and 422 ms to rerank (p95: 24 ms and 1,262 ms). Reranking accounts for nearly all local latency.

```bash
python -m evaluation.multidoc          # local models, rewrites multidoc_results.json
python -m evaluation.multidoc --check  # recompute the table offline
```

I wrote the [24 new questions](evaluation/multidoc_questions.json) and the [regulations](evaluation/corpus.py) for this test and fixed the labels before the first run. The regulations are templated text, not real institutional documents, so these rates do not predict performance on other corpora. Generated-answer faithfulness is not measured.

## Run the application

Copy `.env.example` to `.env` and set **one** key for chat: `OPENROUTER_API_KEY` (Flash Lite by default) or `GEMINI_API_KEY` (direct Gemini 2.5 Flash, takes precedence). Ingestion and the retrieval benchmark need neither. Validation and generation send the request and retrieved text to the selected provider and may incur charges.

```bash
# After the Python setup above
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Alternatively, run the API in Docker with persistent storage and model cache:

```bash
docker build -t questrag .
docker run --rm --env-file .env -p 127.0.0.1:8000:8000 \
  -v questrag-data:/app/.chroma -v questrag-cache:/home/app/.cache questrag
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or run `python frontend/serve.py` in another terminal for the [local web client](http://127.0.0.1:3000). To reproduce the example against an empty collection:

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/documents/ingest -F 'file=@evaluation/sample.pdf'  # returns job_id
curl -fsS http://127.0.0.1:8000/documents/jobs/JOB_ID  # wait for "completed"
curl -fsS http://127.0.0.1:8000/chat -H 'Content-Type: application/json' \
  -d '{"question":"Crie uma questão de verdadeiro ou falso sobre o prazo máximo para sanar um vício do produto, conforme o art. 18, § 1º do CDC. Cite o prazo no gabarito.","max_attempts":2}'
```

Chroma persists text, embeddings and metadata under `.chroma/` by default. For Chroma Cloud, set `CHROMA_API_KEY`, `CHROMA_TENANT` and `CHROMA_DATABASE` together. Set `CHROMA_COLLECTION_NAME` to a new collection and reindex when switching embedding models; equal vector dimensions do not imply compatible embeddings.

### Ingestion jobs

`POST /documents/ingest` returns HTTP 202 and a job ID. One background worker extracts and indexes PDFs, so a slow document does not hold the request open. `GET /documents/jobs/{job_id}` reports `queued`, `processing`, `completed` or `failed`, with `error_code` set to `no_text`, `ingest_failed` or `interrupted`.

- The server stops reading a body that exceeds `MAX_UPLOAD_BYTES` (20 MiB by default) and returns 413, even without a `Content-Length` header.
- With `INGEST_QUEUE_SIZE` jobs waiting or running, new uploads get 503.
- Status survives restarts in SQLite. Uploaded files do not, so unfinished jobs become `interrupted` and need a new upload. Run a single API process.

### Tenants

By default there is one `local` tenant and no authentication. To separate users, give each one an API key and store only its SHA-256 hash:

```bash
printf %s "$KEY" | sha256sum
# .env
TENANT_API_KEYS=ana=<sha256>,bia=<sha256>
```

Requests then need `Authorization: Bearer <key>`. The key determines the tenant for ingestion, job lookup, retrieval and retries. An invalid configuration stops the server from starting. The bundled web client supports local mode only. Collections indexed before this change have no tenant metadata: ingest those PDFs again.

### Traces

Set `TRACE_FILE=traces.jsonl` or `TRACE_OTLP_ENDPOINT` to record OpenTelemetry spans for each ingestion stage and graph node. They hold durations, attempts, passage counts, scores and error types, never questions, passages, answers or exception messages. Tracing is off by default.

## How it works

1. **Ingest:** FastAPI writes a temporary PDF, extracts text with pypdf and splits each page into 500-token windows with 50-token overlap. The API deletes the temporary file after ingestion. Chunk IDs derive from the tenant, source, page, window index and text prefix.
2. **Retrieve and validate:** [LangGraph](app/graphs/rag_graph.py) retrieves up to 20 passages. A structured model verdict requires evidence and a confidence of at least 0.65 for `sufficient` or 0.45 for `partial`. A local term-overlap heuristic can accept context if model validation fails or rejects it.
3. **Retry or rerank:** rejected chunks are excluded on the next attempt. Exhausting the attempt budget returns an insufficient-context message. For accepted context, the cross-encoder keeps up to eight nonnegative results, or the best five if all scores are negative.
4. **Generate:** Gemini receives the selected text, filenames and student request. In the response, `context`, `sources`, `chunk_id`, `retrieval_score` and `reranked_score` follow the same reranked order.

## Tests and limits

```bash
python -m unittest discover -s tests
```

[GitHub Actions](.github/workflows/tests.yml) runs the unit and API tests on pushes and pull requests. These tests use local fixtures and doubles, not paid calls or model weights. The tokenizer can require a first-use download. CI also recomputes the published multi-document summary from its recorded ranks. It does not re-run the models.

This is a local study tool. Scanned PDFs need OCR first. There is no rate limiting, key rotation or encryption at rest. Do not expose the server publicly or upload sensitive documents. The context check is heuristic, not a guarantee of factual accuracy; verify the answer key against the cited passage.
