from config.settings import settings


def main():

    print("Testing application configuration...\n")

    print(
        "Azure Endpoint:",
        settings.azure_openai_endpoint
    )

    print(
        "API Version:",
        settings.azure_openai_api_version
    )

    print(
        "Chat Deployment:",
        settings.chat_deployment
    )

    print(
        "Embedding Deployment:",
        settings.embedding_deployment
    )

    print(
        "Embedding Model:",
        settings.embedding_model
    )

    print(
        "API Key:",
        settings.azure_openai_api_key
    )

    print("\nConfiguration loaded successfully!")


if __name__ == "__main__":
    main()