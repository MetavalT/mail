import os
import json
from ollama import generate

# Import the updated loading module from your OCR helper
from ocr_helper import ingest_and_process_documents

def main():
    docs_folder = "./documents"
    
    # 1. Execute the updated helper script to fetch raw text strings directly
    splits = ingest_and_process_documents(docs_folder)
    
    if not splits:
        print("❌ Ingestion yielded 0 blocks. Check if your PDF is in the folder.")
        return

    # Combine the direct text strings with distinct line breakers
    raw_document_text = "\n\n--- NEXT PAGE ---\n\n".join(splits)
    print(f"🧱 Verification: {len(splits)} total pages captured smoothly into text corpus.")

    # 2. These are the standardized keys you want returned in your final JSON array object
    target_headings = [
        "tag number",
        "line size",
        "line number",
        "service",
        "line id",
        "type of taps"
    ]

    print("\n🤖 Forwarding text context directly to local Qwen 2.5 (7B) engine...")

    # 3. Prompt instructing the model to parse the context case-insensitively
    system_instructions = (
        "You are a basic value extraction model. Your sole job is to match text snippets to the specified list of target fields.\n\n"
        f"STANDARD LOWERCASE OUTPUT FIELDS:\n{json.dumps(target_headings, indent=2)}\n\n"
        "STRICT EXTRACTION RULES:\n"
        "1. CASE & SPELLING INSENSITIVITY: Identify matching data fields regardless of capitalization, layout spacing, or punctuation variations in the documentation text. For example:\n"
        "   - 'tag number' maps semantically to 'TAG NO.', 'Tag Number', 'Tag No', or 'TAG NUMBER'.\n"
        "   - 'line size' maps to 'LINE SIZE', 'Line Size', or 'Pipe Size'.\n"
        "   - 'line number' or 'line id' maps to 'LINE NO.', 'Line I.D.', 'Line ID', 'Pipe Designation', or 'Line Number'.\n"
        "   - 'service' maps to 'SERVICE', 'Service Description', or 'Application'.\n"
        "   - 'type of taps' maps to 'TYPE OF TAPS', 'Type of Tap', 'Tap Type', or 'Taps'.\n\n"
        "2. ROW DETERMINATION RULE: Every single time you detect or encounter a new 'tag number' identifier in the content layout, consider it a brand-new row entry item in your dataset array. Group all relevant fields belonging to that asset inside that single object row.\n\n"
        "3. FORMAT CONSTRAINTS: Return a standard valid parseable JSON array of objects with exactly the lowercase STANDARD LOWERCASE OUTPUT FIELDS as keys: "
        "[{\"tag number\": \"...\", \"line size\": \"...\"}, ...]\n\n"
        "4. MISSING VALUES: If an extraction field heading is missing, not provided, or blank for an item row, set its string value to \"N/A\".\n\n"
        "5. PURE OUTPUT ONLY: Do not write conversational feedback, wrap output in markdown code blocks like ```json, or output notes. Start your output string directly with '[' and end with ']'. Print raw text JSON only."
    )

    user_payload = f"DOCUMENTATION METRICS TO PARSE:\n{raw_document_text}\n\nExecute case-insensitive data extraction into raw JSON now."

    try:
        # 4. Stream payload directly to your running local Qwen container process
        response = generate(
            model='qwen2.5:7b',
            prompt=f"{system_instructions}\n\n{user_payload}",
            options={
                'temperature': 0.0  # Factual precision mode
            }
        )
        
        # 5. Output cleanly to your terminal string stream
        print("\n💡 Local AI Extracted Output (Terminal JSON Stream):")
        print(response['response'].strip())
        print()

    except Exception as e:
        print(f"❌ Local processing connection dropped: {e}")

if __name__ == "__main__":
    main()