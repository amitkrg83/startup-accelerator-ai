import os

from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, SecretStr, HttpUrl, Field


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


class Settings(BaseModel):

    azure_openai_api_key: SecretStr = Field(min_length=1)

    azure_openai_endpoint: HttpUrl

    azure_openai_api_version: str = Field(min_length=1)

    chat_deployment: str = Field(min_length=1)

    embedding_deployment: str = Field(min_length=1)

    embedding_model: str = Field(min_length=1)


# Create application configuration
settings = Settings(
    azure_openai_api_key=os.getenv(
        "AZURE_OPENAI_API_KEY"
    ),

    azure_openai_endpoint=os.getenv(
        "AZURE_OPENAI_ENDPOINT"
    ),

    azure_openai_api_version=os.getenv(
        "AZURE_OPENAI_API_VERSION"
    ),

    chat_deployment=os.getenv(
        "AZURE_OPENAI_CHAT_DEPLOYMENT"
    ),

    embedding_deployment=os.getenv(
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
    ),

    embedding_model=os.getenv(
        "AZURE_OPENAI_EMBEDDING_MODEL"
    )
)