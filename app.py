import streamlit as st
import fitz

# Page Configuration
st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide"
)

# Session State Initialization
if "full_text" not in st.session_state:
    st.session_state.full_text = ""

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "extracted_pages" not in st.session_state:
    st.session_state.extracted_pages = []

if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

# Application Title
st.title("📚 AI StudyMate")
st.subheader("Document Q&A and Learning Companion")

st.write(
    "Upload your study materials and learn smarter "
    "with AI-powered learning support."
)

st.divider()

# Sidebar PDF Upload
with st.sidebar:
    st.header("📄 Upload Study Material")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    process_button = st.button("Process Document")

    if uploaded_file is not None:
        st.success(f"Uploaded: {uploaded_file.name}")
    else:
        st.info("Please upload a PDF.")

# Text Chunking Function
def create_chunks(text, chunk_size=500):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks

# PDF Processing
if uploaded_file is not None and process_button:

    try:
        pdf_data = uploaded_file.getvalue()
        pdf_document = fitz.open(
            stream=pdf_data,
            filetype="pdf"
        )

        extracted_pages = []

        for page_number, page in enumerate(
            pdf_document, start=1
        ):
            page_text = page.get_text()

            extracted_pages.append({
                "page": page_number,
                "text": page_text
            })

        full_text = "\n".join(
            item["text"] for item in extracted_pages
        )

        chunks = create_chunks(full_text)

        st.session_state.full_text = full_text
        st.session_state.chunks = chunks
        st.session_state.extracted_pages = extracted_pages
        st.session_state.quiz_data = None

        pdf_document.close()

        st.success("Document processed successfully!")

    except Exception as error:
        st.error(f"Error processing PDF: {error}")

# Load Processed Data
full_text = st.session_state.full_text
chunks = st.session_state.chunks
extracted_pages = st.session_state.extracted_pages

# Document Processing Results
if full_text.strip():

    st.header("🔍 Document Processing Results")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Pages", len(extracted_pages))
    col2.metric("Total Words", len(full_text.split()))
    col3.metric("Total Chunks", len(chunks))

    with st.expander("View Extracted Document Text"):
        for item in extracted_pages:
            st.write(f"Page {item['page']}")
            st.write(item["text"])

# Learning Dashboard
st.divider()
st.header("🎓 AI StudyMate Learning Dashboard")

if full_text.strip():

    chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs([
        "💬 Chat Q&A",
        "📖 Summary",
        "📝 Quiz",
        "📊 Progress"
    ])

    # Chat Q&A Tab
    with chat_tab:

        st.subheader("Ask Questions from Your PDF")

        question = st.text_input(
            "Enter your question",
            key="document_question"
        )

        if st.button("Get Answer"):

            if question.strip():

                try:
                    from qa_engine import QuestionAnswerEngine

                    engine = QuestionAnswerEngine()

                    answer = engine.generate_answer(
                        question,
                        chunks[:5]
                    )

                    st.markdown("### Answer")
                    st.write(answer)

                    st.markdown("### 📄 Source Page Number")

                    source_pages = [
                        item["page"]
                        for item in extracted_pages
                        if any(
                            word.lower() in item["text"].lower()
                            for word in question.split()
                        )
                    ]

                    if source_pages:
                        st.info(
                            f"Possible source pages: "
                            f"{', '.join(map(str, source_pages))}"
                        )
                    else:
                        st.info(
                            "Source page could not be identified."
                        )

                except Exception as error:
                    st.error(f"Q&A Error: {error}")

            else:
                st.warning("Please enter a question.")

    # Summary Tab
    with summary_tab:

        st.subheader("📖 AI Study Summary")

        if st.button("Generate Summary"):

            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()

                summary = engine.generate_summary(full_text)

                st.markdown("### Your Study Summary")
                st.write(summary)

            except Exception as error:
                st.error(f"Summary Error: {error}")

    # Quiz Tab
    with quiz_tab:

        st.subheader("📝 AI Quiz Generator")

        if st.button("Generate Quiz"):

            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()

                st.session_state.quiz_data = (
                    engine.generate_quiz(full_text)
                )

            except Exception as error:
                st.error(f"Quiz Error: {error}")

        if st.session_state.quiz_data:

            for i, item in enumerate(
                st.session_state.quiz_data
            ):

                st.write(
                    f"**Q{i+1}. {item['question']}**"
                )

                st.radio(
                    "Choose your answer",
                    options=list(item["options"].keys()),
                    format_func=lambda key, opts=item["options"]: (
                        f"{key}) {opts[key]}"
                    ),
                    key=f"week3_quiz_{i}"
                )

            if st.button("Submit Quiz"):

                score = 0

                for i, item in enumerate(
                    st.session_state.quiz_data
                ):

                    selected = st.session_state.get(
                        f"week3_quiz_{i}"
                    )

                    if selected == item["answer"]:
                        score += 1

                st.success(
                    f"Your Score: {score}/"
                    f"{len(st.session_state.quiz_data)}"
                )

    # Progress Dashboard
    with progress_tab:

        st.subheader("📊 Learning Progress")

        col1, col2, col3 = st.columns(3)

        col1.metric("Topics Covered", len(chunks))
        col2.metric("Total Pages", len(extracted_pages))
        col3.metric(
            "Quiz Questions",
            len(st.session_state.quiz_data or [])
        )

        st.write("### Topics Covered")
        st.write("PDF Document Learning")

        st.write("### Weak Areas")
        st.info(
            "Weak areas will be updated based on quiz performance."
        )

else:
    st.info(
        "Please upload and process a PDF to access "
        "the learning modules."
    )

# Footer
st.divider()
st.caption("AI StudyMate | Learn Smarter, Study Better.")
