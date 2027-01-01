from config.azure_client import get_azure_client
from config.settings import settings


def check_embedding_model():

    print("Testing Azure OpenAI Embeddings...\n")

    client = get_azure_client()

    text = (
        "A fintech startup that automates "
        "payment reconciliation for banks."
    )

    response = client.embeddings.create(

        model=settings.embedding_deployment,

        input=text
    )

    vector = response.data[0].embedding

    if not vector:
        raise ValueError("Empty embedding response.")

    print("Embedding connection successful!")

    print("\nOriginal Text:")
    print(text)

    print("\nVector Dimensions:", len(vector))

    print("\nFirst 5 Values:")
    print(vector[:5])

    print(
        "\nTotal Tokens:",
        response.usage.total_tokens
    )


if __name__ == "__main__":
    check_embedding_model()