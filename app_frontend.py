import os
from email import message_from_bytes
from email.policy import default
import streamlit as st

# ----------------------------------------------------
# DIRECTORY CONFIGURATIONS
# ----------------------------------------------------
MOCK_MAILBOX_DIR = "./mock_mailbox"
OUTPUT_ATTACHMENT_DIR = "./processed_attachments"

os.makedirs(OUTPUT_ATTACHMENT_DIR, exist_ok=True)

# Set up browser page title and aesthetic layout options
st.set_page_config(page_title="METAVAL Ingestion Pipeline", page_icon="📥", layout="wide")

# Helper function to parse all .eml files deterministically
def load_mock_emails():
    emails = []
    if not os.path.exists(MOCK_MAILBOX_DIR) or not os.listdir(MOCK_MAILBOX_DIR):
        return emails
        
    for file_name in os.listdir(MOCK_MAILBOX_DIR):
        if file_name.endswith(".eml"):
            file_path = os.path.join(MOCK_MAILBOX_DIR, file_name)
            with open(file_path, "rb") as f:
                msg = message_from_bytes(f.read(), policy=default)
                
                # Metadata isolation
                email_data = {
                    "file_name": file_name,
                    "from": msg.get("From", "Unknown"),
                    "to": msg.get("To", "Unknown"),
                    "subject": msg.get("Subject", "No Subject"),
                    "date": msg.get("Date", "Unknown"),
                    "body": "",
                    "attachments": []
                }
                
                # Parse structure
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition", ""))
                    
                    if content_type == "text/plain" and "attachment" not in content_disposition:
                        charset = part.get_content_charset() or "utf-8"
                        email_data["body"] = part.get_payload(decode=True).decode(charset)
                    elif "attachment" in content_disposition or part.get_filename():
                        attachment_name = part.get_filename()
                        if attachment_name:
                            # Keep raw payload data reference for extraction later
                            email_data["attachments"].append({
                                "name": attachment_name,
                                "payload": part.get_payload(decode=True)
                            })
                emails.append(email_data)
    return emails

# ----------------------------------------------------
# STREAMLIT UI LAYOUT
# ----------------------------------------------------
st.title("📥 METAVAL Automation System")
st.subheader("Deterministic Engineering Email & Data Ingestion Pipeline")
st.markdown("---")

# Load email data state
mock_emails = load_mock_emails()

if not mock_emails:
    st.error(f"❌ No mock email documents found in `{MOCK_MAILBOX_DIR}/`. Please add a valid `.eml` file.")
else:
    # Sidebar: Inbox Simulation Pane
    st.sidebar.header("📁 Mock Mailbox Inbox Server")
    st.sidebar.info("💡 Simulating unread engineering vendor submittals.")
    
    # Render option radio matching subject names to select specific item
    email_options = [f"📧 {em['subject'][:35]}..." for em in mock_emails]
    selected_index = st.sidebar.radio("Select an email to fetch:", range(len(email_options)), format_func=lambda x: email_options[x])
    
    current_email = mock_emails[selected_index]
    
    # Main Pane: Displaying Email Pipeline Workflow
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### ✉️ Live Simulated Email Content View")
        
        # Displaying header fields in a clean structured panel block
        st.write(f"**From:** `{current_email['from']}`")
        st.write(f"**To:** `{current_email['to']}`")
        st.write(f"**Date:** *{current_email['date']}*")
        st.write(f"**Subject:** `{current_email['subject']}`")
        
        st.markdown("**Message Body Content:**")
        st.text_area(label="", value=current_email['body'], height=200, disabled=True)

    with col2:
        st.markdown("### ⚙️ Deterministic Pipeline Status")
        st.success("🔒 Execution Safe: No AI/LLM Token Costs Used.")
        
        st.markdown("#### 📎 Detected Attachment Files:")
        if current_email["attachments"]:
            for attachment in current_email["attachments"]:
                st.code(f"📄 {attachment['name']}", language="text")
                
                # Button implementation to fire file saving logic locally
                if st.button(f"Process & Extract: {attachment['name']}"):
                    save_path = os.path.join(OUTPUT_ATTACHMENT_DIR, attachment["name"])
                    with open(save_path, "wb") as out_file:
                        out_file.write(attachment["payload"])
                    st.toast(f"✅ Extracted and saved to {OUTPUT_ATTACHMENT_DIR}/", icon="💾")
                    st.success(f"File dumped into processing queue directory successfully.")
        else:
            st.warning("No file attachments discovered inside this message payload structure.")
            
    st.markdown("---")
    st.caption("✨ Metaval Instrumentation Automation Mock Pipeline Prototype — Developed exclusively via standard Python byte-parsing specifications.")