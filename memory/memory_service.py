import hashlib

from datetime import datetime, timezone

from memory.embedding_service import EmbeddingService
from memory.vector_store import VectorStore


class MemoryService:

    def __init__(self):

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

    def save_memory(
        self,
        founder_id: str,
        agent_name: str,
        domain: str,
        content: str
    ):

        document_id = hashlib.sha256(
            f"{founder_id}:{agent_name}:{domain}"
            .encode("utf-8")
        ).hexdigest()

        embedding = (
            self.embedding_service.generate_embedding(
                content
            )
        )

        metadata = {
            "founder_id": founder_id,
            "agent_name": agent_name,
            "domain": domain,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        self.vector_store.save(
            document_id=document_id,
            document=content,
            embedding=embedding,
            metadata=metadata
        )

    def retrieve_memory(
        self,
        founder_id: str,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        if self.vector_store.count() == 0:
            return []

        embedding = (
            self.embedding_service.generate_embedding(
                query
            )
        )

        return self.vector_store.search(
            embedding=embedding,
            founder_id=founder_id,
            top_k=top_k
        )