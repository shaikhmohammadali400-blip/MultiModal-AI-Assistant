import streamlit as st
import requests
import json
import os
import base64
from dotenv import load_dotenv
from io import StringIO
import PyPDF2
from streamlit_mic_recorder import mic_recorder




load_dotenv("config.env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    st.error("OPENROUTER_API_KEY not found in config.env")
    st.stop()

API_URL = "https://openrouter.ai/api/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-OpenRouter-Title": "Streamlit Vision App"
}


def ask_text(prompt):

    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(
        API_URL,
        headers=HEADERS,
        data=json.dumps(payload),
        timeout=60
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]



def ask_image_url(question, image_url):

    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {
                        "type": "image_url",
                        "image_url": {"url": image_url}
                    }
                ]
            }
        ]
    }

    response = requests.post(
        API_URL,
        headers=HEADERS,
        data=json.dumps(payload),
        timeout=60
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]


def extract_text_from_pdf(uploaded_file):
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text



st.set_page_config(page_title="OpenRouter AI Assistant", layout="wide")
st.title("🚀 OpenRouter Chat + Vision + Docs + Voice")

tab1, tab2, tab3 = st.tabs(["💬 Text + Voice", "🖼 Image Vision", "📄 Document Chat"])


with tab1:


    st.subheader("Ask Question (Text or Voice)")

    prompt = st.text_area("Enter your question")

    st.write("🎤 Or record your voice:")
    voice = mic_recorder(start_prompt="Start Recording", stop_prompt="Stop Recording")

    if voice:
        st.success("Voice recorded successfully!")
        st.info("Voice recording received (Audio file captured).")

    if st.button("Ask AI"):
        if prompt.strip():
            with st.spinner("Thinking..."):
                ans = ask_text(prompt)
            st.write(ans)



with tab2:

    st.subheader("Image URL Vision")

    image_url = st.text_input(
        "Image URL",
        "https://live.staticflickr.com/3851/14825276609_098cac593d_b.jpg"
    )

    question = st.text_input(
        "Question about image",
        "What is in this image?"
    )

    if image_url:
        st.image(image_url)

    if st.button("Analyze Image"):
        if image_url.strip() and question.strip():
            with st.spinner("Analyzing..."):
                ans = ask_image_url(question, image_url)
            st.write(ans)



with tab3:

    st.subheader("Upload Document (PDF or TXT)")

    uploaded_file = st.file_uploader(
        "Upload file",
        type=["pdf", "txt"]
    )

    if uploaded_file:

        if uploaded_file.type == "application/pdf":
            document_text = extract_text_from_pdf(uploaded_file)
        else:
            stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
            document_text = stringio.read()

        st.success("Document loaded successfully!")

        user_question = st.text_input("Ask question about this document")

        if st.button("Ask from Document"):
            if user_question.strip():

                full_prompt = f"""
                Answer the question based on the document below:

                DOCUMENT:
                {document_text}

                QUESTION:
                {user_question}
                """

                with st.spinner("Analyzing document..."):
                    ans = ask_text(full_prompt)

                st.write(ans)
