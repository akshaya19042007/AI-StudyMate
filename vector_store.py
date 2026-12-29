import chromadb


class VectorStore:

    def __init__(self, collection_name="study_documents"):

        self.client = chromadb.PersistentClient(path="chromadb")

        self.collection = self.client.get_or_create_collection(
            name=collection_name
        )

    def add_documents(self, chunks, embeddings):

        for index, chunk in enumerate(chunks):

            self.collection.add(
                ids=[str(index)],
                documents=[chunk["text"]],
                embeddings=[embeddings[index]],
                metadatas=[{"page": chunk["page"]}]
            )

    def search_documents(self, query_embedding, top_k=3):

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results

