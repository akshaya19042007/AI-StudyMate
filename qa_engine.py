import os
from openai import OpenAI


class QuestionAnswerEngine:

    def __init__(self, model="gpt-4o-mini"):

        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )

        self.model = model

    def generate_answer(self, question, retrieved_documents):

        if not retrieved_documents:
            return "The answer is not available in the uploaded documents."

        context = "\n\n".join(retrieved_documents)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer questions only using the provided context. "
                        "If the answer is not present, say it is not "
                        "available in the uploaded documents."
                    )
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {question}"
                }
            ],
            temperature=0.2
        )

        return response.choices[0].message.content
