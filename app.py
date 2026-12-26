import streamlit as st
import fitz
import pandas as pd

# =========================================
# PAGE CONFIGURATION
# =========================================
st.set_page_config(
    page_title="AI StudyMate",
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
# PREMIUM ANIMATED CSS
# =========================================
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #100833;
    --purple: #7025e8;
    --violet: #a23bff;
    --cyan: #28d9ff;
    --pink: #ff54c8;
    --yellow: #ffbf24;
    --lavender: #eee5ff;
}

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(
        125deg,
        #e8e1ff,
        #f7efff,
        #e3f6ff,
        #f8e8ff
    );
    background-size: 300% 300%;
    animation: backgroundMove 15s ease infinite;
}

@keyframes backgroundMove {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}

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
    0%, 100% {transform: translateY(0);}
    50% {transform: translateY(-9px);}
}

@keyframes glow {
    0%, 100% {
        box-shadow: 0 0 10px #9c5cff;
    }
    50% {
        box-shadow: 0 0 25px #36dfff;
    }
}

.main .block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #10052e,
        #21105b,
        #381078,
        #190b48
    );
    border-right: 2px solid rgba(183, 125, 255, 0.3);
}

section[data-testid="stSidebar"] * {
    color: #ffffff;
}

section[data-testid="stSidebar"] hr {
    display: none;
}

.sidebar-logo {
    text-align: center;
    padding: 18px 5px 25px;
    border-radius: 20px;
    background: linear-gradient(
        135deg,
        rgba(125, 45, 255, .25),
        rgba(31, 194, 255, .12)
    );
    margin-bottom: 20px;
}

