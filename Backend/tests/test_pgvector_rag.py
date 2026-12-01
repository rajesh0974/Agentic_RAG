"""Interactive local test for PDF ingestion, pgvector retrieval, and OpenRouter."""
from pathlib import Path

from fastembed import TextEmbedding
from sqlalchemy import text

from app.core.database import SessionLocal, engine
from app.rag.pipeline import (
    EMBEDDING_DIMENSIONS,
    EMBEDDING_MODEL_NAME,
    generate_rag_response,
    ingest_pdf,
    retrieve_chunks,
)

DOCUMENTS_DIR = Path(__file__).resolve().parent / "test_documents"


def main() -> None:
    with engine.connect() as connection:
        database = connection.execute(text("SELECT current_database()")).scalar_one()
        vector_version = connection.execute(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        ).scalar_one_or_none()
    if not vector_version:
        raise RuntimeError("The pgvector extension is not enabled in this database")
    print(f"Database: {database}; pgvector: {vector_version}")

    model = TextEmbedding(model_name=f"sentence-transformers/{EMBEDDING_MODEL_NAME}")
    sample_vector = next(model.embed(["embedding dimension check"]))
    if len(sample_vector) != EMBEDDING_DIMENSIONS:
        raise RuntimeError("The configured embedding model does not produce 384-dimensional vectors")
    print(f"Embedding model: {EMBEDDING_MODEL_NAME} ({EMBEDDING_DIMENSIONS} dimensions)")

    pdf_paths = sorted(DOCUMENTS_DIR.glob("*.pdf"))
    if not pdf_paths:
        raise RuntimeError(f"No PDF files found in {DOCUMENTS_DIR}")
    with SessionLocal() as session:
        for pdf_path in pdf_paths:
            inserted, reused = ingest_pdf(session, pdf_path, model)
            print(f"{pdf_path.name}: {inserted} chunks inserted, {reused} existing chunks reused.")

    print("Ask questions about the indexed PDF documents. Type 'exit' to stop.")
    while True:
        question = input("\nYour question: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Source-Grounded Answers test completed.")
            break
        if not question:
            continue

        try:
            with SessionLocal() as session:
                retrieved = retrieve_chunks(session, question, model, top_k=3)
            print("\n--- DATABASE RETRIEVAL ---")
            for chunk in retrieved:
                print(
                    f"\nSource: {chunk['source']} | Page: {chunk['page']} "
                    f"| Cosine similarity: {chunk['similarity']:.4f}\n{chunk['text']}"
                )
            print("\n--- SOURCE-GROUNDED ANSWER ---")
            response = generate_rag_response(question, retrieved)
            print(response["answer"])
            if response["citations"]:
                print("\nCited sources:")
                for citation in response["citations"]:
                    print(f"- {citation['source']}, page {citation['page']}")
        except Exception as error:
            print(f"RAG request failed ({type(error).__name__}): {error}")


if __name__ == "__main__":
    main()
