import chromadb

from pathlib import Path


class VectorStore:

    def __init__(self):

        database_path = (
            Path(__file__).resolve().parent.parent
            / "chroma_db"
        )

        self.client = chromadb.PersistentClient(
            path=str(database_path)
        )

        self.collection = (
            self.client.get_or_create_collection(
                name="startup_accelerator_memory",
                embedding_function=None,
                configuration={
                    "hnsw": {
                        "space": "cosine"
                    }
                }
            )
        )

    def save(
        self,
        document_id: str,
        document: str,
        embedding: list[float],
        metadata: dict
    ):

        self.collection.upsert(
            ids=[document_id],
            documents=[document],
            embeddings=[embedding],
            metadatas=[metadata]
        )

        print(
            f"[Vector Store] Saved document: {document_id}"
        )

    def search(
        self,
        embedding: list[float],
        founder_id: str,
        top_k: int = 3
    ) -> list[dict]:

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=[embedding],
            where={"founder_id": founder_id},
            n_results=min(
                top_k,
                self.collection.count()
            ),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        memories = []

        for index, document in enumerate(
            results["documents"][0]
        ):

            memories.append({
                "id": results["ids"][0][index],
                "document": document,
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index]
            })

        return memories

    def count(self) -> int:

        return self.collection.count()