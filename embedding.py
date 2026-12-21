from sentence_transformers import SentenceTransformer


class EmbeddingGenerator:

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def generate_embeddings(self, texts):

        if not texts:
            return []

        embeddings = self.model.encode(texts)

        return embeddings.tolist()

    def generate_single_embedding(self, text):

        embedding = self.model.encode([text])

        return embedding[0].tolist()

