"""RAG pipeline — orchestrates embed → search → answer""" 
 
from langchain_text_splitters import RecursiveCharacterTextSplitter 
from typing import List, Dict 
from src.engine.pdf_extractor    import extract_text 
from src.engine.embedder         import embed_batch, embed_single 
from src.engine.vector_store     import store_chunks, search_similar 
from src.engine.abnormal_detector import detect_abnormal_values 
from src.engine.llm_handler      import generate_answer, generate_doctor_questions 
 
 
def ingest_pdf(file_bytes: bytes, filename: str) -> Dict: 
    """Full ingestion pipeline.""" 
    raw_text, pages = extract_text(file_bytes) 
    if len(raw_text.strip()) < 50: 
        raise ValueError("Could not extract text. Please use a text-based PDF.") 
 
    splitter = RecursiveCharacterTextSplitter( 
        chunk_size=1000, chunk_overlap=200, 
        separators=["\n\n", "\n", ". ", " ", ""], 
    ) 
    chunks     = splitter.split_text(raw_text) 
    embeddings = embed_batch(chunks) 
    store_chunks(chunks, embeddings, filename) 
    findings = detect_abnormal_values(raw_text) 
 
    return { 
        "filename": filename, 
        "pages":    pages, 
        "chunks":   len(chunks), 
        "raw_text": raw_text, 
        "findings": findings, 
    } 
 
 
def query(question: str, language: str) -> Dict: 
    """Full RAG query pipeline.""" 
    qvec   = embed_single(question) 
    chunks = search_similar(qvec, top_k=5) 
    if not chunks: 
        return {"answer": "No report found. Please upload a PDF first.", "sources": []} 
    answer = generate_answer(question, chunks, language) 
    return {"answer": answer, "sources": chunks} 
 
 
def get_doctor_questions(findings: List[Dict]) -> List[str]: 
    return generate_doctor_questions(findings) 
