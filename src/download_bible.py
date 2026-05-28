import os
import json
import csv
import urllib.request

def main():
    print("📥 Starting Full Bible Dataset Downloader...")
    
    # 1. Path Resolution: Safely locate the root 'data' folder
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(current_dir) == "src":
        root_dir = os.path.dirname(current_dir)
    else:
        root_dir = current_dir
        
    data_dir = os.path.join(root_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    csv_filepath = os.path.join(data_dir, "bible.csv")
    
    # 2. Public domain JSON source (Thiago Bodruk - English KJV)
    url = "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/en_kjv.json"
    
    try:
        print("🌐 Connecting to open-source repository...")
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)
        
        with urllib.request.urlopen(req) as response:
            print("💾 Downloading dataset payload (approx. 1.8MB)...")
            # FIX: Use 'utf-8-sig' to ignore the Byte Order Mark (BOM)
            raw_data = response.read().decode('utf-8-sig')
            bible_json = json.loads(raw_data)
            
        print("⚙️ Processing books, chapters, and verses...")
        
        # 3. Parse JSON and write cleanly to CSV
        with open(csv_filepath, mode='w', newline='', encoding='utf-8') as csv_file:
            writer = csv.writer(csv_file)
            # Write standard CSV Headers
            writer.writerow(["Book", "Chapter", "Verse", "Text"])
            
            total_verses = 0
            for book in bible_json:
                book_name = book["name"]
                
                for chapter_idx, chapter in enumerate(book["chapters"]):
                    chapter_num = chapter_idx + 1
                    
                    for verse_idx, verse_text in enumerate(chapter):
                        verse_num = verse_idx + 1
                        
                        # Write structured row
                        writer.writerow([book_name, chapter_num, verse_num, verse_text.strip()])
                        total_verses += 1
            
        print(f"✅ SUCCESS! Created dataset with {total_verses:,} verses at: {csv_filepath}")
        print("\n🚀 Next Steps:")
        print("1. Run: python src/data_ingestion_pipeline.py  (to embed the entire Bible)")
        print("2. Run: python -m streamlit run src/app.py       (to chat with the full Bible)")
        
    except Exception as e:
        print(f"❌ Failed to download dataset. Error: {str(e)}")
        print("Please check your internet connection and try again.")

if __name__ == "__main__":
    main()