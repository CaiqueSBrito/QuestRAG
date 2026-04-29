from __future__ import annotations

import ast
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VAULT_ROOT = Path(r"C:\Users\gamer\Documents\Obsidian\QuestRAG")
DOC_ROOT = VAULT_ROOT / "Documentacao do Projeto"
MEMORY_FILE = Path(r"C:\Users\gamer\.codex\memories\questrag_documentation_policy.md")

PROJECT_FILES = [
    "README.md",
    ".env.example",
    "requirements.txt",
    "grafo.py",
    "docs/linkedin-post.md",
    "app/main.py",
    "app/api/dependencies.py",
    "app/api/routes/chat_routes.py",
    "app/api/routes/document_routes.py",
    "app/core/settings.py",
    "app/core/security.py",
    "app/core/logging.py",
    "app/core/exceptions.py",
    "app/graphs/rag_graph.py",
    "app/integrations/embeddings/huggingface_embeddings.py",
    "app/integrations/llm/base.py",
    "app/integrations/llm/gemini_client.py",
    "app/integrations/rerankers/cross_encoder_client.py",
    "app/integrations/vectorstores/chroma_client.py",
    "app/models/chat.py",
    "app/models/chunk.py",
    "app/models/document.py",
    "app/nodes/retrieve_node.py",
    "app/nodes/validate_context_node.py",
    "app/nodes/rerank_node.py",
    "app/nodes/generate_node.py",
    "app/nodes/fallback_node.py",
    "app/prompts/generation_prompt.py",
    "app/rag/chunks/chunker.py",
    "app/rag/loaders/pdf_loader.py",
    "app/repositories/chat_repository.py",
    "app/repositories/document_repository.py",
    "app/repositories/vector_repository.py",
    "app/schemas/chat_schema.py",
    "app/schemas/document_schema.py",
    "app/services/ingest_service.py",
    "app/services/rerank_service.py",
    "app/state/chat_state.py",
    "app/utils/organizer_retrieve.py",
    "app/utils/pdf_normalizer.py",
    "frontend/index.html",
    "frontend/app.js",
    "frontend/style.css",
    "frontend/serve.py",
    "tests/test_api_routes.py",
    "tests/test_rag_units.py",
]

FUNCTION_GROUPS = {
    "API e Endpoints": [
        "app/main.py",
        "app/api/routes/chat_routes.py",
        "app/api/routes/document_routes.py",
        "app/api/dependencies.py",
    ],
    "Contratos e Tipagem": [
        "app/schemas/chat_schema.py",
        "app/schemas/document_schema.py",
        "app/state/chat_state.py",
    ],
    "Ingestao de PDF": [
        "app/api/routes/document_routes.py",
        "app/services/ingest_service.py",
        "app/utils/pdf_normalizer.py",
        "app/rag/loaders/pdf_loader.py",
        "app/rag/chunks/chunker.py",
        "app/repositories/vector_repository.py",
    ],
    "Retrieval e Organizacao de Contexto": [
        "app/nodes/retrieve_node.py",
        "app/repositories/vector_repository.py",
        "app/utils/organizer_retrieve.py",
        "app/integrations/vectorstores/chroma_client.py",
        "app/integrations/embeddings/huggingface_embeddings.py",
    ],
    "Validacao de Contexto": [
        "app/nodes/validate_context_node.py",
        "app/state/chat_state.py",
        "app/core/settings.py",
    ],
    "Reranking": [
        "app/nodes/rerank_node.py",
        "app/services/rerank_service.py",
        "app/integrations/rerankers/cross_encoder_client.py",
    ],
    "Geracao com LLM": [
        "app/nodes/generate_node.py",
        "app/prompts/generation_prompt.py",
        "app/core/settings.py",
    ],
    "Fallback e Retentativas": [
        "app/nodes/fallback_node.py",
        "app/graphs/rag_graph.py",
        "app/state/chat_state.py",
    ],
    "Orquestracao LangGraph": [
        "app/graphs/rag_graph.py",
        "app/nodes/retrieve_node.py",
        "app/nodes/validate_context_node.py",
        "app/nodes/rerank_node.py",
        "app/nodes/generate_node.py",
        "app/nodes/fallback_node.py",
    ],
    "Configuracao e Infraestrutura": [
        "app/core/settings.py",
        "requirements.txt",
        ".env.example",
    ],
    "Frontend": [
        "frontend/index.html",
        "frontend/app.js",
        "frontend/style.css",
        "frontend/serve.py",
    ],
    "Testes": [
        "tests/test_api_routes.py",
        "tests/test_rag_units.py",
    ],
    "Arquivos Reservados": [
        "app/models/chat.py",
        "app/models/chunk.py",
        "app/models/document.py",
        "app/repositories/chat_repository.py",
        "app/repositories/document_repository.py",
        "app/core/security.py",
        "app/core/logging.py",
        "app/core/exceptions.py",
        "app/integrations/llm/base.py",
        "app/integrations/llm/gemini_client.py",
    ],
}

