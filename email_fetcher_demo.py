import os
from email import message_from_bytes
from email.policy import default

# ----------------------------------------------------
# SYSTEM SETUP CONFIGURATION
# ----------------------------------------------------
MOCK_MAILBOX_DIR = "./mock_mailbox"
OUTPUT_ATTACHMENT_DIR = "./processed_attachments"

# Create directories on execution if they do not exist
os.makedirs(OUTPUT_ATTACHMENT_DIR, exist_ok=True)

def execute_deterministic_pipeline():
    print("=" * 70)
    print("🚀 METAVAL INSTRUMENTATION SYSTEM: INBOX FETCHING STAGE")
    print("=" * 70)
    
    # Structural Verification Check
    if not os.path.exists(MOCK_MAILBOX_DIR) or not os.listdir(MOCK_MAILBOX_DIR):
        print(f"❌ Abort: Please check if directory '{MOCK_MAILBOX_DIR}' contains .eml assets.")
        return

    # Loop through the target workspace folder simulating server queue retrieval
    for file_name in os.listdir(MOCK_MAILBOX_DIR):
        if file_name.endswith(".eml"):
            target_path = os.path.join(MOCK_MAILBOX_DIR, file_name)
            
            with open(target_path, "rb") as raw_file:
                raw_bytes = raw_file.read()
                
                # Parse raw email stream using standard deterministic rules (RFC 5322)
                msg = message_from_bytes(raw_bytes, policy=default)
                
                # 1. Exact Header Mapping
                email_from = msg.get("From")
                email_to = msg.get("To")
                email_subject = msg.get("Subject")
                email_date = msg.get("Date")
                
                print(f"\n📂 [Processing Target File]: {file_name}")
                print(f"   📍 From   : {email_from}")
                print(f"   📍 To     : {email_to}")
                print(f"   📍 Subject: {email_subject}")
                print(f"   📍 Date   : {email_date}")
                print(f"   📍 Engine : 100% Deterministic Parsing [No LLM Overhead Used]")
                
                email_body_text = ""
                extracted_file_assets = []
                
                # 2. Iterate structurally through layout payloads
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition", ""))
                    
                    # Track Text Blocks
                    if content_type == "text/plain" and "attachment" not in content_disposition:
                        charset = part.get_content_charset() or "utf-8"
                        email_body_text = part.get_payload(decode=True).decode(charset)
                        
                    # Track Attachment Blocks
                    elif "attachment" in content_disposition or part.get_filename():
                        attachment_name = part.get_filename()
                        if attachment_name:
                            # Decode Base64 block directly back into operational PDF binary bytes
                            binary_payload = part.get_payload(decode=True)
                            
                            # Write file directly to your system's processing directory
                            destination_file_path = os.path.join(OUTPUT_ATTACHMENT_DIR, attachment_name)
                            with open(destination_file_path, "wb") as output_binary_file:
                                output_binary_file.write(binary_payload)
                            
                            extracted_file_assets.append(attachment_name)
                
                # Format text updates cleanly for terminal preview
                print(f"\n   ✉️  MESSAGE BODY CONTENT:\n   {'-'*45}")
                for line in email_body_text.strip().split('\n'):
                    print(f"      {line}")
                print(f"   {'-'*45}")
                
                if extracted_file_assets:
                    print(f"   📎 STATUS: Successfully Extracted {len(extracted_file_assets)} Attachment(s):")
                    for file in extracted_file_assets:
                        print(f"      ↳ File Saved ➜ {OUTPUT_ATTACHMENT_DIR}/{file}")
                else:
                    print("   📎 STATUS: No File Attachments Detected.")
                    
    print("\n" + "=" * 70)
    print("✅ DEMO INTEGRATION SUCCESSFUL: Data extraction completed natively.")
    print("=" * 70)

if __name__ == "__main__":
    execute_deterministic_pipeline()