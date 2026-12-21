# AI StudyMate – System Architecture

## Architecture Diagram

```mermaid
flowchart TD
    A[Student / User] --> B[Streamlit User Interface]
    B --> C[PDF Upload]
    C --> D[PDF Text Extraction]
    D --> E[Text Chunking]
    E --> F[Embedding Generation]
    F --> G[ChromaDB Vector Storage]
    H[User Question] --> I[Question Embedding]
    I --> J[Similarity Search]
    G --> J
    J --> K[Relevant Document Retrieval]
    K --> L[OpenAI Question Answering]
    L --> M[Answer Display]
    M --> N[Learning Modules]
    N --> O[Quiz and Flashcards]
    O --> P[SQLite Progress Tracking]
```

## Architecture Description

1. **User Interface:** Students interact with the application using Streamlit.
2. **PDF Processing:** Uploaded PDF documents are processed using PyMuPDF.
3. **Text Chunking:** Extracted text is divided into smaller sections.
4. **Embedding Generation:** Sentence Transformers converts text into numerical vectors.
5. **Vector Storage:** ChromaDB stores document chunks and their embeddings.
6. **Information Retrieval:** Relevant document sections are retrieved for user questions.
7. **AI Question Answering:** OpenAI generates answers using retrieved document context.
8. **Learning Modules:** Students can use summaries, quizzes and flashcards.
9. **Progress Tracking:** SQLite stores quiz results and learning progress.
