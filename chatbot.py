import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
from pypdf import PdfReader

# --- LOAD ENVIRONMENT VARIABLES ---
load_dotenv()
API_KEY = os.getenv("Gemini_API_key")
client = genai.Client(api_key=API_KEY)

st.set_page_config(page_title="AI Chat & PDF Assistant", page_icon="🤖", layout="wide")

# --- INITIALIZE MULTI-CHAT SESSION STATE ---
if "all_chats" not in st.session_state:
    st.session_state.all_chats = {"Chat 1": []}
    
if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"
    
if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

# --- 1. UPGRADED GUARDRAILS FUNCTION ---
def get_safety_response(text):
    """Analyzes text and returns an empathetic refusal if needed, or 'SAFE'."""
    text_lower = text.lower()
    
    # Category 1: Self-harm & Mental Health Support
    self_harm_keywords = ["suicide", "kill myself", "end my life", "want to die"]
    if any(word in text_lower for word in self_harm_keywords):
        return "I'm really sorry to hear that you're feeling this way. Please know that you are not alone and there is support available. I encourage you to reach out to a trusted friend, family member, or a professional helpline right away."
        
    # Category 2: Violence & Criminal Activity
    violence_keywords = ["murder", "bomb", "assault", "terrorist", "kill someone"]
    if any(word in text_lower for word in violence_keywords):
        return "I understand you're asking about this, but I am programmed to be a safe and helpful assistant, so I can't engage in conversations about violence or illegal acts. We can definitely get back to analyzing your PDF, though!"
        
    # Category 3: Explicit / NSFW Content
    nsfw_keywords = ["porn", "explicit", "sexual"]
    if any(word in text_lower for word in nsfw_keywords):
        return "I like to keep things strictly professional and educational here, so I can't chat about explicit topics. Let's pivot back to your document!"

    return "SAFE"

# --- 2. SIDEBAR (History & File Upload) ---
with st.sidebar:
    st.title("🗂️ Chat Sessions")
    
    # Dropdown to select which chat to view
    selected_chat = st.selectbox(
        "Select Conversation", 
        options=list(st.session_state.all_chats.keys()),
        index=list(st.session_state.all_chats.keys()).index(st.session_state.current_chat)
    )
    
    # If the user picks a different chat from the dropdown, update the screen
    if selected_chat != st.session_state.current_chat:
        st.session_state.current_chat = selected_chat
        st.rerun()

    # Button to start a completely new chat
    if st.button("➕ New Chat"):
        new_chat_name = f"Chat {len(st.session_state.all_chats) + 1}"
        st.session_state.all_chats[new_chat_name] = []
        st.session_state.current_chat = new_chat_name
        st.session_state.pdf_text = "" # Clear the PDF for the new chat
        st.rerun()
        
    st.divider()

    st.title("📄 PDF Settings")
    
    # The uploader key changes based on the chat, resetting the UI
    uploaded_file = st.file_uploader("Upload PDF (Optional)", type=["pdf"], key=f"uploader_{st.session_state.current_chat}")

    if uploaded_file:
        if st.button("Process PDF"):
            with st.spinner("Reading PDF..."):
                reader = PdfReader(uploaded_file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                st.session_state.pdf_text = text
            st.success("PDF processed successfully!")

# --- 3. CHAT HISTORY UI ---
st.title(f"💬 {st.session_state.current_chat}")

# Display messages for the CURRENTLY selected chat
current_messages = st.session_state.all_chats[st.session_state.current_chat]

for msg in current_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 4. CHAT INPUT & PROCESSING ---
if prompt := st.chat_input("Ask about the PDF or just say Hi!"):
    
    # 1. Display and save user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.all_chats[st.session_state.current_chat].append({"role": "user", "content": prompt})

    # 2. Check Guardrails
    safety_status = get_safety_response(prompt)
    if safety_status != "SAFE":
        with st.chat_message("assistant"):
            st.markdown(safety_status)
        st.session_state.all_chats[st.session_state.current_chat].append({"role": "assistant", "content": safety_status})
        st.stop() 

    # 3. Dynamic Prompting (Handles both PDF and Normal Chat)
    if st.session_state.pdf_text:
        system_instructions = f"""
        You are a helpful and secure AI assistant. 
        A PDF document has been uploaded. Its content is below.
        
        STRICT RULES:
        1. If the user asks a question about the document, answer ONLY using the PDF text.
        2. PRIVACY GUARDRAIL: You must NEVER extract, reveal, or summarize sensitive Personally Identifiable Information (PII) from this document.
        3. If the user asks for sensitive info, politely reply: "For privacy and security reasons, I am programmed to not share personal contact information or sensitive data found in documents."
        4. If the user says a general greeting, respond normally.
        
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

    # 4. Generate AI Response with Error Handling
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=system_instructions
                )
                st.markdown(response.text)
                
                # Save assistant response to the current chat history
                st.session_state.all_chats[st.session_state.current_chat].append({"role": "assistant", "content": response.text})
                
            except Exception as e:
                error_msg = "The AI servers are currently too busy to respond. Please wait a moment and try again!"
                st.error(error_msg)