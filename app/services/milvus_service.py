import os

from dotenv import load_dotenv
from pymilvus import (
    Collection,
    CollectionSchema,
    DataType,
    FieldSchema,
    connections,
    utility,
)

load_dotenv()

MILVUS_HOST = os.getenv("MILVUS_HOST", "localhost")
MILVUS_PORT = os.getenv("MILVUS_PORT", "19530")
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "study_memory")

# 默认 1024，对应 text-embedding-v3；v4 也是 1024
EMBEDDING_DIM = 1024

_connected = False


def _connect():
    global _connected
    if not _connected:
        connections.connect(host=MILVUS_HOST, port=MILVUS_PORT)
        _connected = True


def _ensure_collection():
    _connect()
    if utility.has_collection(MILVUS_COLLECTION):
        return Collection(MILVUS_COLLECTION)

    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM),
    ]
    schema = CollectionSchema(fields, description="StudyMemoryAgent 记忆库")
    collection = Collection(MILVUS_COLLECTION, schema)

    index_params = {
        "metric_type": "IP",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 128},
    }
    collection.create_index("embedding", index_params)

    return collection


def store_embedding(text: str, embedding: list[float]) -> int:
    collection = _ensure_collection()
    collection.load()
    result = collection.insert([{"text": text, "embedding": embedding}])
    collection.flush()
    return result.primary_keys[0]


def search_similar_text(query_vector: list[float], top_k: int = 3) -> list[str]:
    return [record["text"] for record in search_similar_records(query_vector, top_k)]


def search_similar_records(query_vector: list[float], top_k: int = 3) -> list[dict]:
    collection = _ensure_collection()
    collection.load()

    search_params = {"metric_type": "IP", "params": {"nprobe": 16}}
    results = collection.search(
        data=[query_vector],
        anns_field="embedding",
        param=search_params,
        limit=top_k,
        output_fields=["text"],
    )

    records = []
    for hit in results[0]:
        records.append(
            {
                "text": hit.entity.get("text"),
                "score": float(hit.score),
            }
        )
    return records