FILE_PURPOSES = {
    "README.md": "Documenta a visao geral, arquitetura, variaveis de ambiente, execucao, endpoints e status atual do projeto.",
    ".env.example": "Exemplo de variaveis de ambiente esperadas para executar o projeto sem expor segredos reais.",
    "requirements.txt": "Fixa as dependencias Python usadas pelo backend, RAG, LangGraph, ChromaDB, Gemini, embeddings e testes.",
    "grafo.py": "Contem um experimento isolado de LangGraph para jogo de adivinhacao; nao esta conectado ao fluxo principal do QuestRAG.",
    "docs/linkedin-post.md": "Registra um texto de divulgacao tecnica sobre a primeira versao funcional do projeto.",
    "app/main.py": "Cria a aplicacao FastAPI, registra os routers principais e expoe o health check.",
    "app/api/dependencies.py": "Arquivo reservado para dependencias compartilhadas de API; esta vazio no estado documentado.",
    "app/api/routes/chat_routes.py": "Expoe o endpoint de chat, monta o estado inicial e invoca o grafo RAG.",
    "app/api/routes/document_routes.py": "Expoe o endpoint de ingestao, valida PDF, usa arquivo temporario e chama o servico de ingestao.",
    "app/core/settings.py": "Centraliza configuracoes do projeto e variaveis de ambiente via Pydantic Settings.",
    "app/core/security.py": "Arquivo reservado para seguranca; esta vazio no estado documentado.",
    "app/core/logging.py": "Arquivo reservado para logging; esta vazio no estado documentado.",
    "app/core/exceptions.py": "Arquivo reservado para excecoes compartilhadas; esta vazio no estado documentado.",
    "app/graphs/rag_graph.py": "Define o grafo LangGraph principal e as regras de roteamento entre retrieval, validacao, rerank, geracao e fallback.",
    "app/integrations/embeddings/huggingface_embeddings.py": "Cria a funcao de embeddings HuggingFace configurada para normalizar vetores.",
    "app/integrations/llm/base.py": "Arquivo reservado para base de integracao LLM; esta vazio no estado documentado.",
    "app/integrations/llm/gemini_client.py": "Arquivo reservado para cliente Gemini dedicado; esta vazio no estado documentado.",
    "app/integrations/rerankers/cross_encoder_client.py": "Inicializa e reutiliza um CrossEncoder para reranking.",
    "app/integrations/vectorstores/chroma_client.py": "Inicializa e reutiliza cliente e colecao do ChromaDB Cloud.",
    "app/models/chat.py": "Arquivo reservado para entidade de dominio de chat; esta vazio no estado documentado.",
    "app/models/chunk.py": "Arquivo reservado para entidade de dominio de chunk; esta vazio no estado documentado.",
    "app/models/document.py": "Arquivo reservado para entidade de dominio de documento; esta vazio no estado documentado.",
    "app/nodes/retrieve_node.py": "Executa retrieval no vectorstore, incrementa tentativas e organiza contexto, fontes, chunk IDs e scores.",
    "app/nodes/validate_context_node.py": "Valida se o contexto recuperado sustenta o pedido, combinando heuristica local e avaliacao estruturada por Gemini.",
    "app/nodes/rerank_node.py": "Reordena os contextos recuperados com reranker e seleciona os melhores trechos para geracao.",
    "app/nodes/generate_node.py": "Monta prompts e chama Gemini para gerar a resposta final baseada no contexto.",
    "app/nodes/fallback_node.py": "Armazena contexto rejeitado, limpa dados transitorios e produz resposta final de insuficiencia apos o limite de tentativas.",
    "app/prompts/generation_prompt.py": "Guarda prompts XML reutilizaveis para geracao de cadernos de questoes.",
    "app/rag/chunks/chunker.py": "Divide documentos em chunks por tokens e adiciona chunk_id deterministico aos metadados.",
    "app/rag/loaders/pdf_loader.py": "Carrega PDF com PyPDFLoader e retorna documentos LangChain.",
    "app/repositories/chat_repository.py": "Arquivo reservado para persistencia de chat; esta vazio no estado documentado.",
    "app/repositories/document_repository.py": "Arquivo reservado para persistencia de documentos; esta vazio no estado documentado.",
    "app/repositories/vector_repository.py": "Centraliza acesso ao Chroma via LangChain Chroma, indexacao de documentos e busca por similaridade.",
    "app/schemas/chat_schema.py": "Define contratos Pydantic de entrada e saida do endpoint de chat.",
    "app/schemas/document_schema.py": "Define contrato Pydantic de resposta da ingestao de documentos.",
    "app/services/ingest_service.py": "Coordena normalizacao de PDF e indexacao no vectorstore.",
    "app/services/rerank_service.py": "Coordena predicao de scores de pares query-passage com CrossEncoder.",
    "app/state/chat_state.py": "Tipa o estado compartilhado que trafega pelo grafo LangGraph.",
    "app/utils/organizer_retrieve.py": "Converte documentos recuperados em listas paralelas de contexto, fontes, chunk IDs e scores.",
    "app/utils/pdf_normalizer.py": "Carrega PDF, padroniza metadata source quando fornecida e aplica chunker.",
    "frontend/index.html": "Define a interface estatica com abas para chat e upload de material.",
    "frontend/app.js": "Implementa comportamento do frontend: health check, chat, upload, renderizacao e historico.",
    "frontend/style.css": "Define estilos visuais, layout responsivo, estados e animacoes do frontend.",
    "frontend/serve.py": "Servidor local simples que entrega o frontend e faz proxy para a API FastAPI.",
    "tests/test_api_routes.py": "Testa endpoints FastAPI com mocks para chat e ingestao.",
    "tests/test_rag_units.py": "Testa unidades de chunking, organizacao de retrieval, ingestao, validacao e roteamento.",
}

