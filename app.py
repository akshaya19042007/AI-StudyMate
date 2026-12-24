import streamlit as st
import fitz


# Page Configuration
st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide"
)


# Application Title
st.title("📚 AI StudyMate")
st.subheader("Document Q&A and Learning Companion")

st.write(
    "Upload your study materials and learn smarter "
    "with AI-powered learning support."
)

st.divider()


# PDF Upload
st.header("📄 Upload Study Material")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)


# Text Chunking Function
def create_chunks(text, chunk_size=500):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


# PDF Processing
full_text =""
chunks = []
if uploaded_file is not None:

    try:
        pdf_data = uploaded_file.getvalue()
        pdf_document = fitz.open(stream=pdf_data, filetype="pdf")

        st.success("PDF uploaded successfully!")

        st.write("File Name:", uploaded_file.name)
        st.write("Total Pages:", len(pdf_document))

        extracted_pages = []

        for page_number, page in enumerate(pdf_document, start=1):

            page_text = page.get_text()

            extracted_pages.append({
                "page": page_number,
                "text": page_text
            })

        full_text = "\n".join(
            item["text"] for item in extracted_pages
        )

        st.divider()

        # Extracted Text
        st.header("📝 Extracted Document Text")

        if full_text.strip():

            st.text_area(
                "PDF Content",
                full_text,
                height=250
            )

            # Create Chunks
            chunks = create_chunks(full_text)

            st.header("🔍 Document Processing Results")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Pages", len(pdf_document))
            col2.metric("Total Words", len(full_text.split()))
            col3.metric("Total Chunks", len(chunks))

            st.subheader("Text Chunks")

            for index, chunk in enumerate(chunks, start=1):

                with st.expander(f"Chunk {index}"):

                    st.write(chunk)

            st.success("PDF processing completed successfully!")

        else:

            st.warning(
                "No readable text found in this PDF. "
                "It may contain scanned pages."
            )

        pdf_document.close()

    except Exception as error:

        st.error(f"Error processing PDF: {error}")


else:

    st.info("Please upload a PDF document to get started.")


# Learning Modules
st.divider()
st.header("🎓 Learning Modules")

if full_text.strip():

    st.subheader("💬 Document Q&A")

    question = st.text_input("Ask a question from your PDF")

    if st.button("Get Answer"):
        if question.strip():
            from qa_engine import QuestionAnswerEngine

            try:
                engine = QuestionAnswerEngine()
                answer = engine.generate_answer(question, chunks[:5])
                st.write("### Answer")
                st.write(answer)

            except Exception as error:
                st.error(f"Error: {error}")
        else:
            st.warning("Please enter a question.")
    st.divider()
    st.subheader("📖 AI Study Summary")

    if st.button("Generate Summary"):
        try:
            from qa_engine import QuestionAnswerEngine

            engine = QuestionAnswerEngine()
            summary = engine.generate_summary(full_text)

            st.write("### Your Study Summary")
            st.write(summary)

        except Exception as error:
            st.error(f"Summary Error: {error}")
    st.divider()
    st.subheader("📝 AI Quiz Generator")

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = None

    if st.button("Generate Quiz"):
        try:
            from qa_engine import QuestionAnswerEngine

            engine = QuestionAnswerEngine()
            st.session_state.quiz_data = engine.generate_quiz(full_text)

        except Exception as error:
            st.error(f"Quiz Error: {error}")

    if st.session_state.quiz_data:
        for i, item in enumerate(st.session_state.quiz_data):
            st.write(f"**Q{i+1}. {item['question']}**")

            st.radio(
                "Choose your answer",
                options=list(item["options"].keys()),
                format_func=lambda key, opts=item["options"]: f"{key}) {opts[key]}",
                key=f"quiz_answer_{i}"
            )

        if st.button("Submit Quiz"):
            score = 0

            for i, item in enumerate(st.session_state.quiz_data):
                selected = st.session_state.get(f"quiz_answer_{i}")

                if selected == item["answer"]:
                    score += 1

            st.success(f"Your Score: {score}/{len(st.session_state.quiz_data)}")
             
            for i, item in enumerate(st.session_state.quiz_data):
                selected = st.session_state.get(f"quiz_answer_{i}")
                correct = item["answer"]

                if selected == correct:
                    st.write(f"Q{i+1}: ✅ Correct")
                else:
                    st.write(f"Q{i+1}: ❌ Incorrect")

                st.info(
                    f"Correct Answer: {correct}) {item['options'][correct]}"
                )

    

else:
    st.info("Upload a PDF to use the learning modules.")

st.divider()
st.caption("AI StudyMate | Learn Smarter, Study Better.")
