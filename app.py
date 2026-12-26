import streamlit as st
import fitz

# =========================================
# PAGE CONFIGURATION
# =========================================
st.set_page_config(
    page_title="FocusBuddy | AI StudyMate",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================
# SESSION STATE
# =========================================
defaults = {
    "full_text": "",
    "chunks": [],
    "extracted_pages": [],
    "quiz_data": None,
    "summary": "",
    "last_answer": "",
    "source_pages": [],
    "quiz_score": None,
    "quiz_submitted": False,
    "summary_generated": False,
    "qna_count": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# HELPER FUNCTIONS
# =========================================
def create_chunks(text, chunk_size=500):
    words = text.split()
    return [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]


def answer_is_correct(selected, answer, options):
    if selected is None:
        return False

    selected = str(selected).strip().lower()
    answer = str(answer).strip().lower()

    selected_text = str(
        options.get(selected.upper(), "")
    ).strip().lower()

    answer_text = str(
        options.get(answer.upper(), "")
    ).strip().lower()

    return (
        selected == answer
        or selected_text == answer
        or selected == answer_text
    )


# =========================================
# ANIMATED BLACK & PURPLE THEME
# =========================================
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 10%, #30105a 0%, transparent 35%),
        radial-gradient(ellipse at 90% 80%, #260c45 0%, transparent 35%),
        #090610;
    color: #ffffff;
}

.main .block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* ANIMATIONS */

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(22px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes floatRobot {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}

@keyframes pulseGlow {
    0%, 100% {
        box-shadow: 0 0 10px #792de0;
    }
    50% {
        box-shadow: 0 0 28px #b45cff;
    }
}

@keyframes gradientFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes robotGlow {
    0%, 100% {
        filter: drop-shadow(0 0 8px #9e45ff);
    }
    50% {
        filter: drop-shadow(0 0 22px #35dfff);
    }
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #080510,
        #160927,
        #250c40
    ) !important;
    border-right: 1px solid #7025b9;
}

section[data-testid="stSidebar"] * {
    color: #ffffff;
}

section[data-testid="stSidebar"] hr {
    display: none;
}

.sidebar-logo {
    text-align: center;
    padding: 22px 10px;
    border-radius: 22px;
    background: linear-gradient(
        135deg,
        #1c0c32,
        #3b1265
    );
    border: 1px solid #9144df;
    box-shadow: 0 0 20px rgba(145,68,223,.2);
    margin-bottom: 22px;
}

.sidebar-robot {
    font-size: 65px;
    display: block;
    animation: floatRobot 3s ease-in-out infinite,
               robotGlow 3s ease-in-out infinite;
}

.sidebar-logo h1 {
    color: white;
    font-size: 27px;
    font-weight: 800;
    margin: 5px 0;
}

.sidebar-logo p {
    color: #d9baff;
    font-size: 12px;
}

.sidebar-heading {
    color: #c99aff;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 1px;
    margin: 20px 0 10px;
}

/* HERO */

.hero {
    background: linear-gradient(
        120deg,
        #10081e,
        #35105c,
        #7020b9,
        #32106a
    );
    background-size: 250% 250%;
    animation: gradientFlow 9s ease infinite,
               fadeUp 1s ease;
    border: 1px solid #a34cff;
    border-radius: 25px;
    padding: 30px;
    box-shadow: 0 0 25px rgba(139,54,230,.25);
    margin-bottom: 20px;
    min-height: 280px;
}

.hero h1 {
    color: white;
    font-size: 37px;
    font-weight: 800;
}

.hero p {
    color: #eadbff;
    font-size: 14px;
}

.hero-tag {
    display: inline-block;
    padding: 7px 14px;
    border-radius: 30px;
    background: rgba(255,255,255,.12);
    border: 1px solid rgba(255,255,255,.2);
    color: #f2dfff;
    font-size: 11px;
    font-weight: 700;
}

.hero-highlight {
    color: #e0aaff;
}

.robot-panel {
    min-height: 280px;
    border-radius: 25px;
    background: linear-gradient(
        145deg,
        #1c0b30,
        #3b1462,
        #160a2c
    );
    border: 1px solid #a34cff;
    padding: 20px;
    text-align: center;
    box-shadow: 0 0 25px rgba(143,65,240,.25);
    animation: fadeUp 1.2s ease;
}

.robot-art {
    font-size: 72px;
    animation: floatRobot 3s ease-in-out infinite,
               robotGlow 3s ease-in-out infinite;
}

.robot-desk {
    font-size: 42px;
    margin-top: -5px;
}

.robot-panel h3 {
    color: white;
    font-size: 18px;
}

.robot-panel p {
    color: #d8baff;
    font-size: 12px;
}

/* HEADINGS */

.section-title {
    color: #d7a5ff;
    font-size: 25px;
    font-weight: 800;
    margin: 25px 0 15px;
}

/* CARDS */

.info-card {
    background: linear-gradient(
        145deg,
        #1a1027,
        #29133f
    );
    border: 1px solid #7135a9;
    border-radius: 19px;
    padding: 20px;
    box-shadow: 0 6px 20px rgba(113,53,169,.12);
    transition: all .3s ease;
    animation: fadeUp .7s ease;
    margin-bottom: 15px;
}

.info-card:hover {
    transform: translateY(-5px);
    border-color: #c17aff;
    box-shadow: 0 0 22px rgba(161,75,255,.3);
}

.info-card h3 {
    color: #e4c4ff;
}

.info-card p {
    color: #ded0ed;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #1a1027,
        #29133f
    );
    border: 1px solid #7135a9;
    border-radius: 18px;
    padding: 17px;
    box-shadow: 0 5px 18px rgba(113,53,169,.15);
    transition: .3s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 0 22px rgba(161,75,255,.3);
}

div[data-testid="stMetricLabel"] {
    color: #d4b4ff;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
    font-weight: 800;
}

/* BUTTONS */

.stButton > button {
    background: linear-gradient(
        100deg,
        #7025d9,
        #a238ff,
        #7428d8
    );
    background-size: 200% 200%;
    animation: gradientFlow 5s ease infinite;
    color: white !important;
    border: 1px solid #c58bff;
    border-radius: 12px;
    font-weight: 700;
    transition: .3s ease;
    box-shadow: 0 0 12px rgba(162,56,255,.2);
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 23px #a238ff;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea {
    background: #1b1128 !important;
    color: white !important;
    border: 1px solid #9555d6 !important;
    border-radius: 12px !important;
}

.stTextInput input::placeholder {
    color: #c2a9d9 !important;
}

/* PDF UPLOAD */

[data-testid="stFileUploader"] {
    background: #211032 !important;
    border: 2px dashed #a34cff !important;
    border-radius: 17px !important;
    padding: 12px;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

[data-testid="stFileUploader"] button {
    background: #7025d9 !important;
    color: white !important;
    border: 1px solid #bd82ff !important;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #160d23;
    border-radius: 14px;
    padding: 7px;
}

.stTabs [data-baseweb="tab"] {
    background: #29143d;
    color: #eadbff;
    border-radius: 10px;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: #792de0 !important;
    color: white !important;
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: #1b1028;
    border: 1px solid #7135a9;
    border-radius: 14px;
}

[data-testid="stExpander"] summary {
    color: white !important;
}

/* RADIO */

.stRadio label {
    color: #eee0ff !important;
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 13px;
}

/* PROGRESS */

.stProgress > div > div > div {
    background: linear-gradient(
        90deg,
        #792de0,
        #d04dff,
        #35dfff
    );
}

/* FOOTER */

.footer {
    text-align: center;
    padding: 30px 10px;
    margin-top: 35px;
    border-top: 1px solid #54217c;
    color: #c9a6eb;
}

.footer strong {
    color: #e3baff;
    font-size: 22px;
}

/* GENERAL TEXT */

.stMarkdown, .stMarkdown p,
.stMarkdown li {
    color: #eee4f8;
}

@media(max-width: 768px) {
    .hero h1 {
        font-size: 27px;
    }
    .robot-art {
        font-size: 60px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================
# SIDEBAR
# =========================================
with st.sidebar:

    st.markdown("""
    <div class="sidebar-logo">
        <span class="sidebar-robot">🤖</span>
        <h1>FocusBuddy</h1>
        <p>AI Powered Study Companion</p>
        <p>Learn • Focus • Achieve</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">🚀 LEARNING SPACE</div>',
        unsafe_allow_html=True
    )

    st.write("Your intelligent AI study companion.")

    st.markdown(
        '<div class="sidebar-heading">📄 UPLOAD STUDY MATERIAL</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Choose your PDF",
        type=["pdf"],
        help="Upload your study material."
    )

    process_button = st.button(
        "✨ Process Document",
        use_container_width=True
    )

    if uploaded_file:
        st.success("📄 PDF selected successfully!")
    else:
        st.info("Upload a PDF to begin.")

    st.markdown("""
    <div style="
        background:linear-gradient(135deg,#35105c,#792de0);
        padding:18px;
        border-radius:18px;
        text-align:center;
        margin-top:20px;
        box-shadow:0 0 20px rgba(162,56,255,.25);
    ">
        <div style="font-size:35px;">🏆</div>
        <b>Keep Learning!</b>
        <p style="font-size:12px;color:#eadbff;">
        Your success starts here.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<p style='text-align:center;color:#d8baff;margin-top:25px;'>💜 Focus • Learn • Grow</p>",
        unsafe_allow_html=True
    )


# =========================================
# HERO SECTION
# =========================================
hero_col1, hero_col2 = st.columns([2, 1])

with hero_col1:
    st.markdown("""
    <div class="hero">
        <span class="hero-tag">✨ AI POWERED LEARNING</span>
        <h1>
            Welcome to<br>
            <span class="hero-highlight">FocusBuddy</span>
        </h1>
        <p><b>Your intelligent learning companion.</b></p>
        <p>
            Upload your study materials, ask questions,
            generate summaries and test your knowledge
            with AI-powered learning tools.
        </p>
        <p style="color:#e6baff;font-weight:700;">
            DREAM • LEARN • ACHIEVE
        </p>
    </div>
    """, unsafe_allow_html=True)

with hero_col2:
    st.markdown("""
    <div class="robot-panel">
        <div class="robot-art">🤖</div>
        <div class="robot-desk">🪑 💻</div>
        <h3>Your AI Study Buddy</h3>
        <p>Ready to answer your questions!</p>
    </div>
    """, unsafe_allow_html=True)


# =========================================
# PDF PROCESSING
# =========================================
if uploaded_file is not None and process_button:

    pdf_document = None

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

        if not full_text.strip():

            st.warning(
                "No readable text found in this PDF. "
                "It may contain scanned pages."
            )

        else:

            st.session_state.full_text = full_text
            st.session_state.chunks = chunks
            st.session_state.extracted_pages = extracted_pages

            st.session_state.quiz_data = None
            st.session_state.summary = ""
            st.session_state.last_answer = ""
            st.session_state.source_pages = []
            st.session_state.quiz_score = None
            st.session_state.quiz_submitted = False
            st.session_state.summary_generated = False
            st.session_state.qna_count = 0

            for key in list(st.session_state.keys()):
                if key.startswith("quiz_choice_"):
                    del st.session_state[key]

            st.success("🎉 PDF processed successfully!")

    except Exception as error:
        st.error(f"PDF Processing Error: {error}")

    finally:
        if pdf_document is not None:
            pdf_document.close()


# =========================================
# LOAD DATA
# =========================================
full_text = st.session_state.full_text
chunks = st.session_state.chunks
extracted_pages = st.session_state.extracted_pages

total_pages = len(extracted_pages)
total_words = len(full_text.split())
total_chunks = len(chunks)


# =========================================
# LEARNING OVERVIEW
# =========================================
st.markdown(
    '<div class="section-title">📊 Your Learning Overview</div>',
    unsafe_allow_html=True
)

if full_text.strip():

    col1, col2, col3 = st.columns(3)

    col1.metric("📄 Total Pages", total_pages)
    col2.metric("📝 Total Words", total_words)
    col3.metric("🧩 Total Chunks", total_chunks)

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


# =========================================
# LEARNING STUDIO
# =========================================
st.markdown(
    '<div class="section-title">🎓 AI Learning Studio</div>',
    unsafe_allow_html=True
)

chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs([
    "💬 Chat Q&A",
    "📖 Summary",
    "📝 Quiz",
    "📈 Progress"
])


# =========================================
# CHAT Q&A
# =========================================
with chat_tab:

    st.subheader("💬 AI Document Assistant")

    st.write("Ask questions based on your uploaded PDF.")

    question = st.text_input(
        "What would you like to know?",
        placeholder="Enter your question here...",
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
                st.session_state.qna_count += 1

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

        st.markdown("### ✨ AI Generated Answer")

        with st.container(border=True):
            st.markdown(st.session_state.last_answer)

        st.markdown("### 📄 Possible Source Pages")

        if st.session_state.source_pages:
            st.info(
                ", ".join(map(str, st.session_state.source_pages))
            )
        else:
            st.info("Source page could not be identified.")


# =========================================
# SUMMARY
# =========================================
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

                st.session_state.summary_generated = True

            except Exception as error:
                st.error(f"Summary Error: {error}")

    if st.session_state.summary:

        st.markdown("### 🌟 Your Study Summary")

        with st.container(border=True):
            st.markdown(st.session_state.summary)


# =========================================
# QUIZ
# =========================================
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

                new_quiz = engine.generate_quiz(full_text)

                if not new_quiz:
                    st.warning("No quiz questions were generated.")

                else:

                    for key in list(st.session_state.keys()):
                        if key.startswith("quiz_choice_"):
                            del st.session_state[key]

                    st.session_state.quiz_data = new_quiz
                    st.session_state.quiz_score = None
                    st.session_state.quiz_submitted = False

            except Exception as error:
                st.error(f"Quiz Error: {error}")

    quiz_data = st.session_state.quiz_data

    if quiz_data:

        st.markdown("### 🧠 Answer the Questions")

        for i, item in enumerate(quiz_data):

            st.markdown(
                f"<div class='info-card'>"
                f"<h3>Question {i + 1}</h3>"
                f"<p>{item['question']}</p>"
                f"</div>",
                unsafe_allow_html=True
            )

            options = item["options"]

            st.radio(
                "Choose your answer",
                options=list(options.keys()),
                format_func=lambda key, opts=options: (
                    f"{key}) {opts[key]}"
                ),
                key=f"quiz_choice_{i}",
                disabled=st.session_state.quiz_submitted
            )

            if st.session_state.quiz_submitted:

                selected = st.session_state.get(
                    f"quiz_choice_{i}"
                )

                correct = item["answer"]

                if answer_is_correct(
                    selected,
                    correct,
                    options
                ):

                    st.success("✅ Correct Answer!")

                else:

                    correct_key = str(correct).strip().upper()

                    correct_text = options.get(
                        correct_key,
                        correct
                    )

                    st.error("❌ Incorrect Answer")

                    st.info(
                        f"Correct Answer: {correct_key}) {correct_text}"
                    )

        if not st.session_state.quiz_submitted:

            if st.button("🏆 Submit Quiz"):

                score = 0

                for i, item in enumerate(quiz_data):

                    selected = st.session_state.get(
                        f"quiz_choice_{i}"
                    )

                    if answer_is_correct(
                        selected,
                        item["answer"],
                        item["options"]
                    ):
                        score += 1

                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True

                st.rerun()

        if st.session_state.quiz_submitted:

            total = len(quiz_data)
            score = st.session_state.quiz_score or 0

            percentage = (
                score / total * 100 if total else 0
            )

            st.markdown("### 🏆 Your Quiz Result")

            col1, col2, col3 = st.columns(3)

            col1.metric("Correct Answers", score)
            col2.metric("Total Questions", total)
            col3.metric("Percentage", f"{percentage:.1f}%")

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("🌟 Excellent! Great performance!")

            elif percentage >= 50:
                st.info("👏 Good effort! Keep practising.")

            else:
                st.warning("💪 Keep learning. You can improve!")

            if st.button("🔄 Generate New Quiz"):

                for key in list(st.session_state.keys()):
                    if key.startswith("quiz_choice_"):
                        del st.session_state[key]

                st.session_state.quiz_data = None
                st.session_state.quiz_score = None
                st.session_state.quiz_submitted = False

                st.rerun()


# =========================================
# PROGRESS DASHBOARD
# =========================================
with progress_tab:

    st.subheader("📈 Your Learning Progress")

    pdf_done = int(bool(full_text.strip()))
    qna_done = int(st.session_state.qna_count > 0)
    summary_done = int(st.session_state.summary_generated)
    quiz_done = int(st.session_state.quiz_submitted)

    completed = (
        pdf_done + qna_done + summary_done + quiz_done
    )

    progress_percentage = completed / 4 * 100

    col1, col2, col3 = st.columns(3)

    col1.metric("📚 Topics Covered", total_chunks)
    col2.metric("📄 Pages Studied", total_pages)
    col3.metric(
        "📝 Quiz Questions",
        len(st.session_state.quiz_data or [])
    )

    st.markdown("### 🌟 Overall Learning Progress")

    st.markdown(
        f"<h2 style='color:#c58aff;'>{progress_percentage:.0f}% Completed</h2>",
        unsafe_allow_html=True
    )

    st.progress(progress_percentage / 100)

    st.markdown("### 📊 Learning Activity Chart")

    activity_data = {
        "PDF": pdf_done * 100,
        "Q&A": qna_done * 100,
        "Summary": summary_done * 100,
        "Quiz": quiz_done * 100
    }

    st.bar_chart(activity_data)

    st.markdown("### 🎯 Module Status")

    modules = [
        ("📄 PDF Processing", pdf_done),
        ("💬 Chat Q&A", qna_done),
        ("📖 Summary", summary_done),
        ("📝 Quiz", quiz_done)
    ]

    for module, status in modules:

        if status:
            st.success(f"✅ {module} — Completed")
        else:
            st.info(f"⏳ {module} — Pending")

    if st.session_state.quiz_submitted:

        total = len(st.session_state.quiz_data or [])
        score = st.session_state.quiz_score or 0

        percentage = score / total * 100 if total else 0

        st.markdown("### 🏆 Latest Quiz Performance")

        col1, col2 = st.columns(2)

        col1.metric("Quiz Score", f"{score}/{total}")
        col2.metric("Percentage", f"{percentage:.1f}%")

    st.markdown("""
    <div class="info-card">
        <h3>💜 Keep Going!</h3>
        <p>
        Every question you ask and every topic you study
        takes you one step closer to your learning goals.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================
# FOOTER
# =========================================
st.markdown("""
<div class="footer">
    <strong>🤖 FocusBuddy</strong>
    <p>AI StudyMate | Learn • Focus • Achieve</p>
    <p>© 2026 | Powered by AI</p>
</div>
""", unsafe_allow_html=True)