DIRECTORY_PURPOSES = {
    ".": "Raiz do projeto, com README, dependencias, arquivos de ambiente e scripts auxiliares.",
    "app": "Pacote principal do backend FastAPI e do fluxo RAG.",
    "app/api": "Camada de API e dependencias compartilhadas.",
    "app/api/routes": "Rotas FastAPI; deve conter apenas endpoints e conversao entre HTTP e camadas internas.",
    "app/core": "Configuracao e componentes compartilhados de infraestrutura.",
    "app/graphs": "Orquestracao LangGraph do workflow RAG.",
    "app/integrations": "Clientes para servicos externos e bibliotecas de infraestrutura.",
    "app/integrations/embeddings": "Integracao com modelo de embeddings.",
    "app/integrations/llm": "Espaco reservado para clientes LLM dedicados.",
    "app/integrations/rerankers": "Integracao com reranker CrossEncoder.",
    "app/integrations/vectorstores": "Integracao com ChromaDB.",
    "app/models": "Entidades de dominio; arquivos ainda vazios no estado documentado.",
    "app/nodes": "Etapas executaveis do grafo LangGraph.",
    "app/prompts": "Prompts estruturados e reutilizaveis.",
    "app/rag": "Componentes especificos de leitura e preparacao de documentos para RAG.",
    "app/rag/chunks": "Chunking e criacao de identificadores de chunks.",
    "app/rag/loaders": "Loaders de documentos.",
    "app/repositories": "Acesso a dados e persistencia.",
    "app/schemas": "Contratos Pydantic de entrada e saida.",
    "app/services": "Regras e coordenacao de negocio fora das rotas.",
    "app/state": "Tipos do estado compartilhado do grafo.",
    "app/utils": "Utilitarios de transformacao e organizacao.",
    "frontend": "Interface web estatica e servidor de desenvolvimento.",
    "tests": "Testes automatizados do backend e do fluxo RAG.",
    "docs": "Documentos auxiliares do projeto.",
}


