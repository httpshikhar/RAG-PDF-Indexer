import os
from PyPDF2 import PdfReader
from vector_store import upsert_texts, query_index, clear_index
from llm_integrations import get_chat_completion
from database import init_db, is_file_processed, mark_file_as_processed, clear_processed_files

PDF_FILE_PATH = "/home/shikhar/Desktop/RAG Bot/Arogya Sanjeevani Policy - CIN - U10200WB1906GOI001713 1.pdf"

def process_pdf(file_path):
    """Extracts text from a PDF, chunks it, and upserts it to Pinecone in batches."""
    if is_file_processed(file_path):
        print(f"Skipping already processed file: {file_path}")
        return

    print(f"Processing PDF: {file_path}")
    reader = PdfReader(file_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text()

    # Chunk the text
    chunk_size = 1000
    overlap = 200
    chunks = [
        full_text[i : i + chunk_size] for i in range(0, len(full_text), chunk_size - overlap)
    ]

    print(f"Generated {len(chunks)} chunks from the PDF.")

    chunk_ids = [f"{os.path.basename(file_path)}-chunk-{i}" for i, _ in enumerate(chunks)]
    
    print("Passing chunks to upsert_texts...")
    upsert_texts(chunks, chunk_ids)

    mark_file_as_processed(file_path)
    print("PDF processing and indexing complete.")


def main():
    """Main function for the RAG chatbot."""
    print("RAG Chatbot Initialized.")

    init_db()
    
    # Clear database and vector store for a fresh start

    if os.path.exists(PDF_FILE_PATH):
        process_pdf(PDF_FILE_PATH)
    else:
        print(f"Error: PDF file not found at {PDF_FILE_PATH}")
        return

    while True:
        prompt = input("Ask a question, or type 'exit' to quit: ")

        if prompt.lower() == "exit":
            break

        context_list = query_index(prompt)
        context = "\n".join(context_list)
        answer = get_chat_completion(prompt, context)
        print(f"Answer: {answer}")


if __name__ == "__main__":
    main()
