import streamlit as st
import fitz

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------
st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# SESSION STATE
# -----------------------------------------
defaults = {
    "full_text": "",
    "chunks": [],
    "extracted_pages": [],
    "quiz_data": None,
    "summary": "",
    "last_answer": "",
    "source_pages": [],
    "quiz_score": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# -----------------------------------------
# ANIMATED DESIGN CSS
# -----------------------------------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(
        135deg,
        #f8f5ff,
        #f0edff,
        #ffffff,
        #eee9ff
    );
    background-size: 300% 300%;
    animation: gradientMove 12s ease infinite;
}

@keyframes gradientMove {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes glow {
    0%, 100% {
        box-shadow: 0 0 8px #a78bfa;
    }
    50% {
        box-shadow: 0 0 22px #8b5cf6;
    }
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #17102f,
        #28104d,
        #35156b
    );
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    padding: 35px;
    border-radius: 25px;
    background: linear-gradient(
        120deg,
        #241044,
        #6424ae,
        #9b5de5
    );
    color: white;
    animation: fadeUp 1s ease;
    box-shadow: 0 12px 35px rgba(91, 33, 182, 0.25);
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
}

.hero p {
    color: #eee4ff;
    font-size: 15px;
}

.section-title {
    color: #351568;
    font-size: 25px;
    font-weight: 800;
    margin-top: 20px;
    margin-bottom: 15px;
}

.info-card {
    background: rgba(255,255,255,0.88);
    padding: 22px;
    border-radius: 20px;
    border: 1px solid #e4d7ff;
    box-shadow: 0 6px 20px rgba(73, 37, 130, 0.08);
    animation: fadeUp 0.8s ease;
    transition: all 0.3s ease;
    margin-bottom: 15px;
}

.info-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 28px rgba(116, 70, 190, 0.2);
}

.info-card h3 {
    color: #54218c;
    margin-bottom: 8px;
}

.info-card p {
    color: #635879;
    font-size: 14px;
}