def safe_note_name(prefix: str, path_text: str) -> str:
    return f"{prefix} - " + path_text.replace("\\", " - ").replace("/", " - ").replace(":", "")


def note_link(prefix: str, path_text: str) -> str:
    return f"[[{safe_note_name(prefix, path_text)}]]"


def read_text(relative_path: str) -> str:
    path = PROJECT_ROOT / relative_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def fenced(language: str, code: str) -> str:
    code = code.rstrip()
    if not code:
        code = "arquivo vazio"
        language = "text"
    return f"```{language}\n{code}\n```"


def get_language(relative_path: str) -> str:
    suffix = Path(relative_path).suffix.lower()
    return {
        ".py": "python",
        ".js": "javascript",
        ".css": "css",
        ".html": "html",
        ".md": "markdown",
        ".txt": "text",
    }.get(suffix, "text")


def truncate_lines(text: str, max_lines: int = 18) -> str:
    lines = text.strip().splitlines()
    if len(lines) <= max_lines:
        return "\n".join(lines)
    return "\n".join(lines[:max_lines] + ["..."])


def ast_summary(relative_path: str, content: str) -> dict[str, list[str]]:
    if not relative_path.endswith(".py") or not content.strip():
        return {"classes": [], "functions": [], "imports": [], "assignments": []}
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return {"classes": [], "functions": [], "imports": [], "assignments": []}

    classes: list[str] = []
    functions: list[str] = []
    imports: list[str] = []
    assignments: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)
        elif isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            imports.append(module)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    assignments.append(target.id)
    return {
        "classes": classes,
        "functions": functions,
        "imports": imports,
        "assignments": assignments,
    }


def extract_defs(relative_path: str, content: str) -> list[str]:
    if not relative_path.endswith(".py") or not content.strip():
        return []
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return []
    lines = content.splitlines()
    snippets: list[str] = []
    for node in tree.body:
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        start = max(node.lineno - 1, 0)
        end = min(getattr(node, "end_lineno", node.lineno), len(lines))
        snippets.append("\n".join(lines[start:end]))
    return snippets


def relations_for(relative_path: str) -> list[str]:
    relations: dict[str, list[str]] = {
        "app/main.py": ["app/api/routes/chat_routes.py", "app/api/routes/document_routes.py", "app/core/settings.py"],
        "app/api/routes/chat_routes.py": ["app/graphs/rag_graph.py", "app/schemas/chat_schema.py"],
        "app/api/routes/document_routes.py": ["app/schemas/document_schema.py", "app/services/ingest_service.py"],
        "app/services/ingest_service.py": ["app/utils/pdf_normalizer.py", "app/repositories/vector_repository.py"],
        "app/utils/pdf_normalizer.py": ["app/rag/chunks/chunker.py"],
        "app/rag/chunks/chunker.py": ["app/integrations/embeddings/huggingface_embeddings.py"],
        "app/repositories/vector_repository.py": [
            "app/core/settings.py",
            "app/integrations/embeddings/huggingface_embeddings.py",
            "app/integrations/vectorstores/chroma_client.py",
        ],
        "app/graphs/rag_graph.py": [
            "app/state/chat_state.py",
            "app/nodes/retrieve_node.py",
            "app/nodes/validate_context_node.py",
            "app/nodes/rerank_node.py",
            "app/nodes/generate_node.py",
            "app/nodes/fallback_node.py",
        ],
        "app/nodes/retrieve_node.py": ["app/repositories/vector_repository.py", "app/utils/organizer_retrieve.py", "app/state/chat_state.py"],
        "app/nodes/validate_context_node.py": ["app/core/settings.py", "app/state/chat_state.py"],
        "app/nodes/rerank_node.py": ["app/services/rerank_service.py", "app/state/chat_state.py"],
        "app/nodes/generate_node.py": ["app/prompts/generation_prompt.py", "app/core/settings.py", "app/state/chat_state.py"],
        "app/nodes/fallback_node.py": ["app/state/chat_state.py"],
        "app/services/rerank_service.py": ["app/integrations/rerankers/cross_encoder_client.py"],
        "app/integrations/rerankers/cross_encoder_client.py": ["app/core/settings.py"],
        "app/integrations/embeddings/huggingface_embeddings.py": ["app/core/settings.py"],
        "app/integrations/vectorstores/chroma_client.py": ["app/core/settings.py"],
        "frontend/index.html": ["frontend/app.js", "frontend/style.css"],
        "frontend/app.js": ["app/api/routes/chat_routes.py", "app/api/routes/document_routes.py", "app/main.py"],
        "frontend/serve.py": ["frontend/index.html", "app/main.py"],
        "tests/test_api_routes.py": ["app/main.py", "app/api/routes/chat_routes.py", "app/api/routes/document_routes.py"],
        "tests/test_rag_units.py": [
            "app/rag/chunks/chunker.py",
            "app/utils/organizer_retrieve.py",
            "app/services/ingest_service.py",
            "app/nodes/validate_context_node.py",
            "app/graphs/rag_graph.py",
        ],
    }
    return relations.get(relative_path, [])


