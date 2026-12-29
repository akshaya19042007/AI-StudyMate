import streamlit as st
import fitz
from embeddings import EmbeddingGenerator
from vector_store import VectorStore

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="FocusBuddy | AI StudyMate",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# SESSION STATE
# =========================================================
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
    "qna_count": 0,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPER FUNCTIONS
# =========================================================
def create_chunks(extracted_pages, chunk_size=500):
    chunks = []

    for page_data in extracted_pages:
        words = page_data["text"].split()

        for i in range(0, len(words), chunk_size):
            chunk_text = " ".join(words[i:i + chunk_size])

            chunks.append({
                "text": chunk_text,
                "page": page_data["page"]
            })

    return chunks
def answer_is_correct(selected, answer, options):
    if selected is None:
        return False

    selected = str(selected).strip().lower()
    answer = str(answer).strip().lower()

    selected_text = str(options.get(selected.upper(), "")).strip().lower()
    answer_text = str(options.get(answer.upper(), "")).strip().lower()

    return (
        selected == answer
        or selected_text == answer
        or selected == answer_text
    )


def clear_quiz_choices():
    for key in list(st.session_state.keys()):
        if key.startswith("quiz_choice_"):
            del st.session_state[key]


# =========================================================
# WHITE + LAVENDER FUTURISTIC THEME
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Audiowide&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --purple: #7652D6;
    --purple-dark: #5134A5;
    --lavender: #EEE9FF;
    --lavender-soft: #F7F5FF;
    --ink: #292342;
    --muted: #716B86;
    --line: #E5DFFC;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 8% 5%, rgba(202,187,255,.28), transparent 26%),
        radial-gradient(circle at 95% 35%, rgba(226,215,255,.34), transparent 25%),
        #FBFAFF;
    color: var(--ink);
}

.main .block-container {
    max-width: 1480px;
    padding-top: 1.4rem;
    padding-bottom: 2.2rem;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes floatSoft {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-7px); }
}
@keyframes glow {
    0%, 100% { box-shadow: 0 8px 24px rgba(112,82,205,.12); }
    50% { box-shadow: 0 12px 32px rgba(112,82,205,.23); }
}
@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F5F1FF 0%, #EEE8FF 100%) !important;
    border-right: 1px solid #DED5FA;
}
section[data-testid="stSidebar"] * {
    color: #30284D;
}
section[data-testid="stSidebar"] hr {
    border-color: #D9D0F4;
}
.sidebar-logo {
    text-align: center;
    padding: 19px 10px;
    border-radius: 20px;
    background: linear-gradient(145deg, #FFFFFF, #E9E1FF);
    border: 1px solid #D8CDFB;
    box-shadow: 0 8px 22px rgba(99,75,170,.10);
    margin-bottom: 20px;
}
.sidebar-logo h1 {
    font-family: 'Audiowide', sans-serif;
    font-size: 23px;
    color: #5B42AE;
    margin: 8px 0 4px;
    letter-spacing: .5px;
}
.sidebar-logo p {
    color: #756A9B;
    font-size: 11px;
    margin: 3px 0;
}
.sidebar-robot-icon {
    font-size: 48px;
    display: block;
    animation: floatSoft 3s ease-in-out infinite;
}
.sidebar-heading {
    color: #6950B9;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1px;
    margin: 17px 0 8px;
}

/* HERO */
.hero {
    min-height: 275px;
    padding: 30px 32px;
    border-radius: 25px;
    color: white;
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #49358F, #7657D5, #A18AEF, #6249B8);
    background-size: 240% 240%;
    animation: gradientMove 11s ease infinite, heroGlow 4s ease-in-out infinite, fadeUp .8s ease;
    box-shadow: 0 12px 30px rgba(91,68,171,.20);
    border: 1px solid rgba(255,255,255,.55);
}
.hero::after {
    content: "🤖";
    position: absolute;
    right: 25px;
    top: 18px;
    font-size: 35px;
    animation: robotHeadFloat 2.8s ease-in-out infinite;
    z-index: 5;
    pointer-events: none;
}
.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.32);
    color: #FFFFFF;
    border-radius: 30px;
    padding: 7px 13px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}
