import os
import re
import pdfplumber

def clean_extracted_text(text: str) -> str:
    """Removes graphic stream tags but keeps all structural text and punctuation."""
    if not text:
        return ""
    # Strip out placeholder bracket codes like [Image 12]
    text = re.sub(r'\[Image\s+\d+\]', '', text, flags=re.IGNORECASE)
    # Convert multi-horizontal spaces into single spaces
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def ingest_and_process_documents(docs_folder: str) -> list:
    """
    Natively scans your documents folder and extracts the exact, 
    unfiltered plain text page layouts into memory.
    """
    combined_pages_text = []
    
    if not os.path.exists(docs_folder):
        os.makedirs(docs_folder)
        print(f"📁 Created folder: '{docs_folder}'. Place your PDFs there.")
        return []
        
    pdf_files = [f for f in os.listdir(docs_folder) if f.lower().endswith('.pdf')]
    if not pdf_files:
        print(f"📁 The '{docs_folder}' folder is completely empty.")
        return []

    print(f"📁 Ingestion Stage: Natively scanning {len(pdf_files)} PDF file(s)...")
    
    for filename in pdf_files:
        file_path = os.path.join(docs_folder, filename)
        print(f"📖 Reading layout rows from: {filename}...")
        try:
            with pdfplumber.open(file_path) as pdf:
                for idx, page in enumerate(pdf.pages, 1):
                    raw_text = page.extract_text()
                    cleaned_text = clean_extracted_text(raw_text)
                    if cleaned_text:
                        # Append the clean string to our text matrix array
                        combined_pages_text.append(cleaned_text)
        except Exception as e:
            print(f"❌ Failed to extract text from {filename}: {e}")
            
    return combined_pages_text