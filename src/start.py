import os
import urllib.request
import json
import csv

def create_project_structure():
    print("🚀 Bootstrapping Christian AI Assistant Project...")
    
    # 1. Create Directories
    directories = ['data', 'src', 'db']
    for doc in directories:
        os.makedirs(doc, exist_ok=True)
        print(f"📁 Created folder: {doc}/")

    # 2. Create requirements.txt
    requirements = """langchain==0.1.16
langchain-openai==0.1.3
langchain-community==0.0.34
chromadb==0.4.24
streamlit==1.33.0
pandas==2.2.2
python-dotenv==1.0.1
rank_bm25==0.2.2"""
    
    with open('requirements.txt', 'w') as f:
        f.write(requirements)
    print("📄 Created requirements.txt")

    # 3. Create .env template
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write('OPENAI_API_KEY="paste_your_api_key_here"\n')
        print("🔒 Created .env file (Please add your API key here later)")

    # 4. Download and Format Bible Dataset
    print("🌐 Fetching Bible Dataset from public repository...")
    url = "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/en_web.json"
    csv_path = os.path.join('data', 'bible.csv')
    
    try:
        # Download JSON
        response = urllib.request.urlopen(url)
        bible_data = json.loads(response.read())
        
        # Write to CSV in our exact required format
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Book', 'Chapter', 'Verse', 'Text']) # Headers
            
            # The JSON structure is an array of books, each with chapters, each with verses
            for book in bible_data:
                book_name = book['name']
                for chapter_idx, chapter in enumerate(book['chapters'], 1):
                    for verse_idx, verse_text in enumerate(chapter, 1):
                        writer.writerow([book_name, chapter_idx, verse_idx, verse_text])
                        
        print(f"✅ Successfully downloaded and formatted Bible data to {csv_path}")
        
    except Exception as e:
        print(f"❌ Failed to download dataset: {e}")

    print("\n🎉 Bootstrap Complete! Next Steps:")
    print("1. Open the .env file and paste your real OpenAI API Key.")
    print("2. Open your terminal and run: python -m venv venv")
    print("3. Activate your venv and run: pip install -r requirements.txt")

if __name__ == "__main__":
    create_project_structure()