def build_file_doc(relative_path: str) -> str:
    content = read_text(relative_path)
    summary = ast_summary(relative_path, content)
    language = get_language(relative_path)
    directory = str(Path(relative_path).parent).replace("\\", "/")
    if directory == ".":
        directory = "."

    defs = extract_defs(relative_path, content)
    snippet = defs[0] if defs else truncate_lines(content, 18)
    classes = ", ".join(summary["classes"]) or "nenhuma"
    functions = ", ".join(summary["functions"]) or "nenhuma"
    assignments = ", ".join(summary["assignments"][:12]) or "nenhuma"
    purpose = FILE_PURPOSES.get(relative_path, "Arquivo do projeto documentado a partir do conteudo atual.")
    status = "arquivo vazio" if not content.strip() else "arquivo com implementacao ou conteudo"
    relations = relations_for(relative_path)
    relation_lines = "\n".join(f"- {note_link('Arquivo', item)} (`{item}`)" for item in relations) or "- Nenhuma conexao direta mapeada alem do diretorio."

    components = []
    if summary["classes"]:
        components.append(f"classes: {classes}")
    if summary["functions"]:
        components.append(f"funcoes: {functions}")
    if summary["assignments"]:
        components.append(f"variaveis/objetos de modulo: {assignments}")
    if not components:
        components.append(status)

    return f"""# Explicacao do Codigo: `{relative_path}`

## Visao geral

Esta nota explica o arquivo `{relative_path}` no estado atual do projeto.
{purpose}

Diretorio relacionado: {note_link('Diretorio', directory)}

---

## 1. Entrada esperada

### Explicacao simples e objetiva
O arquivo recebe dados por importacoes, chamadas internas, requisicoes HTTP, eventos de interface ou conteudo estatico conforme seu papel.
No estado atual, seus componentes identificados sao: {"; ".join(components)}.

### Trecho do codigo
{fenced(language, snippet)}

---

## 2. Regra de parada curta

### Explicacao simples e objetiva
O ponto de atencao imediato e: {status}.
Quando ha validacoes ou retornos antecipados, eles devem impedir que dados invalidos avancem para a proxima camada.

### Trecho do codigo
{fenced(language, truncate_lines(content, 12))}

---

## 3. Regra de aprovacao

### Explicacao simples e objetiva
Este arquivo e considerado pronto para uso quando cumpre seu papel sem misturar responsabilidades de outras camadas.
Para arquivos vazios, o papel atual e apenas reservar o local arquitetural.

### Trecho do codigo
{fenced("text", "classes: " + classes + "\\nfuncoes: " + functions + "\\nvariaveis_de_modulo: " + assignments)}

---

## 4. Papel no novo workflow

### Explicacao simples e objetiva
Conexoes diretas mapeadas para este arquivo:

{relation_lines}

### Trecho do codigo
{fenced("text", f"diretorio: {directory}\\narquivo: {relative_path}")}

---

## Resumo tecnico

### Explicacao simples e objetiva
{purpose}

### Trecho do codigo
{fenced(language, snippet)}

---

## Observacoes importantes

### Explicacao simples e objetiva
Esta documentacao foi gerada a partir do conteudo real do arquivo em 2026-04-29.
Nao foi atribuido comportamento a arquivos vazios ou apenas reservados.

### Trecho do codigo
{fenced("text", f"status: {status}\\npath: {relative_path}")}
"""


