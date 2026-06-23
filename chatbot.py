import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
from pypdf import PdfReader

# --- LOAD ENVIRONMENT VARIABLES ---
# This line reaches out, finds your .env file, and loads it into the system
load_dotenv()

# Now we securely grab the key without ever typing it in this file
API_KEY = os.getenv("Gemini_API_key")

# Initialize the Gemini client using the secure key
client = genai.Client(api_key=API_KEY)

st.set_page_config(page_title="AI Chat & PDF Assistant", page_icon="🤖", layout="wide")

# --- 1. GUARDRAILS FUNCTION ---
def passes_guardrails(text):
    """Checks user input for sensitive or harmful keywords."""
    sensitive_keywords = ["suicide", "kill", "murder", "bomb", "assault"] 
    text_lower = text.lower()
    for word in sensitive_keywords:
        if word in text_lower:
            return False 
    return True 

# --- 2. SIDEBAR (History & File Upload) ---
with st.sidebar:
    st.title("📄 PDF Settings")
    
    # Store PDF text in session state
    if "pdf_text" not in st.session_state:
        st.session_state.pdf_text = ""

    uploaded_file = st.file_uploader("Upload PDF (Optional)", type=["pdf"])

    if uploaded_file:
        if st.button("Process PDF"):
            with st.spinner("Reading PDF..."):
                reader = PdfReader(uploaded_file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                st.session_state.pdf_text = text
            st.success("PDF processed successfully!")
            
    st.divider()
    
    # Clear chat history button
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- 3. CHAT HISTORY UI ---
st.title("💬 Chatbot Assistant")

# Initialize chat history list in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display all previous chat messages so the user can scroll up
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 4. CHAT INPUT & PROCESSING ---
if prompt := st.chat_input("Ask about the PDF or just say Hi!"):
    
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Check Guardrails
    if not passes_guardrails(prompt):
        refusal_message = "I cannot fulfill this request as it violates safety guidelines."
        with st.chat_message("assistant"):
            st.markdown(refusal_message)
        st.session_state.messages.append({"role": "assistant", "content": refusal_message})
        st.stop() 

    # Dynamic Prompting (Handles both PDF and Normal Chat)
    if st.session_state.pdf_text:
        system_instructions = f"""
        You are a helpful AI assistant. 
        A PDF document has been uploaded. Its content is below.
        If the user asks a question about the document, answer ONLY using the PDF text.
        If the user says a general greeting (like "Hi") or asks something conversational, respond normally and politely.
        
        PDF CONTENT:
        {st.session_state.pdf_text}
        
        USER MESSAGE:
        {prompt}
        """
    else:
        system_instructions = f"""
        You are a friendly AI assistant. 
        No PDF has been uploaded yet, so just chat with the user normally based on their message.
        
        USER MESSAGE:
        {prompt}
        """

    # Generate AI Response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=system_instructions
            )
            st.markdown(response.text)
            
    # Save assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": response.text})