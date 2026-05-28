import os
import pandas as pd
import pickle
from dotenv import load_dotenv
from langchain.schema import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# Load environment variables (OPENAI_API_KEY)
load_dotenv()

def ingest_bible_data(csv_path: str, persist_directory: str = "./db"):
    """
    Reads a structured Bible CSV, creates strict metadata for exact citation,
    ingests it into a local ChromaDB (Semantic), and saves a pickle file (BM25).
    """
    print("🚀 Starting Data Ingestion Pipeline...")
    
    # 1. Defensive Check: Does the file exist?
    if not os.path.exists(csv_path):
        print(f"❌ CRITICAL ERROR: Could not find dataset at {csv_path}")
        print("Please ensure you have a bible.csv file in the data/ folder.")
        return None

    try:
        # 2. Load the structured data
        print(f"📂 Loading data from {csv_path}...")
        df = pd.read_csv(csv_path)
        documents = []
        
        # Ensure column names are standard (adjust if your CSV uses different headers)
        # Expected: Book, Chapter, Verse, Text
        
        # 3. Iterate through the database, row by row
        for index, row in df.iterrows():
            verse_text = str(row.get('Text', ''))
            book = str(row.get('Book', ''))
            chapter = str(row.get('Chapter', ''))
            verse = str(row.get('Verse', ''))
            
            # Skip empty rows
            if not verse_text.strip():
                continue
                
            # Create strict metadata for perfect citation (Requirement: Grounding)
            metadata = {
                "book": book,
                "chapter": chapter,
                "verse": verse,
                "citation": f"{book} {chapter}:{verse}"
            }
            
            # Combine into a LangChain Document object
            doc = Document(page_content=verse_text, metadata=metadata)
            documents.append(doc)
            
        print(f"✅ Successfully processed {len(documents)} verses.")
        
        # 4. Save documents to a pickle file for BM25 Keyword Search
        os.makedirs(persist_directory, exist_ok=True)
        docs_path = os.path.join(persist_directory, "documents.pkl")
        with open(docs_path, 'wb') as f:
            pickle.dump(documents, f)
        print(f"💾 Saved raw documents for BM25 search at {docs_path}")
        
        # 5. Initialize the Embedding Model (Converts text to numbers)
        print("🧠 Initializing OpenAI Embeddings (text-embedding-3-small)...")
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY is not set in the .env file.")
            
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        
        # 6. Create and persist the Vector Database (ChromaDB)
        print("⏳ Embedding documents and saving to ChromaDB... (This will take a few minutes)")
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=persist_directory
        )
        
        print(f"🎉 Architecture Layer 3 (Database) successfully built at {persist_directory}!")
        return vectorstore

    except Exception as e:
        print(f"❌ CRITICAL ERROR during ingestion: {e}")
        return None

if __name__ == "__main__":
    # Pointing to the data folder from the src folder
    csv_location = os.path.join(os.path.dirname(__file__), "..", "data", "bible.csv")
    ingest_bible_data(csv_path=csv_location)