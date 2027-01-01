from functools import lru_cache

from openai import AzureOpenAI

from config.settings import settings


@lru_cache(maxsize=1)
def get_azure_client() -> AzureOpenAI:

    """
    Create and reuse an Azure OpenAI client.
    """

    client = AzureOpenAI(

        api_key=(
            settings.azure_openai_api_key
            .get_secret_value()
        ),

        azure_endpoint=str(
            settings.azure_openai_endpoint
        ),

        api_version=(
            settings.azure_openai_api_version
        ),

        timeout=60.0,

        max_retries=3
    )

    return client