import os
import pickle
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever

# Load environment variables
load_dotenv()

def get_hybrid_retriever(db_dir: str = "./db"):
    """
    Builds and returns an EnsembleRetriever combining:
    1. BM25 (Exact Keyword Match) - 50% weight
    2. ChromaDB (Semantic Similarity Search) - 50% weight
    """
    print("⚙️ Initializing Hybrid RAG Engine...")
    
    # Defensive check: Ensure the database exists before trying to load it
    if not os.path.exists(db_dir):
        raise FileNotFoundError(f"Database directory not found at {db_dir}. Did you run document_loader.py?")
    
    try:
        # 1. Initialize Semantic Search (ChromaDB)
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        vectorstore = Chroma(
            persist_directory=db_dir, 
            embedding_function=embeddings
        )
        # Configure to return the top 3 semantic matches
        vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
        
        # 2. Initialize Exact Match Search (BM25)
        docs_path = os.path.join(db_dir, "documents.pkl")
        with open(docs_path, 'rb') as f:
            raw_documents = pickle.load(f)
            
        bm25_retriever = BM25Retriever.from_documents(raw_documents)
        # Configure to return the top 3 keyword matches
        bm25_retriever.k = 3
        
        # 3. Combine them into an Ensemble (The Hybrid Engine)
        ensemble_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, vector_retriever], 
            weights=[0.5, 0.5] # Weigh them equally
        )
        
        return ensemble_retriever
        
    except Exception as e:
        print(f"❌ Error initializing Hybrid Retriever: {e}")
        return None

# --- Local Testing Block ---
if __name__ == "__main__":
    # Point to the database folder
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_location = os.path.join(base_dir, "db")
    
    # Load the engine
    retriever = get_hybrid_retriever(db_dir=db_location)
    
    if retriever:
        print("\n✅ Hybrid Engine Online! Running test queries...\n")
        
        # Test 1: Exact Match (BM25 should win here)
        print("--- Test 1: Exact Verse Lookup ('John 3:16') ---")
        results_1 = retriever.invoke("John 3:16")
        for doc in results_1:
            print(f"📖 [{doc.metadata['citation']}] {doc.page_content}")
            
        print("\n--- Test 2: Thematic Search ('Who is the shepherd?') ---")
        # Test 2: Semantic Search (Chroma should win here)
        results_2 = retriever.invoke("Who is the shepherd?")
        for doc in results_2:
            print(f"📖 [{doc.metadata['citation']}] {doc.page_content}")