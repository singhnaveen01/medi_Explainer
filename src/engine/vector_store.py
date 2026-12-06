"""
src/engine/vector_store.py
ChromaDB 1.0.7 — in-memory, no server needed
NOTE: ChromaDB 1.x has different API than 0.5.x
"""

import re
import chromadb
import streamlit as st
from typing import List, Dict

COLLECTION_NAME = "medical_reports"


@st.cache_resource
def get_chroma_client():
    """In-memory ChromaDB client — works on any cloud platform."""
    return chromadb.EphemeralClient()   # 1.0.x API (replaces chromadb.Client())


def get_or_create_collection():
    client = get_chroma_client()
    try:
        return client.get_collection(name=COLLECTION_NAME)
    except Exception:
        return client.create_collection(
            name     = COLLECTION_NAME,
            metadata = {"hnsw:space": "cosine"},
        )


def store_chunks(
    chunks:     List[str],
    embeddings: List[List[float]],
    filename:   str,
) -> int:
    """Store chunks — clears old data first so re-upload works cleanly."""
    client = get_chroma_client()

    # Delete old collection if exists
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    # Create fresh collection
    collection = client.create_collection(
        name     = COLLECTION_NAME,
        metadata = {"hnsw:space": "cosine"},
    )

    file_id = re.sub(r"[^a-z0-9]", "_", filename.lower())

    collection.upsert(
        ids        = [f"{file_id}_{i}" for i in range(len(chunks))],
        embeddings = embeddings,
        documents  = chunks,
        metadatas  = [
            {"source": filename, "chunk_index": i}
            for i in range(len(chunks))
        ],
    )
    return len(chunks)


def search_similar(
    query_embedding: List[float],
    top_k: int = 5,
) -> List[Dict]:
    """Cosine similarity search — returns top K most relevant chunks."""
    try:
        collection = get_or_create_collection()
    except Exception:
        return []

    count = collection.count()
    if count == 0:
        return []

    top_k   = min(top_k, count)
    results = collection.query(
        query_embeddings = [query_embedding],
        n_results        = top_k,
        include          = ["documents", "metadatas", "distances"],
    )

    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        chunks.append({
            "text":        doc,
            "source":      results["metadatas"][0][i].get("source", "unknown"),
            "chunk_index": results["metadatas"][0][i].get("chunk_index", i),
            "similarity":  round(1 - results["distances"][0][i], 3),
        })
    return chunks