.sidebar-robot {
    font-size: 65px;
    display: block;
    animation: floatRobot 3s ease-in-out infinite;
    filter: drop-shadow(0 0 12px #48dfff);
}

.sidebar-logo h1 {
    font-size: 27px;
    color: white;
    font-weight: 800;
    margin: 5px 0;
}

.sidebar-logo p {
    color: #d9c7ff;
    font-size: 12px;
}

.sidebar-section {
    color: #d9c4ff;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
    margin: 20px 0 10px;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    padding: 34px;
    border-radius: 26px;
    background: linear-gradient(
        115deg,
        #100750,
        #3511a2,
        #7928d9,
        #087edb
    );
    color: white;
    box-shadow: 0 12px 35px rgba(54, 23, 140, .25);
    animation: fadeUp 1s ease;
    margin-bottom: 24px;
}

.hero h1 {
    color: white;
    font-size: 37px;
    font-weight: 800;
}

.hero p {
    color: #eee5ff;
    font-size: 14px;
}

.hero-highlight {
    color: #ffd23f;
}

.hero-robot {
    font-size: 100px;
    text-align: center;
    animation: floatRobot 3s ease-in-out infinite;
    filter: drop-shadow(0 0 15px #49dcff);
}

.hero-tag {
    display: inline-block;
    padding: 8px 15px;
    border-radius: 30px;
    background: rgba(255,255,255,.15);
    color: white;
    font-size: 12px;
}

/* SECTION HEADINGS */

.section-title {
    font-size: 25px;
    font-weight: 800;
    color: #21106d;
    margin-top: 22px;
    margin-bottom: 14px;
}

/* CARDS */

.info-card {
    background: rgba(255,255,255,.88);
    padding: 22px;
    border-radius: 20px;
    border: 1px solid #d9c8ff;
    box-shadow: 0 7px 22px rgba(75, 38, 150, .09);
    transition: all .3s ease;
    animation: fadeUp .7s ease;
    margin-bottom: 15px;
}

.info-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 13px 30px rgba(112, 37, 232, .2);
}

.info-card h3 {
    color: #40138d;
}

.info-card p {
    color: #51456b;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #ffffff, #f0e8ff);
    border: 1px solid #d8c5ff;
    border-radius: 19px;
    padding: 18px;
    box-shadow: 0 7px 20px rgba(80, 40, 150, .1);
    transition: .3s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 25px rgba(112, 37, 232, .2);
}

div[data-testid="stMetricLabel"] {
    color: #5324a4;
}

div[data-testid="stMetricValue"] {
    color: #170b53;
    font-weight: 800;
}

/* BUTTONS */

.stButton > button {
    background: linear-gradient(
        100deg,
        #6420df,
        #a02df3,
        #397bff
    );
    color: white;
    border: none;
    border-radius: 13px;
    padding: 11px 18px;
    font-weight: 700;
    transition: all .3s ease;
    box-shadow: 0 5px 15px rgba(112, 37, 232, .2);
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 20px #9c65ff;
    color: white;
    border: none;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea {
    background: #ffffff !important;
    color: #211044 !important;
    border: 1px solid #b99af5 !important;
    border-radius: 12px !important;
}

.stTextInput input::placeholder {
    color: #75688e !important;
}

/* UPLOAD BOX */

[data-testid="stFileUploader"] {
    background: linear-gradient(135deg, #25105f, #45208c);
    border: 2px dashed #a98aff;
    border-radius: 18px;
    padding: 14px;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

[data-testid="stFileUploader"] button {
    background: linear-gradient(90deg, #7731e9, #a23bff) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(255,255,255,.55);
    padding: 8px;
    border-radius: 17px;
}

.stTabs [data-baseweb="tab"] {
    background: #eee5ff;
    border-radius: 12px;
    padding: 12px 18px;
    color: #32106d;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #7125e9, #a32cff);
    color: white !important;
}

/* RADIO */

.stRadio label {
    color: #281052 !important;
    font-weight: 500;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: rgba(255,255,255,.8);
    border: 1px solid #d8c4ff;
    border-radius: 15px;
}

/* SUCCESS / INFO */

div[data-testid="stAlert"] {
    border-radius: 13px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #4a2389;
    padding: 30px 10px;
    font-size: 13px;
    margin-top: 30px;
    border-top: 1px solid #cbb7f5;
}

.footer strong {
    font-size: 20px;
    color: #4b18a4;
}

/* PROGRESS */

.stProgress > div > div > div {
    background: linear-gradient(90deg, #7528e8, #24c9ff);
}

/* MOBILE */

@media (max-width: 768px) {
    .hero {
        padding: 22px;
    }

    .hero h1 {
        font-size: 27px;
    }

    .hero-robot {
        font-size: 65px;
    }

    .section-title {
        font-size: 21px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================
# TEXT CHUNKING
# =========================================
def create_chunks(text, chunk_size=500):

    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunks.append(
            " ".join(words[i:i + chunk_size])
        )

    return chunks


# =========================================
# SIDEBAR
# =========================================
with st.sidebar:

    st.markdown("""
    <div class="sidebar-logo">
        <span class="sidebar-robot">🤖</span>
        <h1>AI StudyMate</h1>
        <p>Learn Smarter • Study Better</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-section">🚀 LEARNING SPACE</div>',
        unsafe_allow_html=True
    )

    st.write("Your intelligent AI study companion.")

    st.markdown(
        '<div class="sidebar-section">📄 UPLOAD STUDY MATERIAL</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Choose your PDF",
        type=["pdf"],
        help="Upload your study material in PDF format."
    )

    process_button = st.button(
        "✨ Process Document",
        use_container_width=True
    )

    if uploaded_file:
        st.success("📄 PDF selected successfully!")
    else:
        st.caption("Upload a PDF to unlock learning tools.")

    st.markdown("""
    <div style="
        margin-top:25px;
        padding:20px;
        border-radius:20px;
        background:linear-gradient(135deg,#4620a0,#811ce0);
        text-align:center;
        box-shadow:0 0 18px rgba(153,80,255,.4);
    ">
        <div style="font-size:38px;">🏆</div>
        <b>You're on the path to success!</b>
        <p style="font-size:12px;color:#e8d9ff;">
        Keep learning. Keep growing.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<p style='text-align:center;color:#d7c3ff;margin-top:25px;'>💜 Learn Smarter. Grow Faster.</p>",
        unsafe_allow_html=True
    )


# =========================================
# HERO SECTION
# =========================================
hero_col1, hero_col2 = st.columns([2.2, 1])

with hero_col1:
    st.markdown("""
    <div class="hero">
        <span class="hero-tag">✨ AI POWERED LEARNING</span>
        <h1>Welcome to<br>
        <span class="hero-highlight">AI StudyMate</span></h1>
        <p><b>Your intelligent learning companion.</b></p>
        <p>
        Upload your study materials, ask questions,
        generate summaries and test your knowledge
        with AI-powered learning tools.
        </p>
        <p style="color:#ffd44b;font-weight:700;">
        Dream • Learn • Achieve
        </p>
    </div>
    """, unsafe_allow_html=True)

with hero_col2:
    st.markdown("""
    <div class="hero">
        <div class="hero-robot">🤖</div>
        <h3 style="text-align:center;color:white;">
        Your AI Study Buddy
        </h3>
        <p style="text-align:center;">
        Let's make learning smarter!
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================
# PDF PROCESSING
# =========================================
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

            st.success("🎉 Document processed successfully!")

        pdf_document.close()

    except Exception as error:
        st.error(f"PDF Processing Error: {error}")


# =========================================
# LOAD PROCESSED DATA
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

    col1.metric(
        "📄 Total Pages",
        total_pages
    )

    col2.metric(
        "📝 Total Words",
        total_words
    )

    col3.metric(
        "🧩 Total Chunks",
        total_chunks
    )

    with st.expander("📖 View Extracted Document Text"):

        for item in extracted_pages:

            st.markdown(
                f"**📄 Page {item['page']}**"
            )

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

    st.write(
        "Ask questions based on your uploaded PDF."
    )

    question = st.text_input(
        "What would you like to know?",
        placeholder="Enter your question here...",
        key="document_question"
    )

    if st.button("🚀 Get Answer"):

        if not full_text.strip():

            st.warning(
                "Please upload and process a PDF first."
            )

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
            st.markdown(
                st.session_state.last_answer
            )

        st.markdown("### 📄 Possible Source Pages")

        if st.session_state.source_pages:

            st.info(
                ", ".join(
                    map(str, st.session_state.source_pages)
                )
            )

        else:

            st.info(
                "Source page could not be identified."
            )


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

            st.warning(
                "Please upload and process a PDF first."
            )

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
            st.markdown(
                st.session_state.summary
            )


# =========================================
# QUIZ
# =========================================
with quiz_tab:

    st.subheader("📝 AI Quiz Challenge")

    st.write(
        "Test your understanding with AI-generated questions."
    )

    if st.button("🎯 Generate Quiz"):

        if not full_text.strip():

            st.warning(
                "Please upload and process a PDF first."
            )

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

        st.markdown("### 🧠 Answer the following questions")

        for i, item in enumerate(quiz_data):

            st.markdown(
                f"**Question {i + 1} of {len(quiz_data)}**"
            )

            st.markdown(
                f"<div class='info-card'><h3>Q{i + 1}. {item['question']}</h3></div>",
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

                correct = str(item["answer"]).strip()

                selected_text = (
                    str(options.get(selected, selected)).strip()
                    if selected is not None else ""
                )

                correct_text = (
                    str(options.get(correct, correct)).strip()
                )

                is_correct = (
                    selected is not None
                    and (
                        selected.strip().lower() == correct.lower()
                        or selected_text.lower() == correct.lower()
                    )
                )

                if is_correct:

                    st.success("✅ Correct Answer!")

                else:

                    st.error("❌ Incorrect Answer")

                    st.info(
                        f"Correct Answer: {correct}) {correct_text}"
                    )

                st.divider()

        if not st.session_state.quiz_submitted:

            if st.button("🏆 Submit Quiz"):

                score = 0

                for i, item in enumerate(quiz_data):

                    selected = st.session_state.get(
                        f"quiz_choice_{i}"
                    )

                    correct = str(item["answer"]).strip()

                    options = item["options"]

                    selected_text = (
                        str(options.get(selected, selected)).strip()
                        if selected is not None else ""
                    )

                    correct_text = (
                        str(options.get(correct, correct)).strip()
                    )

                    if (
                        selected is not None
                        and (
                            selected.strip().lower() == correct.lower()
                            or selected_text.lower() == correct.lower()
                        )
                    ):
                        score += 1

                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True
                st.rerun()

        if st.session_state.quiz_submitted:

            total = len(quiz_data)
            score = st.session_state.quiz_score or 0

            percentage = (
                (score / total) * 100 if total else 0
            )

            st.markdown("### 🏆 Your Quiz Result")

            col1, col2, col3 = st.columns(3)

            col1.metric("Correct Answers", score)
            col2.metric("Total Questions", total)
            col3.metric("Score Percentage", f"{percentage:.1f}%")

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("🌟 Excellent work! Keep it up!")

            elif percentage >= 50:
                st.info("👏 Good effort! Keep practising.")

            else:
                st.warning("💪 Keep learning. You can improve!")

            if st.button("🔄 Try a New Quiz"):

                st.session_state.quiz_data = None
                st.session_state.quiz_score = None
                st.session_state.quiz_submitted = False

                for key in list(st.session_state.keys()):
                    if key.startswith("quiz_choice_"):
                        del st.session_state[key]

                st.rerun()


# =========================================
# PROGRESS DASHBOARD
# =========================================
with progress_tab:

    st.subheader("📈 Your Learning Progress")

    pdf_done = 1 if full_text.strip() else 0
    qna_done = 1 if st.session_state.qna_count > 0 else 0
    summary_done = 1 if st.session_state.summary_generated else 0
    quiz_done = 1 if st.session_state.quiz_submitted else 0

    completed = (
        pdf_done + qna_done + summary_done + quiz_done
    )

    progress_percentage = (completed / 4) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "📚 Topics Covered",
        total_chunks
    )

    col2.metric(
        "📄 Pages Studied",
        total_pages
    )

    col3.metric(
        "📝 Quiz Questions",
        len(st.session_state.quiz_data or [])
    )

    st.markdown("### 🌟 Overall Learning Progress")

    st.markdown(
        f"<h2 style='color:#6420df;'>{progress_percentage:.0f}% Completed</h2>",
        unsafe_allow_html=True
    )

    st.progress(progress_percentage / 100)

    st.markdown("### 📊 Learning Activity Chart")

    progress_df = pd.DataFrame({
        "Module": [
            "PDF",
            "Q&A",
            "Summary",
            "Quiz"
        ],
        "Completion": [
            pdf_done * 100,
            qna_done * 100,
            summary_done * 100,
            quiz_done * 100
        ]
    })

    st.bar_chart(
        progress_df,
        x="Module",
        y="Completion"
    )

    st.markdown("### 🎯 Learning Module Status")

    status_items = [
        ("📄 PDF Processing", pdf_done),
        ("💬 Chat Q&A", qna_done),
        ("📖 Summary", summary_done),
        ("📝 Quiz", quiz_done)
    ]

    for label, status in status_items:

        if status:
            st.success(f"✅ {label} — Completed")
        else:
            st.info(f"⏳ {label} — Pending")

    if st.session_state.quiz_submitted:

        st.markdown("### 🏆 Latest Quiz Performance")

        total = len(st.session_state.quiz_data or [])
        score = st.session_state.quiz_score or 0

        percentage = (
            (score / total) * 100 if total else 0
        )

        st.metric(
            "Latest Quiz Score",
            f"{score}/{total}",
            f"{percentage:.1f}%"
        )

    st.markdown("### 💜 Keep Going!")

    st.write(
        "Every question you ask and every topic you study "
        "takes you one step closer to your learning goals."
    )


# =========================================
# FOOTER
# =========================================
st.markdown("""
<div class="footer">
    <strong>🤖 AI StudyMate</strong>
    <p>Learn Smarter • Study Better • Grow Faster</p>
    <p>© 2026 AI StudyMate | Powered by AI</p>
</div>
""", unsafe_allow_html=True)
