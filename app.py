import streamlit as st
from extractors.docx_parser import extract_text_from_docx
from extractors.pdf_parser import extract_text_from_pdf
from extractors.md_parser import extract_text_from_md
from extractors.swagger_extractor import extract_normalized_api_spec
from generator.ai_test_generator_llm import generate_test_cases as generate_test_cases_llm
from generator.ai_test_generator_openai import generate_test_cases as generate_test_cases_openai

st.title("🧪 PRD to Test Case Generator")

uploaded_file = st.file_uploader("📤 Upload your PRD file", type=["docx", "pdf", "md", "txt", "json"])
ai_model = st.selectbox("AI Model", ["LLM", "OpenAI"], index=0)
if ai_model == "OpenAI":
    api_key = st.text_input("🔑 AI API Key", type="password")

if uploaded_file:
    file_type = uploaded_file.name.split(".")[-1].lower()

    if file_type == "docx":
        content = extract_text_from_docx(uploaded_file)
    elif file_type == "pdf":
        content = extract_text_from_pdf(uploaded_file)
    elif file_type == "md":
        content = extract_text_from_md(uploaded_file)
    elif file_type == "txt":
        content = uploaded_file.read().decode("utf-8")
    elif file_type == "json":
        content = extract_normalized_api_spec(uploaded_file)
    else:
        st.error("Unsupported file type.")
        st.stop()

    st.subheader("📄 Extracted PRD Content")
    st.text_area("Content", content, height=200)

    if st.button("🚀 Generate Test Cases"):
        with st.spinner("Generating..."):
            if ai_model == "LLM":
                result = generate_test_cases_llm(content)
            elif ai_model == "OpenAI":
                result = generate_test_cases_openai(api_key, content)
            st.subheader("✅ Test Cases")
            st.text_area("Output", result, height=500)
