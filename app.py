import os
import streamlit as st

from dotenv import load_dotenv

from pdf_utils import extract_pdf_text

from gemini_service import (
    summarize_text,
    extract_key_points,
    generate_qa,
    generate_mcqs,
    answer_question
)

from database import (
    init_db,
    save_analysis,
    get_history,
    delete_history
)

from export_utils import create_notes_pdf


# LOAD ENVIRONMENT VARIABLES

load_dotenv()


# PAGE CONFIGURATION

st.set_page_config(
    page_title="SmartDoc AI",
    page_icon="📘",
    layout="wide"
)


# CUSTOM CSS

st.markdown("""
<style>

.stApp {
    background: #000103;
}

.block-container {
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(
        120deg,
        #172554,
        #2563eb
    );

    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 38px;
}

.hero p {
    color: #dbeafe;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: #4369b5;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}





</style>
""", unsafe_allow_html=True)


# INITIALIZE DATABASE

init_db()


# SESSION STATE

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_name" not in st.session_state:
    st.session_state.document_name = ""

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "results" not in st.session_state:
    st.session_state.results = {}


# API KEY CHECK

def check_api():

    key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key:
        st.error(
            "Gemini API key is missing. "
            "Please configure your .env file."
        )
        return False

    return True


# DOCUMENT CHECK

def check_document():

    if not st.session_state.document_text:
        st.warning(
            "Please upload a PDF or enter some text first."
        )
        return False

    return check_api()


# SIDEBAR

with st.sidebar:

    st.title("📘 SmartDoc AI")

    st.caption("Your AI Study Assistant")

    page = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Summarizer",
            "Key Points",
            "Question & Answer",
            "Ask Your Document",
            "MCQ Generator",
            "History",
            "About"
        ]
    )

    st.divider()

    if st.session_state.document_text:

        st.success("Document Loaded")

        st.caption(
            st.session_state.document_name
        )

    else:

        st.info("No document loaded")


# HEADER

st.markdown("""
<div class="hero">

    <h1>SmartDoc AI 📘</h1>

    <p>
        Transform lengthy documents into
        simple summaries, important points
        and intelligent questions.
    </p>

</div>
""", unsafe_allow_html=True)


# DOCUMENT UPLOAD SECTION

if page in [
    "Dashboard",
    "Summarizer",
    "Key Points",
    "Question & Answer",
    "Ask Your Document",
    "MCQ Generator"
]:

    with st.expander(
        "📂 Upload PDF or Enter Text",
        expanded=not bool(st.session_state.document_text)
    ):

        uploaded_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"]
        )

        if st.button("Process PDF"):

            if uploaded_file is not None:

                try:

                    extracted_text = extract_pdf_text(
                        uploaded_file.getvalue()
                    )

                    if extracted_text:

                        st.session_state.document_text = extracted_text

                        st.session_state.document_name = uploaded_file.name

                        st.session_state.results = {}

                        st.session_state.chat_messages = []

                        st.success("PDF processed successfully!")

                        st.rerun()

                    else:

                        st.error(
                            "No selectable text found in this PDF."
                        )

                except Exception as e:

                    st.error(str(e))

        st.divider()

        manual_text = st.text_area(
            "Or paste your text here",
            height=150,
            placeholder="Paste your document text..."
        )

        if st.button("Load Text"):

            if manual_text.strip():

                st.session_state.document_text = manual_text.strip()

                st.session_state.document_name = "Pasted Text"

                st.session_state.results = {}

                st.session_state.chat_messages = []

                st.success("Text loaded successfully!")

                st.rerun()

            else:

                st.warning("Please enter some text.")


# DOCUMENT INFORMATION

if st.session_state.document_text:

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Document",
        st.session_state.document_name[:20]
    )

    col2.metric(
        "Characters",
        len(st.session_state.document_text)
    )

    col3.metric(
        "Words",
        len(st.session_state.document_text.split())
    )


# DASHBOARD

if page == "Dashboard":

    st.subheader("Welcome to SmartDoc AI")

    st.write(
        "Your intelligent assistant for reading "
        "and understanding lengthy documents."
    )

    col1, col2, col3 = st.columns(3)

    col1.info(
        "📝 **Summarizer**\n\n"
        "Generate summaries of any document."
    )

    col2.info(
        "🎯 **Key Points**\n\n"
        "Extract the most important information."
    )

    col3.info(
        "❓ **Question & Answer**\n\n"
        "Create questions for exam preparation."
    )

    st.subheader("How to use")

    st.markdown("""
    1. Upload a PDF or paste text.
    2. Select a feature from the sidebar.
    3. Generate AI results.
    4. Download your study material.
    """)


# SUMMARIZER

elif page == "Summarizer":

    st.subheader("📝 AI Document Summarizer")

    length = st.selectbox(
        "Select Summary Length",
        ["Short", "Medium", "Detailed"]
    )

    if st.button(
        "Generate Summary",
        type="primary"
    ):

        if check_document():

            with st.spinner("Generating summary..."):

                try:

                    result = summarize_text(
                        st.session_state.document_text,
                        length
                    )

                    st.session_state.results["summary"] = result

                    save_analysis(
                        st.session_state.document_name,
                        "Summary",
                        result
                    )

                except Exception as e:

                    st.error(f"Error: {e}")

    result = st.session_state.results.get("summary")

    if result:

        st.markdown("### Generated Summary")

        st.markdown(result)

        st.download_button(
            "Download Summary PDF",
            create_notes_pdf(
                "SmartDoc AI - Summary",
                result
            ),
            "summary.pdf",
            "application/pdf"
        )