def build_directory_doc(directory: str, files: list[str]) -> str:
    purpose = DIRECTORY_PURPOSES.get(directory, "Diretorio do projeto.")
    file_lines = "\n".join(f"- {note_link('Arquivo', file)} (`{file}`)" for file in sorted(files)) or "- Nenhum arquivo documentado diretamente."
    child_dirs = sorted({str(Path(file).parent).replace("\\", "/") for file in PROJECT_FILES if str(Path(file).parent).replace("\\", "/").startswith(directory.rstrip("/") + "/")})
    child_lines = "\n".join(f"- {note_link('Diretorio', child)}" for child in child_dirs if child != directory) or "- Nenhum subdiretorio documentado."
    return f"""# Explicacao do Codigo: `{directory}`

## Visao geral

Esta nota explica o diretorio `{directory}` no estado atual do projeto.
{purpose}

---

## 1. Entrada esperada

### Explicacao simples e objetiva
Este diretorio agrupa arquivos com responsabilidade arquitetural comum.

### Trecho do codigo
```text
diretorio: {directory}
```

---

## 2. Regra de parada curta

### Explicacao simples e objetiva
Arquivos deste diretorio devem manter a responsabilidade da camada descrita.

### Trecho do codigo
```text
responsabilidade: {purpose}
```

---

## 3. Regra de aprovacao

### Explicacao simples e objetiva
A camada esta coerente quando seus arquivos nao assumem responsabilidades de outras camadas.

### Trecho do codigo
```text
arquivos_documentados: {len(files)}
```

---

## 4. Papel no novo workflow

### Explicacao simples e objetiva
Arquivos ligados a este diretorio:

{file_lines}

Subdiretorios ligados:

{child_lines}

### Trecho do codigo
```text
diretorio: {directory}
```

---

## Resumo tecnico

### Explicacao simples e objetiva
{purpose}

### Trecho do codigo
```text
{directory}
```

---

## Observacoes importantes

### Explicacao simples e objetiva
Esta nota serve como ponto de conexao entre indices funcionais e notas por arquivo.

### Trecho do codigo
```text
tipo: diretorio
```
"""


def build_function_index(name: str, files: list[str]) -> str:
    file_lines = "\n".join(f"- {index + 1}. {note_link('Arquivo', file)} (`{file}`)" for index, file in enumerate(files))
    directory_lines = "\n".join(
        f"- {note_link('Diretorio', directory)}"
        for directory in sorted({str(Path(file).parent).replace("\\", "/") for file in files})
    )
    return f"""# Explicacao do Codigo: `{name}`

## Visao geral

Esta nota indexa os arquivos que participam da funcao `{name}` no projeto.

---

## 1. Entrada esperada

### Explicacao simples e objetiva
Use esta nota para navegar pelos arquivos relacionados a `{name}`.

### Trecho do codigo
```text
funcao: {name}
```

---

## 2. Regra de parada curta

### Explicacao simples e objetiva
Se um arquivo listado estiver vazio, ele esta documentado como reservado e nao como implementacao ativa.

### Trecho do codigo
```text
arquivos_mapeados: {len(files)}
```

---

## 3. Regra de aprovacao

### Explicacao simples e objetiva
O indice esta correto quando aponta para arquivos reais e para seus respectivos diretorios.

### Trecho do codigo
```text
{chr(10).join(files)}
```

---

## 4. Papel no novo workflow

### Explicacao simples e objetiva
Arquivos desta funcao:

{file_lines}

Diretorios envolvidos:

{directory_lines}

### Trecho do codigo
```text
indice_funcional: {name}
```

---

## Resumo tecnico

### Explicacao simples e objetiva
`{name}` depende dos arquivos listados acima e deve ser atualizado quando qualquer arquivo da funcao mudar.

### Trecho do codigo
```text
atualizar_ao_mudar: true
```

---

## Observacoes importantes

### Explicacao simples e objetiva
Este indice e separado das notas por diretorio para permitir navegacao por capacidade do sistema.

### Trecho do codigo
```text
tipo: indice_por_funcao
```
"""


