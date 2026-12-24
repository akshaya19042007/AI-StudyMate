import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()


class QuestionAnswerEngine:

    def __init__(self, model="gemini-3.5-flash-lite"):
        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )
        self.model = model

    def generate_answer(self, question, retrieved_documents):

        if not retrieved_documents:
            return "Answer not found in uploaded documents."

        context = "\n\n".join(retrieved_documents)

        prompt = f"""
        Answer only using the provided document context.
        If the answer is not available, say so.

        Context:
        {context}

        Question:
        {question}
        """

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text
    def generate_summary(self, document_text):

        if not document_text.strip():
            return "No document content available."

        prompt = f"""
        Create a simple and clear study summary
        using only the following document.

        Include:
        1. Main topics
        2. Important points
        3. Key definitions
        4. Short conclusion

        Document:
        {document_text[:12000]}
        """

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text
    def generate_quiz(self, document_text):

        prompt = f"""
        Create exactly 5 MCQ questions from this document.

        Return ONLY valid JSON in this format:
        [
          {{
            "question": "Question text",
            "options": {{
              "A": "Option A",
              "B": "Option B",
              "C": "Option C",
              "D": "Option D"
            }},
            "answer": "B"
          }}
        ]

        Do not include markdown or explanations.

        Document:
        {document_text[:12000]}
        """

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return json.loads(response.text)