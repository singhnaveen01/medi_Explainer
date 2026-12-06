"""
src/engine/embedder.py
Embeddings using sentence-transformers 3.4.1 — Python 3.12 compatible
Model: all-MiniLM-L6-v2 — fast, free, no API needed
"""

import streamlit as st
from sentence_transformers import SentenceTransformer
from typing import List

MODEL_NAME = "all-MiniLM-L6-v2"


@st.cache_resource(show_spinner="⏳ Loading embedding model (first time only)...")
def load_model() -> SentenceTransformer:
    """Load once and cache — subsequent calls are instant."""
    return SentenceTransformer(MODEL_NAME)


def embed_single(text: str) -> List[float]:
    """Embed one string → vector."""
    model = load_model()
    return model.encode(text, convert_to_numpy=True).tolist()


def embed_batch(texts: List[str]) -> List[List[float]]:
    """Embed a list of strings → list of vectors."""
    model = load_model()
    return model.encode(
        texts,
        batch_size       = 32,
        show_progress_bar = False,
        convert_to_numpy  = True,
    ).tolist()