def build_project_index() -> str:
    file_lines = "\n".join(f"- {note_link('Arquivo', file)} (`{file}`)" for file in PROJECT_FILES)
    dir_map: dict[str, list[str]] = {}
    for file in PROJECT_FILES:
        directory = str(Path(file).parent).replace("\\", "/")
        dir_map.setdefault(directory, []).append(file)
    directory_lines = "\n".join(f"- {note_link('Diretorio', directory)}" for directory in sorted(dir_map))
    function_lines = "\n".join(f"- [[Funcao - {name}]]" for name in FUNCTION_GROUPS)
    return f"""# Explicacao do Codigo: `QuestRAG`

## Visao geral

Esta nota e o indice central da documentacao do projeto QuestRAG.
O projeto e uma API RAG com FastAPI, LangGraph, ChromaDB, embeddings HuggingFace, reranker CrossEncoder, Gemini e frontend estatico.

---

## 1. Entrada esperada

### Explicacao simples e objetiva
Use este indice como ponto de partida para navegar por arquivos, diretorios e funcoes do sistema.

### Trecho do codigo
```text
projeto: QuestRAG
data_documentacao: 2026-04-29
```

---

## 2. Regra de parada curta

### Explicacao simples e objetiva
A documentacao nao atribui comportamento a arquivos vazios.
Arquivos reservados aparecem explicitamente nos indices.

### Trecho do codigo
```text
regra: nao inventar comportamento ausente
```

---

## 3. Regra de aprovacao

### Explicacao simples e objetiva
A navegacao principal esta aprovada quando cada arquivo possui nota propria, diretorio relacionado e indice funcional quando aplicavel.

### Trecho do codigo
```text
arquivos_documentados: {len(PROJECT_FILES)}
indices_funcionais: {len(FUNCTION_GROUPS)}
```

---

## 4. Papel no novo workflow

### Explicacao simples e objetiva
Indices por funcao:

{function_lines}

Diretorios:

{directory_lines}

Arquivos:

{file_lines}

### Trecho do codigo
```text
retrieve -> validate -> rerank -> generate | fallback
```

---

## Resumo tecnico

### Explicacao simples e objetiva
Esta documentacao conecta a estrutura fisica do projeto com as capacidades funcionais do sistema.

### Trecho do codigo
```text
backend: FastAPI + LangGraph
rag: ChromaDB + HuggingFace Embeddings + CrossEncoder + Gemini
frontend: HTML + CSS + JavaScript
```

---

## Observacoes importantes

### Explicacao simples e objetiva
Toda task futura deve ser documentada no diretorio `Documentacao do Projeto/99 - Registro de Acoes`.

### Trecho do codigo
```text
politica_persistente: documentar toda task no registro de acoes
```
"""


def build_action_log() -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""# Explicacao do Codigo: `task-documentacao-projeto-2026-04-29`

## Visao geral

Esta nota registra a task executada para criar a documentacao completa do projeto no vault Obsidian.

---

## 1. Entrada esperada

### Explicacao simples e objetiva
Pedido do usuario: criar documentacao de todo o projeto, seguir o template existente no Obsidian, conectar arquivos a diretorios, criar indices por funcao e criar um diretorio para registrar toda acao feita no projeto.

### Trecho do codigo
```text
vault: C:\\Users\\gamer\\Documents\\Obsidian\\QuestRAG
projeto: C:\\Users\\gamer\\Documents\\projetos_python\\projetos fast_api\\LangGraph Treino
```

