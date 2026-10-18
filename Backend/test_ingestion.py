
from pathlib import Path

import pymupdf
from sentence_transformers import SentenceTransformer, util


# ==========================================
# 1. PDF CONFIGURATION
# ==========================================

PDF_PATH = Path(
    "test_documents/B.Tech (R23)-Academic Regulations.pdf"
)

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

    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Generate embeddings for every document chunk
    print("\nStep 3: Generating document embeddings...")

    document_embeddings = model.encode(
        [chunk["text"] for chunk in chunks],
        convert_to_tensor=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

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
        question_embedding = model.encode(
            question,
            convert_to_tensor=True,
            normalize_embeddings=True,
        )

        # Compare the question against all document chunks
        scores = util.cos_sim(
            question_embedding,
            document_embeddings,
        )[0]

        # Retrieve the three most similar chunks
        top_k = min(3, len(chunks))
        results = scores.topk(top_k)

        print("\n--- MOST RELEVANT PASSAGES ---")

        for rank, (score, index) in enumerate(
            zip(
                results.values.tolist(),
                results.indices.tolist(),
            ),
            start=1,
        ):
            result = chunks[index]

            print(f"\nResult {rank}")
            print(f"Source: {result['source']}")
            print(f"Page: {result['page']}")
            print(f"Similarity score: {score:.4f}")
            print("-" * 55)
            print(result["text"])
            print("-" * 55)


# ==========================================
# 4. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
