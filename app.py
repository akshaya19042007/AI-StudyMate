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


# Future Learning Modules
st.divider()

st.header("🎓 Learning Modules")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("💬 Document Q&A")
    st.write("Ask questions based on your study materials.")

with col2:
    st.subheader("📖 Summaries")
    st.write("Generate easy-to-understand study summaries.")

with col3:
    st.subheader("📝 Quizzes & Flashcards")
    st.write("Practice and revise important concepts.")


st.divider()

st.caption("AI StudyMate | Learn Smarter, Study Better.")