---

## 2. Regra de parada curta

### Explicacao simples e objetiva
Antes de documentar, foi lido o template `Template.md` e foram inspecionados os arquivos reais do projeto.

### Trecho do codigo
```text
template_lido: Template.md
arquivos_mapeados: {len(PROJECT_FILES)}
```

---

## 3. Regra de aprovacao

### Explicacao simples e objetiva
A task foi considerada concluida ao gerar notas por arquivo, notas por diretorio, indices por funcao, indice central, registro de acao e memoria persistente.

### Trecho do codigo
```text
status: concluido
data_hora_local: {timestamp}
```

---

## 4. Papel no novo workflow

### Explicacao simples e objetiva
Este registro inaugura o diretorio de historico de acoes do projeto.
A partir desta task, toda nova task deve gerar uma nota nesse mesmo diretorio.

### Trecho do codigo
```text
diretorio_de_acoes: Documentacao do Projeto/99 - Registro de Acoes
```

---

## Resumo tecnico

### Explicacao simples e objetiva
Foi criado um conjunto navegavel de documentacao Markdown com links Obsidian entre arquivos, diretorios e funcoes do sistema.

### Trecho do codigo
```text
notas_por_arquivo: {len(PROJECT_FILES)}
indices_por_funcao: {len(FUNCTION_GROUPS)}
```

---

## Observacoes importantes

### Explicacao simples e objetiva
Arquivos vazios foram documentados como reservados.
Nenhuma regra de negocio inexistente foi inventada para esses arquivos.

### Trecho do codigo
```text
regra: maxima exatidao tecnica
```
"""


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    (DOC_ROOT / "00 - Indice Geral").mkdir(parents=True, exist_ok=True)
    (DOC_ROOT / "01 - Arquivos").mkdir(parents=True, exist_ok=True)
    (DOC_ROOT / "02 - Diretorios").mkdir(parents=True, exist_ok=True)
    (DOC_ROOT / "03 - Indices por Funcao").mkdir(parents=True, exist_ok=True)
    (DOC_ROOT / "99 - Registro de Acoes").mkdir(parents=True, exist_ok=True)

    write_file(DOC_ROOT / "00 - Indice Geral" / "QuestRAG - Indice Geral.md", build_project_index())

    for relative_path in PROJECT_FILES:
        write_file(
            DOC_ROOT / "01 - Arquivos" / f"{safe_note_name('Arquivo', relative_path)}.md",
            build_file_doc(relative_path),
        )

    dir_map: dict[str, list[str]] = {}
    for relative_path in PROJECT_FILES:
        directory = str(Path(relative_path).parent).replace("\\", "/")
        dir_map.setdefault(directory, []).append(relative_path)
    for directory, files in sorted(dir_map.items()):
        write_file(
            DOC_ROOT / "02 - Diretorios" / f"{safe_note_name('Diretorio', directory)}.md",
            build_directory_doc(directory, files),
        )

    for name, files in FUNCTION_GROUPS.items():
        write_file(DOC_ROOT / "03 - Indices por Funcao" / f"Funcao - {name}.md", build_function_index(name, files))

    write_file(DOC_ROOT / "99 - Registro de Acoes" / "2026-04-29 - Criacao da documentacao do projeto.md", build_action_log())

    write_file(
        MEMORY_FILE,
        """# QuestRAG documentation policy

- For the project at `C:\\Users\\gamer\\Documents\\projetos_python\\projetos fast_api\\LangGraph Treino`, every completed task must be documented in the Obsidian vault directory `C:\\Users\\gamer\\Documents\\Obsidian\\QuestRAG\\Documentacao do Projeto\\99 - Registro de Acoes`.
- Keep technical accuracy strict: do not invent behavior for empty or reserved files.
- When project files change, update the related file note, directory note, and functional index in `Documentacao do Projeto`.
""",
    )

    print(f"Documentacao gerada em: {DOC_ROOT}")
    print(f"Memoria persistente atualizada em: {MEMORY_FILE}")


if __name__ == "__main__":
    main()
