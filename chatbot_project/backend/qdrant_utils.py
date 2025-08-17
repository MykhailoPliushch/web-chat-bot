from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
import uuid

client = QdrantClient(":memory:")  # временное хранилище

COLLECTION_NAME = "chatbot_vectors"

client.recreate_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
)

def insert_vectors(vectors, texts, source="unknown"):
    points = [
        PointStruct(id=str(uuid.uuid4()), vector=vec, payload={"text": text, "source": source})
        for vec, text in zip(vectors, texts)
    ]
    client.upsert(collection_name=COLLECTION_NAME, points=points)

def search_similar_vectors(query_vector, top_k=3):
    search_result = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k
    )
    return [{"text": hit.payload["text"], "score": hit.score} for hit in search_result]