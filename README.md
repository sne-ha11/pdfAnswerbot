# pdfAnswerbot


An advanced, multi-functional AI chatbot built with Streamlit and the Google Gemini API. This application serves as both a conversational assistant and a powerful document analysis tool, capable of extracting text from PDFs and answering specific questions based strictly on the uploaded content.

Built as a comprehensive project for B.Sc. CSIT, this application emphasizes user experience, session state management, and strict enterprise-grade safety guardrails.

##  Key Features

* **Dual-Mode AI Interaction:** Seamlessly switches between normal conversational chatting and strict PDF-document analysis based on user context.
* **Multi-Session History:** A built-in sidebar interface that allows users to create, select, and manage multiple independent chat sessions simultaneously.
* **Empathetic Safety Guardrails:** Custom Python pre-processing intercepts sensitive topics (e.g., self-harm, violence, explicit content) and delivers context-aware, empathetic refusals before querying the LLM.
* **PII Data Protection:** Strict system-level prompt engineering prevents the AI from extracting or summarizing Personally Identifiable Information (PII) like phone numbers or passwords from uploaded documents.
* **Graceful Error Handling:** Built-in fault tolerance that catches `503 Server Unavailable` API spikes and alerts the user without crashing the application.

## Technology Stack

* **Frontend / UI:** [Streamlit](https://streamlit.io/)
* **AI / LLM:** Google GenAI SDK (Gemini 2.5 Flash)
* **Document Processing:** PyPDF
* **Environment Management:** python-dotenv

## Installation & Setup

Follow these steps to run the application locally on your machine.

**1. Clone the repository**
```bash
git clone [https://github.com/sne-ha11/pdfAnswerbot.git](https://github.com/sne-ha11/pdfAnswerbot.git)
cd pdfAnswerbot
