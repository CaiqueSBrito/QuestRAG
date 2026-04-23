from typing import List, TypedDict

class ChatState(TypedDict):
    question: str 
    context: List[str] #receber no retrieval
    sources: List[str] #receber no retrieval
    retrieval_attempts: int #receber no retrieval
    max_attempts: int #definido no validate
    response: str #receber no generate
    chunk_id: List[str] | None #receber no retrieval
    metadata: List[dict] | None #receber no retrieval