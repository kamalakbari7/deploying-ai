"""
Script to embed baby nutrition documents into ChromaDB for semantic search.
This should be run once to set up the vector database.
"""
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(".secrets")

# Initialize ChromaDB with file persistence
CHROMA_PATH = "05_src/assignment_chat/data/chroma_db"
client = chromadb.PersistentClient(path=CHROMA_PATH)

# Set up OpenAI embedding function
embedding_function = OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)

# Create or get collection
try:
    collection = client.get_collection(
        name="baby_nutrition_docs",
        embedding_function=embedding_function
    )
    print("Collection already exists. Deleting and recreating...")
    client.delete_collection(name="baby_nutrition_docs")
except:
    print("Creating new collection...")

collection = client.create_collection(
    name="baby_nutrition_docs",
    embedding_function=embedding_function,
    metadata={"description": "Baby nutrition documents for semantic search"}
)

# Text splitter for chunking documents
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len,
)

def process_pdf(pdf_path: str, source_name: str):
    """Process a PDF file and add to ChromaDB"""
    print(f"Processing: {pdf_path}")
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()
    
    # Split into chunks
    chunks = text_splitter.split_documents(pages)
    
    # Prepare data for ChromaDB
    documents = []
    metadatas = []
    ids = []
    
    for i, chunk in enumerate(chunks):
        documents.append(chunk.page_content)
        metadatas.append({
            "source": source_name,
            "page": chunk.metadata.get("page", 0),
            "chunk": i
        })
        ids.append(f"{source_name}_{i}")
    
    # Add to collection
    if documents:
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"  Added {len(documents)} chunks from {source_name}")

def process_markdown(md_path: str, source_name: str):
    """Process a markdown file and add to ChromaDB"""
    print(f"Processing: {md_path}")
    
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into chunks
    chunks = text_splitter.split_text(content)
    
    # Prepare data for ChromaDB
    documents = []
    metadatas = []
    ids = []
    
    for i, chunk in enumerate(chunks):
        documents.append(chunk)
        metadatas.append({
            "source": source_name,
            "chunk": i
        })
        ids.append(f"{source_name}_{i}")
    
    # Add to collection
    if documents:
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"  Added {len(documents)} chunks from {source_name}")

# Process all PDF documents
pdf_dir = "documents/documents_assignment_2"
pdf_files = {
    "baby_foods.pdf": "Baby Foods Guide",
    "Feeding_Baby_Solids.pdf": "Feeding Baby Solids",
    "First_Solid_Foods_Cookbook.pdf": "First Solid Foods Cookbook",
    "Pediatric_Nutrition_Guidelines.pdf": "Pediatric Nutrition Guidelines",
    "Quick_Reference_Book_English.pdf": "Quick Reference Book"
}

for pdf_file, source_name in pdf_files.items():
    pdf_path = os.path.join(pdf_dir, pdf_file)
    if os.path.exists(pdf_path):
        process_pdf(pdf_path, source_name)
    else:
        print(f"Warning: {pdf_path} not found")

# Process Canada Health markdown
canada_health_path = "assignment_chat/data/canada_health_main.md"
if os.path.exists(canada_health_path):
    process_markdown(canada_health_path, "Canada Health Guidelines")
else:
    print(f"Warning: {canada_health_path} not found")

print(f"\nEmbedding complete! Total documents in collection: {collection.count()}")
print(f"Collection saved to: {CHROMA_PATH}")
