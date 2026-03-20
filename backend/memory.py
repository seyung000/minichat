import time
import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "chat_history"

_client = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        _collection = _client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
        )
    return _collection


def save(user_text: str, simsimi_text: str, language: str) -> None:
    collection = _get_collection()
    doc_id = str(int(time.time() * 1000))
    document = f"{user_text} {simsimi_text}"
    collection.add(
        documents=[document],
        metadatas=[{
            "user_text": user_text,
            "simsimi_text": simsimi_text,
            "language": language,
            "timestamp": int(time.time()),
        }],
        ids=[doc_id],
    )


def search(query: str, k: int = 5) -> list[dict]:
    """유사한 과거 교환 반환. [{user_text, simsimi_text, timestamp}, ...]"""
    collection = _get_collection()
    count = collection.count()
    if count == 0:
        return []

    k = min(k, count)
    results = collection.query(
        query_texts=[query],
        n_results=k,
        include=["metadatas"],
    )

    metadatas = results["metadatas"][0]
    # 시간순 정렬
    metadatas.sort(key=lambda x: x["timestamp"])
    return metadatas
