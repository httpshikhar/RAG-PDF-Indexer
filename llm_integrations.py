import openai
from config import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_LLM_DEPLOYMENT_NAME,
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME,
)

client = openai.AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version="2023-05-15",
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
)


def get_embeddings(texts: list[str]):
    """Generates embeddings for a list of texts using Azure OpenAI."""
    response = client.embeddings.create(
        input=texts, model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME
    )
    return [item.embedding for item in response.data]


def get_chat_completion(prompt: str, context: str):
    """Generates a chat completion using Azure OpenAI."""
    response = client.chat.completions.create(
        model=AZURE_OPENAI_LLM_DEPLOYMENT_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Use the following context to answer the user's question.",
            },
            {"role": "user", "content": f"Context: {context}\n\nQuestion: {prompt}"},
        ],
    )
    return response.choices[0].message.content