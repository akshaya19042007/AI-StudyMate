import streamlit as st


def display_learning_modules():

    st.header("🎓 Learning Modules")

    tab1, tab2, tab3 = st.tabs([
        "📖 Summary",
        "📝 Quiz",
        "🗂️ Flashcards"
    ])

    with tab1:
        st.subheader("Study Summary")
        st.write("Generate easy-to-understand summaries from study materials.")

    with tab2:
        st.subheader("Practice Quiz")
        st.write("Test your understanding of uploaded study materials.")

    with tab3:
        st.subheader("Flashcards")
        st.write("Revise important concepts using flashcards.")


def create_flashcard(question, answer):

    return {
        "question": question,
        "answer": answer
    }


def check_quiz_answer(user_answer, correct_answer):

    return user_answer.strip().lower() == correct_answer.strip().lower()
