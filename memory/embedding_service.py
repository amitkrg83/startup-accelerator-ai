from config.azure_client import get_azure_client
from config.settings import settings
from monitoring import record_usage


class EmbeddingService:

    def __init__(self):

        self.client = get_azure_client()

        self.model = settings.embedding_deployment

    def generate_embedding(
        self,
        text: str
    ) -> list[float]:

        if not text.strip():

            raise ValueError(
                "Embedding input cannot be empty."
            )

        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )

        # Record embedding token usage
        record_usage(
            response,
            "embedding"
        )

        embedding = response.data[0].embedding

        print(
            f"[Embedding] Generated "
            f"{len(embedding)} dimensions"
        )

        return embedding