.stButton > button {
    background: linear-gradient(
        100deg,
        #6526b8,
        #984fe0
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: 600;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 5px 18px #b38af0;
    color: white;
}

.stTextInput input {
    border-radius: 12px;
    border: 1px solid #cbb5f4;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 17px;
    border: 1px solid #e6d9ff;
    box-shadow: 0 5px 16px rgba(90, 50, 150, 0.08);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background: #eee7ff;
    border-radius: 10px;
    padding: 10px 18px;
    color: #50218b;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: #692bb8;
    color: white !important;
}

.footer {
    text-align: center;
    color: #7655a2;
    padding: 25px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------------
# SIDEBAR
# -----------------------------------------
with st.sidebar:

    st.markdown(
        "<h1 style='text-align:center;'>📚 AI StudyMate</h1>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("### 🚀 Learning Space")
    st.write("Your AI-powered study companion")

    st.markdown("---")

    st.markdown("### 📄 Upload Study Material")

    uploaded_file = st.file_uploader(
        "Choose your PDF",
        type=["pdf"]
    )

    process_button = st.button(
        "✨ Process Document",
        use_container_width=True
    )

    if uploaded_file:
        st.success("PDF selected successfully!")
    else:
        st.info("Upload a PDF to get started.")

    st.markdown("---")
    st.caption("💜 Learn Smarter. Grow Faster.")

# -----------------------------------------
# HERO SECTION
# -----------------------------------------
st.markdown("""
<div class="hero">
    <h1>✨ Welcome to AI StudyMate</h1>
    <p>Your intelligent learning companion.</p>
    <p>
    Upload your study materials, ask questions,
    generate summaries and test your knowledge
    with AI-powered learning tools.
    </p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------
# TEXT CHUNKING
# -----------------------------------------
def create_chunks(text, chunk_size=500):

    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunks.append(
            " ".join(words[i:i + chunk_size])
        )

    return chunks

# -----------------------------------------
# PDF PROCESSING
# -----------------------------------------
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

            extracted_pages.append({
                "page": page_number,
                "text": page.get_text()
            })

        full_text = "\n".join(
            item["text"] for item in extracted_pages
        )

        chunks = create_chunks(full_text)

        st.session_state.full_text = full_text
        st.session_state.chunks = chunks
        st.session_state.extracted_pages = extracted_pages
        st.session_state.quiz_data = None
        st.session_state.summary = ""
        st.session_state.last_answer = ""
        st.session_state.source_pages = []
        st.session_state.quiz_score = None

        pdf_document.close()

        st.success("🎉 Document processed successfully!")

    except Exception as error:
        st.error(f"PDF Processing Error: {error}")

# -----------------------------------------
# LOAD PROCESSED DATA
# -----------------------------------------
full_text = st.session_state.full_text
chunks = st.session_state.chunks
extracted_pages = st.session_state.extracted_pages

# -----------------------------------------
# DOCUMENT DASHBOARD
# -----------------------------------------
st.markdown(
    "<div class='section-title'>📊 Your Learning Overview</div>",
    unsafe_allow_html=True
)

if full_text.strip():

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "📄 Total Pages",
        len(extracted_pages)
    )

    col2.metric(
        "📝 Total Words",
        len(full_text.split())
    )

    col3.metric(
        "🧩 Total Chunks",
        len(chunks)
    )

    with st.expander("📖 View Extracted Document Text"):

        for item in extracted_pages:
            st.markdown(f"**Page {item['page']}**")
            st.write(item["text"])

else:

    st.markdown("""
    <div class="info-card">
        <h3>🌟 Start Your Learning Journey</h3>
        <p>
        Upload a PDF from the sidebar and click
        Process Document to unlock all learning features.
        </p>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------------------
# LEARNING MODULES
# -----------------------------------------
st.markdown(
    "<div class='section-title'>🎓 AI Learning Studio</div>",
    unsafe_allow_html=True
)

chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs([
    "💬 Chat Q&A",
    "📖 Summary",
    "📝 Quiz",
    "📈 Progress"
])

# -----------------------------------------
# CHAT Q&A
# -----------------------------------------
with chat_tab:

    st.subheader("💬 AI Document Assistant")

    st.write("Ask questions based on your uploaded PDF.")

    question = st.text_input(
        "What would you like to know?",
        key="document_question"
    )

    if st.button("🚀 Get Answer"):

        if not full_text.strip():
            st.warning("Please upload and process a PDF first.")

        elif question.strip():

            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()

                answer = engine.generate_answer(
                    question,
                    chunks[:5]
                )

                st.session_state.last_answer = answer

                source_pages = [
                    item["page"]
                    for item in extracted_pages
                    if any(
                        word.lower() in item["text"].lower()
                        for word in question.split()
                    )
                ]

                st.session_state.source_pages = source_pages

            except Exception as error:
                st.error(f"Q&A Error: {error}")

        else:
            st.warning("Please enter a question.")

    if st.session_state.last_answer:

        st.markdown("### ✨ AI Answer")
        st.markdown(
            f"<div class='info-card'>{st.session_state.last_answer}</div>",
            unsafe_allow_html=True
        )

        st.markdown("### 📄 Possible Source Pages")

        if st.session_state.source_pages:

            st.info(
                ", ".join(
                    map(str, st.session_state.source_pages)
                )
            )

        else:
            st.info("Source page could not be identified.")

# -----------------------------------------
# SUMMARY
# -----------------------------------------
with summary_tab:

    st.subheader("📖 Smart AI Summary")

    st.write(
        "Convert lengthy study materials into easy-to-understand summaries."
    )

    if st.button("✨ Generate Summary"):

        if not full_text.strip():
            st.warning("Please upload and process a PDF first.")

        else:

            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()

                st.session_state.summary = (
                    engine.generate_summary(full_text)
                )

            except Exception as error:
                st.error(f"Summary Error: {error}")

    if st.session_state.summary:

        st.markdown("### 🌟 Your Study Summary")

        st.markdown(
            f"<div class='info-card'>{st.session_state.summary}</div>",
            unsafe_allow_html=True
        )

# -----------------------------------------
# QUIZ
# -----------------------------------------
with quiz_tab:

    st.subheader("📝 AI Quiz Challenge")

    st.write("Test your understanding with AI-generated questions.")

    if st.button("🎯 Generate Quiz"):

        if not full_text.strip():
            st.warning("Please upload and process a PDF first.")

        else:

            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()

                st.session_state.quiz_data = (
                    engine.generate_quiz(full_text)
                )

                st.session_state.quiz_score = None

            except Exception as error:
                st.error(f"Quiz Error: {error}")

    if st.session_state.quiz_data:

        for i, item in enumerate(
            st.session_state.quiz_data
        ):

            st.markdown(
                f"<div class='info-card'><h3>Question {i+1}</h3>"
                f"<p>{item['question']}</p></div>",
                unsafe_allow_html=True
            )

            st.radio(
                "Choose your answer",
                options=list(item["options"].keys()),
                format_func=lambda key, opts=item["options"]: (
                    f"{key}) {opts[key]}"
                ),
                key=f"week3_quiz_{i}"
            )

        if st.button("🏆 Submit Quiz"):

            score = 0

            for i, item in enumerate(
                st.session_state.quiz_data
            ):

                selected = st.session_state.get(
                    f"week3_quiz_{i}"
                )

                if selected == item["answer"]:
                    score += 1

            st.session_state.quiz_score = score

        if st.session_state.quiz_score is not None:

            total = len(st.session_state.quiz_data)

            st.success(
                f"🎉 Your Score: {st.session_state.quiz_score}/{total}"
            )

            st.progress(
                st.session_state.quiz_score / total
                if total else 0
            )

# -----------------------------------------
# PROGRESS DASHBOARD
# -----------------------------------------
with progress_tab:

    st.subheader("📈 Your Learning Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Topics Covered",
        len(chunks)
    )

    col2.metric(
        "Pages Studied",
        len(extracted_pages)
    )

    col3.metric(
        "Quiz Questions",
        len(st.session_state.quiz_data or [])
    )

    st.markdown("### 🌱 Learning Activity")

    if full_text.strip():

        st.success("PDF processing completed.")

        st.write("📚 Study Material: Uploaded")
        st.write("🧠 Learning Modules: Available")

    else:

        st.info("Upload a PDF to begin tracking progress.")

    if st.session_state.quiz_score is not None:

        st.markdown("### 🏆 Latest Quiz Result")

        st.write(
            f"Score: {st.session_state.quiz_score}/"
            f"{len(st.session_state.quiz_data)}"
        )

    st.markdown("### 🎯 Improvement Areas")

    st.info(
        "Your learning progress and weak areas "
        "can be updated through quiz performance."
    )

# -----------------------------------------
# FOOTER
# -----------------------------------------
st.markdown("""
<div class="footer">
    <h3>💜 AI StudyMate</h3>
    Learn Smarter • Study Better • Grow Faster
    <br><br>
    © 2026 AI StudyMate | Powered by AI
</div>
""", unsafe_allow_html=True)
