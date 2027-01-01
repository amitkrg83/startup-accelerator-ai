from openai import (
    AuthenticationError,
    APIConnectionError,
    RateLimitError,
    APIStatusError
)

from config.azure_client import get_azure_client
from config.settings import settings


def check_chat_model():

    print("Testing Azure OpenAI Chat Model...\n")

    client = get_azure_client()

    response = client.chat.completions.create(

        model=settings.chat_deployment,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a startup research expert. "
                    "Provide concise and practical answers."
                )
            },
            {
                "role": "user",
                "content": (
                    "Suggest three startup ideas "
                    "in the fintech industry."
                )
            }
        ]
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("Empty chat response.")

    print("Chat model connection successful!\n")

    print("Response:")
    print(result)

    if response.usage:

        print("\nToken Usage:")

        print(
            "Input Tokens:",
            response.usage.prompt_tokens
        )

        print(
            "Output Tokens:",
            response.usage.completion_tokens
        )

        print(
            "Total Tokens:",
            response.usage.total_tokens
        )


if __name__ == "__main__":

    try:

        check_chat_model()

    except AuthenticationError:
        print("Authentication failed. Check your API key.")
        raise SystemExit(1)

    except APIConnectionError:
        print("Unable to connect to Azure OpenAI.")
        raise SystemExit(1)

    except RateLimitError:
        print("Rate limit or quota exceeded.")
        raise SystemExit(1)

    except APIStatusError as error:
        print("Azure API error:", error.status_code)
        raise SystemExit(1)