# KEY POINTS

elif page == "Key Points":

    st.subheader("🎯 Key Point Extraction")

    count = st.slider(
        "Number of Key Points",
        5,
        20,
        10
    )

    if st.button(
        "Extract Key Points",
        type="primary"
    ):

        if check_document():

            with st.spinner("Extracting key points..."):

                try:

                    result = extract_key_points(
                        st.session_state.document_text,
                        count
                    )

                    st.session_state.results["points"] = result

                    save_analysis(
                        st.session_state.document_name,
                        "Key Points",
                        result
                    )

                except Exception as e:

                    st.error(str(e))

    result = st.session_state.results.get("points")

    if result:

        st.markdown(result)

        st.download_button(
            "Download Key Points PDF",
            create_notes_pdf(
                "SmartDoc AI - Key Points",
                result
            ),
            "key_points.pdf",
            "application/pdf"
        )


# QUESTION AND ANSWER

elif page == "Question & Answer":

    st.subheader("❓ Question & Answer Generator")

    count = st.slider(
        "Number of Questions",
        5,
        20,
        10
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard", "Mixed"]
    )

    if st.button(
        "Generate Questions",
        type="primary"
    ):

        if check_document():

            with st.spinner("Generating questions..."):

                try:

                    result = generate_qa(
                        st.session_state.document_text,
                        count,
                        difficulty
                    )

                    st.session_state.results["qa"] = result

                    save_analysis(
                        st.session_state.document_name,
                        "Q&A",
                        result
                    )

                except Exception as e:

                    st.error(str(e))

    result = st.session_state.results.get("qa")

    if result:

        st.markdown(result)

        st.download_button(
            "Download Q&A PDF",
            create_notes_pdf(
                "SmartDoc AI - Q&A",
                result
            ),
            "questions_answers.pdf",
            "application/pdf"
        )


# DOCUMENT CHATBOT

elif page == "Ask Your Document":

    st.subheader("💬 Chat With Your PDF")

    st.caption(
        "Ask questions about the uploaded document."
    )

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    question = st.chat_input(
        "Ask a question about your document..."
    )

    if question:

        if check_document():

            st.session_state.chat_messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):

                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Thinking..."):

                    try:

                        answer = answer_question(
                            st.session_state.document_text,
                            question
                        )

                        st.markdown(answer)

                        st.session_state.chat_messages.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(str(e))

    if st.button("Clear Chat"):

        st.session_state.chat_messages = []

        st.rerun()


# MCQ GENERATOR

elif page == "MCQ Generator":

    st.subheader("🧠 AI MCQ Generator")

    count = st.slider(
        "Number of MCQs",
        5,
        20,
        10
    )

    difficulty = st.selectbox(
        "Question Difficulty",
        ["Easy", "Medium", "Hard", "Mixed"]
    )

    if st.button(
        "Generate MCQs",
        type="primary"
    ):

        if check_document():

            with st.spinner("Generating MCQs..."):

                try:

                    result = generate_mcqs(
                        st.session_state.document_text,
                        count,
                        difficulty
                    )

                    st.session_state.results["mcqs"] = result

                    save_analysis(
                        st.session_state.document_name,
                        "MCQs",
                        result
                    )

                except Exception as e:

                    st.error(str(e))

    result = st.session_state.results.get("mcqs")

    if result:

        st.markdown(result)

        st.download_button(
            "Download MCQs PDF",
            create_notes_pdf(
                "SmartDoc AI - MCQs",
                result
            ),
            "mcqs.pdf",
            "application/pdf"
        )


# HISTORY

elif page == "History":

    st.subheader("🕘 Previous Analysis")

    history = get_history()

    if not history:

        st.info("No history available.")

    else:

        for item in history:

            with st.expander(
                f"{item['document_name']} | "
                f"{item['analysis_type']} | "
                f"{item['created_at']}"
            ):

                st.markdown(item["content"])

                st.download_button(
                    "Download PDF",
                    create_notes_pdf(
                        item["analysis_type"],
                        item["content"]
                    ),
                    f"history_{item['id']}.pdf",
                    "application/pdf",
                    key=f"download_{item['id']}"
                )

                if st.button(
                    "Delete",
                    key=f"delete_{item['id']}"
                ):

                    delete_history(item["id"])

                    st.rerun()


# ABOUT

elif page == "About":

    st.subheader("About SmartDoc AI")

    st.write("""
    SmartDoc AI is an AI-powered document
    summarization and question-answering system.

    It uses Google's Gemini API to understand
    lengthy documents and generate useful
    academic study materials.
    """)

    st.markdown("""
    **Technologies Used**

    - Python
    - Streamlit
    - Google Gemini API
    - PyMuPDF
    - SQLite
    - ReportLab
    """)

    st.warning(
        "Always verify AI-generated answers "
        "with the original document."
    )


    


# FOOTER

st.divider()

st.caption(
    "SmartDoc AI | MCA Final Year Project | "
    "Developed using Python and Google Gemini"
)