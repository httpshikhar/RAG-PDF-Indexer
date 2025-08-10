import certifi
from pinecone import Pinecone
from pinecone.exceptions import NotFoundException
from config import PINECONE_API_KEY, PINECONE_ENVIRONMENT, PINECONE_INDEX_NAME
from llm_integrations import get_embeddings

pc = Pinecone(api_key=PINECONE_API_KEY, environment=PINECONE_ENVIRONMENT, ssl_ca_certs=certifi.where())
index = pc.Index(PINECONE_INDEX_NAME)


def clear_index():
    """Clears all vectors from the Pinecone index."""
    try:
        index.delete(delete_all=True)
        print("Cleared the Pinecone index.")
    except NotFoundException:
        print("Pinecone namespace not found, skipping clearing as it's already empty.")
        pass


def upsert_texts(texts: list[str], text_ids: list[str]):
    """Upserts a list of texts and their embeddings into Pinecone."""
    if not texts:
        return

    print(f"Upserting {len(texts)} texts to Pinecone...")
    embeddings = get_embeddings(texts)
    vectors = [
        {"id": text_id, "values": embedding, "metadata": {"text": text}}
        for text, text_id, embedding in zip(texts, text_ids, embeddings)
    ]
    index.upsert(vectors=vectors)
    print("Upsert complete.")


def query_index(query: str, top_k: int = 3):
    """Queries the Pinecone index with a given query."""
    embedding = get_embeddings([query])[0]
    results = index.query(vector=embedding, top_k=top_k, include_metadata=True)
    return [match["metadata"]["text"] for match in results["matches"]]