.hero h1 {
    color: #FFFFFF;
    font-size: 35px;
    line-height: 1.25;
    margin: 17px 0 10px;
    font-weight: 800;
}
.hero-highlight {
    font-family: 'Audiowide', sans-serif;
    font-size: 32px;
    color: #FFF2A8;
    letter-spacing: .3px;
    text-shadow: 0 3px 14px rgba(42,25,91,.25);
}
.hero p {
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.7;
    margin: 7px 0;
}
.hero-slogan {
    color: #FFF0A6 !important;
    font-weight: 800;
    letter-spacing: 1.4px;
    margin-top: 16px !important;
}

/* ROBOT SCENE - CSS DRAWING */
.robot-panel {
    min-height: 275px;
    height: 100%;
    position: relative;
    overflow: hidden;
    border-radius: 25px;
    background: linear-gradient(150deg, #F0EBFF, #FFFFFF 58%, #E7DEFF);
    border: 1px solid #DDD3FA;
    box-shadow: 0 10px 28px rgba(99,75,170,.12);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    animation: fadeUp 1s ease;
}
.robot-scene {
    position: relative;
    width: 230px;
    height: 205px;
    margin-top: 8px;
}
.robot-head {
    position: absolute;
    width: 76px;
    height: 62px;
    left: 77px;
    top: 15px;
    border-radius: 23px;
    background: linear-gradient(145deg, #FFFFFF, #C9C5E8);
    border: 3px solid #8273C6;
    box-shadow: 0 5px 13px rgba(75,58,145,.18);
    z-index: 4;
}
.robot-face {
    position: absolute;
    inset: 10px 9px;
    border-radius: 15px;
    background: #343052;
}
.robot-eye {
    position: absolute;
    top: 13px;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #A9F3FF;
    box-shadow: 0 0 8px #8BEAFF;
}
.robot-eye.left { left: 14px; }
.robot-eye.right { right: 14px; }
.robot-smile {
    position: absolute;
    left: 27px;
    bottom: 8px;
    width: 13px;
    height: 6px;
    border-bottom: 2px solid #FFC7E9;
    border-radius: 50%;
}
.robot-antenna {
    position: absolute;
    left: 111px;
    top: 1px;
    width: 3px;
    height: 17px;
    background: #8273C6;
    z-index: 3;
}
.robot-antenna:after {
    content: "";
    position: absolute;
    top: -6px;
    left: -4px;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #FFCF75;
    box-shadow: 0 0 10px #FFCF75;
}
.robot-ear {
    position: absolute;
    top: 34px;
    width: 10px;
    height: 24px;
    border-radius: 7px;
    background: #9B8BE0;
    z-index: 5;
}
.robot-ear.left { left: 69px; }
.robot-ear.right { right: 69px; }
.robot-body {
    position: absolute;
    top: 77px;
    left: 88px;
    width: 54px;
    height: 49px;
    border-radius: 17px 17px 12px 12px;
    background: linear-gradient(145deg, #FFFFFF, #C9C5E8);
    border: 3px solid #8273C6;
    z-index: 3;
}
.robot-body-dot {
    position: absolute;
    width: 11px;
    height: 11px;
    left: 18px;
    top: 15px;
    border-radius: 50%;
    background: #9B8BE0;
}
.robot-arm {
    position: absolute;
    top: 91px;
    width: 15px;
    height: 40px;
    border-radius: 10px;
    background: #D6D0F1;
    border: 2px solid #8273C6;
    z-index: 2;
}
.robot-arm.left { left: 75px; transform: rotate(25deg); }
.robot-arm.right { right: 75px; transform: rotate(-28deg); }
.robot-chair-back {
    position: absolute;
    left: 70px;
    top: 70px;
    width: 90px;
    height: 83px;
    border-radius: 28px 28px 12px 12px;
    background: #B9A9F0;
    border: 3px solid #8B79D0;
    z-index: 1;
}
.robot-chair-seat {
    position: absolute;
    left: 62px;
    top: 143px;
    width: 106px;
    height: 14px;
    border-radius: 9px;
    background: #7965C5;
    z-index: 2;
}
.robot-chair-leg {
    position: absolute;
    left: 112px;
    top: 155px;
    width: 7px;
    height: 24px;
    background: #7965C5;
    border-radius: 4px;
}
.robot-desk {
    position: absolute;
    left: 20px;
    top: 130px;
    width: 190px;
    height: 10px;
    border-radius: 8px;
    background: #8C78D4;
    z-index: 6;
}
.robot-desk:after {
    content: "";
    position: absolute;
    left: 18px;
    top: 9px;
    width: 8px;
    height: 44px;
    background: #B7A9E9;
    box-shadow: 145px 0 #B7A9E9;
}
.robot-laptop {
    position: absolute;
    z-index: 7;
    left: 87px;
    top: 103px;
    width: 57px;
    height: 34px;
    border: 4px solid #6255A5;
    border-bottom-width: 6px;
    border-radius: 6px 6px 2px 2px;
    background: linear-gradient(145deg, #383454, #625A91);
}
.robot-laptop:after {
    content: "";
    position: absolute;
    left: -8px;
    bottom: -10px;
    width: 65px;
    height: 5px;
    border-radius: 5px;
    background: #A69AE0;
}
.robot-laptop:before {
    content: "✦";
    position: absolute;
    color: #A9F3FF;
    font-size: 13px;
    left: 19px;
    top: 5px;
}
.robot-caption {
    color: #6655A8;
    font-weight: 800;
    font-size: 13px;
    margin-top: -2px;
}
.float-star {
    position: absolute;
    color: #9A83E8;
    font-size: 20px;
    animation: floatSoft 3s ease-in-out infinite;
}
.float-star.one { left: 23px; top: 35px; }
.float-star.two { right: 25px; top: 52px; animation-delay: .8s; }
.float-star.three { right: 38px; bottom: 28px; animation-delay: 1.3s; }

/* SECTION + CARDS */
.section-title {
    color: #49377F;
    font-size: 23px;
    font-weight: 800;
    margin: 24px 0 14px;
}
.info-card {
    background: linear-gradient(145deg, #FFFFFF, #F5F1FF);
    border: 1px solid #E2DAFA;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 7px 20px rgba(83,65,145,.07);
    animation: fadeUp .6s ease;
}
.info-card h3 {
    color: #57439C;
    font-size: 17px;
}
.info-card p {
    color: #6F6883;
    font-size: 13px;
    line-height: 1.6;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #FFFFFF, #F1ECFF);
    border: 1px solid #E1D9FA;
    border-radius: 17px;
    padding: 15px 17px;
    box-shadow: 0 6px 17px rgba(83,65,145,.07);
}
div[data-testid="stMetricLabel"] {
    color: #71658F !important;
    font-weight: 600;
}
div[data-testid="stMetricValue"] {
    color: #49377F !important;
    font-weight: 800;
}

/* BUTTONS */
.stButton > button {
    color: #FFFFFF !important;
    background: linear-gradient(105deg, #6548C2, #9278E5, #6548C2);
    background-size: 200% 200%;
    animation: gradientMove 7s ease infinite;
    border: 1px solid #8C76DA;
    border-radius: 12px;
    font-weight: 700;
    min-height: 42px;
    box-shadow: 0 5px 13px rgba(93,69,178,.15);
    transition: .25s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 19px rgba(93,69,178,.25);
    border-color: #6A50C4;
}

/* INPUTS */
.stTextInput input, .stTextArea textarea {
    background: #FFFFFF !important;
    color: #30294A !important;
    border: 1px solid #D8CFF3 !important;
    border-radius: 11px !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: #928AA8 !important;
}
.stTextInput label, .stTextArea label, .stRadio label {
    color: #4F456F !important;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: #FFFFFF !important;
    border: 2px dashed #A997E8 !important;
    border-radius: 16px !important;
    padding: 12px !important;
}
[data-testid="stFileUploader"] * {
    color: #514477 !important;
}
[data-testid="stFileUploader"] button {
    background: #7258C9 !important;
    color: #FFFFFF !important;
    border: 1px solid #7258C9 !important;
    border-radius: 9px !important;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 7px;
    background: #F0ECFA;
    border: 1px solid #E1D9F5;
    border-radius: 14px;
    padding: 7px;
}
.stTabs [data-baseweb="tab"] {
    background: #FFFFFF;
    color: #5C527A;
    border-radius: 10px;
    font-weight: 700;
}
.stTabs [aria-selected="true"] {
    background: #7156C8 !important;
    color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    background: #7156C8 !important;
}

/* ALERTS + EXPANDERS */
div[data-testid="stAlert"] {
    border-radius: 12px;
}
[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E2DAF7;
    border-radius: 13px;
}
[data-testid="stExpander"] summary {
    color: #514477 !important;
}

/* PROGRESS + CHART */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #7156C8, #B39CF5);
}
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] {
    background: #FFFFFF;
    border: 1px solid #E8E1F8;
    border-radius: 14px;
    padding: 8px;
}

/* GENERAL TEXT */
.stMarkdown, .stMarkdown p, .stMarkdown li {
    color: #4E4765;
}
h1, h2, h3, h4 {
    color: #493B76;
}
.footer {
    text-align: center;
    padding: 25px 10px 8px;
    margin-top: 32px;
    border-top: 1px solid #E2DAF7;
    color: #81769F;
}
.footer strong {
    font-family: 'Audiowide', sans-serif;
    color: #624BB2;
    font-size: 19px;
}
.small-note {
    color: #82799A;
    font-size: 12px;
}
@media(max-width: 768px) {
    .hero { padding: 23px; }
    .hero h1 { font-size: 28px; }
    .hero-highlight { font-size: 25px; }
    .robot-panel { min-height: 250px; }
}


/* ===== FOCUSBUDDY SIGNATURE AI-LAB MOTION ===== */
@keyframes heroGlow {
    0%, 100% { box-shadow: 0 12px 30px rgba(91,68,171,.20), 0 0 0 rgba(157,126,255,0); }
    50% { box-shadow: 0 16px 38px rgba(91,68,171,.30), 0 0 24px rgba(157,126,255,.28); }
}
@keyframes ambientDrift {
    0%, 100% { background-position: 0% 0%, 100% 35%, 50% 50%; }
    50% { background-position: 14% 18%, 86% 55%, 50% 50%; }
}
@keyframes robotHeadFloat {
    0%, 100% { transform: translateY(0) rotate(-5deg); }
    50% { transform: translateY(-7px) rotate(6deg); }
}
@keyframes robotBlink {
    0%, 43%, 48%, 100% { transform: scaleY(1); }
    45%, 46% { transform: scaleY(.12); }
}
@keyframes robotNod {
    0%, 100% { transform: rotate(0deg); }
    50% { transform: rotate(3deg) translateY(-2px); }
}
@keyframes orbitPulse {
    0%, 100% { opacity: .28; transform: scale(.96) rotate(0deg); }
    50% { opacity: .72; transform: scale(1.04) rotate(8deg); }
}
@keyframes laptopPulse {
    0%, 100% { box-shadow: 0 0 5px rgba(169,243,255,.18); }
    50% { box-shadow: 0 0 17px rgba(89,220,255,.65); }
}
@keyframes buttonShine {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

/* Slowly shifting ambient colour field */
.stApp {
    background-size: 140% 140%, 140% 140%, auto;
    animation: ambientDrift 22s ease-in-out infinite;
}

/* Holographic hero edge and text depth */
.hero {
    isolation: isolate;
    transition: transform .35s ease, box-shadow .35s ease;
}
.hero:hover { transform: translateY(-4px); }
.hero-tag {
    background-image: linear-gradient(110deg, rgba(255,255,255,.10), rgba(255,255,255,.34), rgba(255,255,255,.10));
    background-size: 220% 100%;
    animation: buttonShine 5s linear infinite;
}

/* Robot animation: floating body, blinking eyes and glowing laptop */
.robot-panel {
    position: relative;
    isolation: isolate;
    transition: transform .35s ease, box-shadow .35s ease;
}
.robot-panel::before,
.robot-panel::after {
    content: "";
    position: absolute;
    width: 190px;
    height: 190px;
    left: 50%;
    top: 38%;
    border: 1px solid rgba(139,116,220,.28);
    border-radius: 50%;
    transform: translate(-50%, -50%);
    pointer-events: none;
    z-index: 0;
    animation: orbitPulse 6s ease-in-out infinite;
}
.robot-panel::after {
    width: 225px;
    height: 225px;
    border-style: dashed;
    animation-duration: 9s;
    animation-direction: reverse;
}
.robot-scene { z-index: 2; animation: floatSoft 3.8s ease-in-out infinite; }
.robot-head { transform-origin: 50% 85%; animation: robotNod 4.2s ease-in-out infinite; }
.robot-eye { transform-origin: center; animation: robotBlink 5.2s infinite; }
.robot-eye.right { animation-delay: .12s; }
.robot-antenna:after { animation: glow 2.2s ease-in-out infinite; }
.robot-laptop { animation: laptopPulse 2.8s ease-in-out infinite; }
.robot-caption, .robot-panel .small-note { position: relative; z-index: 3; }
.robot-panel:hover { transform: translateY(-4px); box-shadow: 0 16px 34px rgba(99,75,170,.20); }

/* Interactive hologram cards */
.info-card, div[data-testid="stMetric"] {
    transition: transform .28s ease, box-shadow .28s ease, border-color .28s ease;
}
.info-card:hover, div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #B5A0F1;
    box-shadow: 0 12px 28px rgba(112,82,205,.17);
}
.stButton > button { background-size: 220% 220%; }
.stButton > button:hover { filter: brightness(1.08); }
[data-testid="stFileUploader"] {
    transition: box-shadow .3s ease, border-color .3s ease, transform .3s ease;
}
[data-testid="stFileUploader"]:hover {
    border-color: #7652D6 !important;
    box-shadow: 0 0 0 4px rgba(118,82,214,.08), 0 8px 22px rgba(118,82,214,.12);
}

/* Animated circular learning-progress display */
.progress-ring-wrap { display:flex; justify-content:center; align-items:center; padding:12px 0 20px; }
.progress-ring {
    width:154px; height:154px; border-radius:50%; display:grid; place-items:center;
    background: conic-gradient(#7652D6 var(--progress), #EAE4FA 0);
    box-shadow: 0 0 0 8px rgba(118,82,214,.07), 0 10px 28px rgba(91,68,171,.16);
    animation: ringAppear 1.1s ease both;
}
.progress-ring-inner {
    width:126px; height:126px; border-radius:50%; background:#FBFAFF;
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    border:1px solid #E5DFFC;
}
.progress-ring-value { color:#5134A5; font-size:28px; line-height:1.1; font-weight:800; }
.progress-ring-label { color:#716B86; font-size:11px; font-weight:700; letter-spacing:.6px; margin-top:5px; }
@keyframes ringAppear { from { transform:scale(.82) rotate(-35deg); opacity:.3; } to { transform:scale(1) rotate(0); opacity:1; } }

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; scroll-behavior: auto !important; }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span class="sidebar-robot-icon">🤖</span>
        <h1>FocusBuddy</h1>
        <p>AI POWERED STUDY COMPANION</p>
        <p>Learn • Focus • Achieve</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">🚀 YOUR LEARNING SPACE</div>',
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
        help="Upload a text-based PDF study material."
    )

    if uploaded_file is not None:
        st.success(f"Selected: {uploaded_file.name}")
    else:
        st.info("Choose a PDF to begin.")

    process_button = st.button(
        "✨ Process Document",
        use_container_width=True
    )

    st.markdown("""
    <div style="
        background:linear-gradient(135deg,#6B52BE,#9B86E8);
        padding:17px;
        border-radius:17px;
        text-align:center;
        margin-top:20px;
        box-shadow:0 7px 18px rgba(100,75,180,.16);
        color:white;">
        <div style="font-size:32px;">🏆</div>
        <b style="color:white;">Keep Learning!</b>
        <p style="font-size:12px;color:#F5F1FF;margin-bottom:0;">
            Your success starts here.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<p style='text-align:center;color:#75679F;margin-top:22px;'>💜 Focus • Learn • Grow</p>",
        unsafe_allow_html=True
    )


# =========================================================
# HERO SECTION
# =========================================================
hero_col1, hero_col2 = st.columns([1.8, 1])

with hero_col1:
    st.markdown("""
    <div class="hero">
        <span class="hero-tag">✦ AI POWERED LEARNING</span>
        <h1>
            Welcome to<br>
            <span class="hero-highlight">FocusBuddy</span>
        </h1>
        <p><b>Your intelligent learning companion.</b></p>
        <p>
            Upload your study materials, ask questions,
            generate smart summaries and test your knowledge
            with AI-powered learning tools.
        </p>
        <p class="hero-slogan">DREAM • LEARN • ACHIEVE</p>
    </div>
    """, unsafe_allow_html=True)

with hero_col2:
    st.markdown("""
    <div class="robot-panel">
        <span class="float-star one">✦</span>
        <span class="float-star two">✧</span>
        <span class="float-star three">✦</span>
        <div class="robot-scene">
            <div class="robot-antenna"></div>
            <div class="robot-chair-back"></div>
            <div class="robot-ear left"></div>
            <div class="robot-ear right"></div>
            <div class="robot-head">
                <div class="robot-face">
                    <span class="robot-eye left"></span>
                    <span class="robot-eye right"></span>
                    <span class="robot-smile"></span>
                </div>
            </div>
            <div class="robot-body"><span class="robot-body-dot"></span></div>
            <div class="robot-arm left"></div>
            <div class="robot-arm right"></div>
            <div class="robot-chair-seat"></div>
            <div class="robot-chair-leg"></div>
            <div class="robot-desk"></div>
            <div class="robot-laptop"></div>
        </div>
        <div class="robot-caption">Your AI Study Buddy</div>
        <div class="small-note">Ready to learn with you!</div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# PDF PROCESSING
# =========================================================
if uploaded_file is not None and process_button:
    pdf_document = None

    try:
        pdf_data = uploaded_file.getvalue()
        pdf_document = fitz.open(stream=pdf_data, filetype="pdf")

        extracted_pages = []
        for page_number, page in enumerate(pdf_document, start=1):
            extracted_pages.append({
                "page": page_number,
                "text": page.get_text()
            })

        full_text = "\n".join(
            item["text"] for item in extracted_pages
        )
        chunks = create_chunks(extracted_pages)
        embedding_generator = EmbeddingGenerator()
        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedding_generator.generate_embeddings(texts)
        vector_store = VectorStore()
        vector_store.add_documents(chunks, embeddings)


        if not full_text.strip():
            st.warning(
                "No readable text was found in this PDF. "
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
            clear_quiz_choices()

            st.success("🎉 PDF processed successfully!")
            st.caption(f"File: {uploaded_file.name}")

    except Exception as error:
        st.error(f"PDF Processing Error: {error}")

    finally:
        if pdf_document is not None:
            pdf_document.close()


# =========================================================
# LOAD DOCUMENT DATA
# =========================================================
full_text = st.session_state.full_text
chunks = st.session_state.chunks
extracted_pages = st.session_state.extracted_pages

total_pages = len(extracted_pages)
total_words = len(full_text.split())
total_chunks = len(chunks)


# =========================================================
# LEARNING OVERVIEW
# =========================================================
st.markdown(
    '<div class="section-title">📊 Your Learning Overview</div>',
    unsafe_allow_html=True
)

if full_text.strip():
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("📄 Total Pages", total_pages)
    metric2.metric("📝 Total Words", total_words)
    metric3.metric("🧩 Total Chunks", total_chunks)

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
            <b>Process Document</b> to unlock all learning features.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# AI LEARNING STUDIO
# =========================================================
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


# =========================================================
# CHAT Q&A
# =========================================================
with chat_tab:
    st.subheader("💬 AI Document Assistant")
    st.write("Ask questions based on your uploaded PDF.")

    question = st.text_input(
        "What would you like to know?",
        placeholder="Enter your question here...",
        key="document_question"
    )

    if st.button("🚀 Get Answer", key="get_answer_button"):
        if not full_text.strip():
            st.warning("Please upload and process a PDF first.")
        elif question.strip():
            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()
                embedding_generator = EmbeddingGenerator()
                vector_store = VectorStore()
                query_embedding = embedding_generator.generate_single_embedding(question)
                search_results = vector_store.search_documents(query_embedding, top_k=3)
                retrieved_chunks = search_results["documents"][0]
                retrieved_metadata = search_results["metadatas"][0]
                answer = engine.generate_answer(question, retrieved_chunks)
                source_pages = sorted(set(
                    item["page"] for item in retrieved_metadata
                ))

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
            st.info(", ".join(map(str, st.session_state.source_pages)))
        else:
            st.info("Source page could not be identified.")


# =========================================================
# SUMMARY
# =========================================================
with summary_tab:
    st.subheader("📖 Smart AI Summary")
    st.write(
        "Convert lengthy study materials into easy-to-understand summaries."
    )

    if st.button("✨ Generate Summary", key="generate_summary_button"):
        if not full_text.strip():
            st.warning("Please upload and process a PDF first.")
        else:
            try:
                from qa_engine import QuestionAnswerEngine

                engine = QuestionAnswerEngine()
                st.session_state.summary = engine.generate_summary(full_text)
                st.session_state.summary_generated = True

            except Exception as error:
                st.error(f"Summary Error: {error}")

    if st.session_state.summary:
        st.markdown("### 🌟 Your Study Summary")
        with st.container(border=True):
            st.markdown(st.session_state.summary)


# =========================================================
# QUIZ
# =========================================================
with quiz_tab:
    st.subheader("📝 AI Quiz Challenge")
    st.write("Test your understanding with AI-generated questions.")

    if st.button("🎯 Generate Quiz", key="generate_quiz_button"):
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
                    clear_quiz_choices()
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
                format_func=lambda key, opts=options: f"{key}) {opts[key]}",
                key=f"quiz_choice_{i}",
                disabled=st.session_state.quiz_submitted
            )

            if st.session_state.quiz_submitted:
                selected = st.session_state.get(f"quiz_choice_{i}")
                correct = item["answer"]

                if answer_is_correct(selected, correct, options):
                    st.success("✅ Correct Answer!")
                else:
                    correct_key = str(correct).strip().upper()
                    correct_text = options.get(correct_key, correct)
                    st.error("❌ Incorrect Answer")
                    st.info(f"Correct Answer: {correct_key}) {correct_text}")

        if not st.session_state.quiz_submitted:
            if st.button("🏆 Submit Quiz", key="submit_quiz_button"):
                score = 0

                for i, item in enumerate(quiz_data):
                    selected = st.session_state.get(f"quiz_choice_{i}")
                    if answer_is_correct(
                        selected, item["answer"], item["options"]
                    ):
                        score += 1

                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True
                st.rerun()

        if st.session_state.quiz_submitted:
            total = len(quiz_data)
            score = st.session_state.quiz_score or 0
            percentage = score / total * 100 if total else 0

            st.markdown("### 🏆 Your Quiz Result")
            result1, result2, result3 = st.columns(3)
            result1.metric("Correct Answers", score)
            result2.metric("Total Questions", total)
            result3.metric("Percentage", f"{percentage:.1f}%")

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("🌟 Excellent! Great performance!")
            elif percentage >= 50:
                st.info("👏 Good effort! Keep practising.")
            else:
                st.warning("💪 Keep learning. You can improve!")

            if st.button("🔄 Generate New Quiz", key="new_quiz_button"):
                clear_quiz_choices()
                st.session_state.quiz_data = None
                st.session_state.quiz_score = None
                st.session_state.quiz_submitted = False
                st.rerun()


# =========================================================
# PROGRESS DASHBOARD
# =========================================================
with progress_tab:
    st.subheader("📈 Your Learning Progress")

    pdf_done = int(bool(full_text.strip()))
    qna_done = int(st.session_state.qna_count > 0)
    summary_done = int(st.session_state.summary_generated)
    quiz_done = int(st.session_state.quiz_submitted)

    completed = pdf_done + qna_done + summary_done + quiz_done
    progress_percentage = completed / 4 * 100

    progress1, progress2, progress3 = st.columns(3)
    progress1.metric("📚 Topics Covered", total_chunks)
    progress2.metric("📄 Pages Studied", total_pages)
    progress3.metric(
        "📝 Quiz Questions",
        len(st.session_state.quiz_data or [])
    )

    st.markdown("### 🌟 Overall Learning Progress")
    st.markdown(
        f"<h2 style='color:#7156C8;'>{progress_percentage:.0f}% Completed</h2>",
        unsafe_allow_html=True
    )
    st.markdown(
        f"""<div class="progress-ring-wrap">
        <div class="progress-ring" style="--progress:{progress_percentage}%">
            <div class="progress-ring-inner">
                <div class="progress-ring-value">{progress_percentage:.0f}%</div>
                <div class="progress-ring-label">LEARNING GOAL</div>
            </div>
        </div>
        </div>""",
        unsafe_allow_html=True
    )
    st.progress(progress_percentage / 100)

    st.markdown("### 📊 Learning Activity")
    activity_data = {
        "Activity": ["PDF", "Q&A", "Summary", "Quiz"],
        "Completion": [
            pdf_done * 100,
            qna_done * 100,
            summary_done * 100,
            quiz_done * 100
        ]
    }
    st.bar_chart(
        activity_data,
        x="Activity",
        y="Completion",
        height=190
    )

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
        score_col, percent_col = st.columns(2)
        score_col.metric("Quiz Score", f"{score}/{total}")
        percent_col.metric("Percentage", f"{percentage:.1f}%")

    st.markdown("""
    <div class="info-card">
        <h3>💜 Keep Going!</h3>
        <p>
            Every question you ask and every topic you study
            takes you one step closer to your learning goals.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# FOOTER
# =========================================================
st.markdown("""
<div class="footer">
    <strong>🤖 FocusBuddy</strong>
    <p>AI StudyMate | Learn • Focus • Achieve</p>
    <p>© 2026 | Powered by AI</p>
</div>
""", unsafe_allow_html=True)
