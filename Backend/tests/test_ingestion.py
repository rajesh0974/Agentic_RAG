
from pathlib import Path
import os

import numpy as np
from fastembed import TextEmbedding
from dotenv import load_dotenv
from openai import OpenAI
import pymupdf


load_dotenv(Path(__file__).resolve().parents[1] / ".env")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is missing from Backend/.env")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)


# ==========================================
# 1. PDF CONFIGURATION
# ==========================================

PDF_PATH = Path(__file__).resolve().parents[1] / "test_documents" / "B.Tech (R23)-Academic Regulations.pdf"

CHUNK_SIZE = 180


# ==========================================
# 2. EXTRACT PDF TEXT AND CREATE CHUNKS
# ==========================================

def extract_pdf_chunks(pdf_path: Path):
    chunks = []

    with pymupdf.open(pdf_path) as pdf:
        print(f"Total PDF pages: {len(pdf)}")

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if not text:
                print(
                    f"Warning: No selectable text on page "
                    f"{page_number}. OCR may be required."
                )
                continue

            words = text.split()

            for start in range(0, len(words), CHUNK_SIZE):
                chunk_text = " ".join(
                    words[start:start + CHUNK_SIZE]
                )

                chunks.append({
                    "text": chunk_text,
                    "page": page_number,
                    "source": pdf_path.name,
                })

    return chunks


def generate_rag_answer(question: str, retrieved_chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[Source: {chunk['source']}, Page: {chunk['page']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )
    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are Campus-IQ, a college knowledge assistant. "
                    "Answer using only the provided document passages. Cite claims "
                    "using the source filename and page number. If the passages do "
                    "not contain sufficient evidence, say the answer could not be "
                    "verified from the provided document passages. Do not invent "
                    "regulations or citations."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question:\n{question}\n\n"
                    f"Retrieved document passages:\n{context}"
                ),
            },
        ],
    )
    answer = response.choices[0].message.content
    return answer or "The model returned an empty answer."


# ==========================================
# 3. MAIN PROGRAM
# ==========================================

def main():
    print("=" * 55)
    print("       CAMPUS-IQ DOCUMENT INGESTION TEST")
    print("=" * 55)

    # Check whether the PDF exists
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"\nPDF not found: {PDF_PATH.resolve()}\n"
            "Check the folder and filename."
        )

    print(f"\nPDF: {PDF_PATH.name}")

    # Extract text and create chunks
    print("\nStep 1: Extracting PDF text...")

    chunks = extract_pdf_chunks(PDF_PATH)

    if not chunks:
        print(
            "\nNo text was extracted. "
            "This PDF may contain scanned pages requiring OCR."
        )
        return

    print(f"Successfully created {len(chunks)} chunks.")

    # Show a sample chunk
    print("\nSample extracted text:")
    print("-" * 55)
    print(chunks[0]["text"][:500])
    print("-" * 55)

    # Load the embedding model
    print("\nStep 2: Loading embedding model...")

    model = TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")

    # Generate embeddings for every document chunk
    print("\nStep 3: Generating document embeddings...")

    document_embeddings = np.asarray(
        list(model.embed([chunk["text"] for chunk in chunks]))
    )
    document_embeddings /= np.linalg.norm(document_embeddings, axis=1, keepdims=True)

    print("Embeddings generated successfully!")
    print(f"Total vectors: {len(chunks)}")
    print(f"Vector dimensions: {document_embeddings.shape[1]}")

    # Search interactively
    print("\nStep 4: Semantic search is ready!")
    print("Ask questions about the R23 regulations.")
    print("Type 'exit' to stop.")

    while True:
        question = input("\nYour question: ").strip()

        if question.lower() == "exit":
            print("\nCampus-IQ test completed.")
            break

        if not question:
            print("Please enter a question.")
            continue

        # Convert the question into an embedding
        question_embedding = next(model.embed([question]))
        question_embedding = question_embedding / np.linalg.norm(question_embedding)

        # Compare the question against all document chunks
        scores = document_embeddings @ question_embedding

        # Retrieve the three most similar chunks
        top_k = min(3, len(chunks))
        top_indices = np.argsort(scores)[-top_k:][::-1]

        print("\n--- MOST RELEVANT PASSAGES ---")

        retrieved_chunks = []
        for rank, index in enumerate(top_indices, start=1):
            result = chunks[index]
            score = scores[index]
            retrieved_chunks.append(result)

            print(f"\nResult {rank}")
            print(f"Source: {result['source']}")
            print(f"Page: {result['page']}")
            print(f"Similarity score: {score:.4f}")
            print("-" * 55)
            print(result["text"])
            print("-" * 55)

        print("\n--- CAMPUS-IQ RAG ANSWER ---")
        try:
            print(generate_rag_answer(question, retrieved_chunks))
        except Exception as error:
            print(f"RAG generation failed: {error}")


# ==========================================
# 4. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
