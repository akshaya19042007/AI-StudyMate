import unittest
from pdf_processor import create_text_chunks


class TestPDFProcessor(unittest.TestCase):

    def test_create_text_chunks(self):
        pages = [
            {
                "page": 1,
                "text": "Artificial Intelligence is a branch of computer science."
            }
        ]

        chunks = create_text_chunks(pages, chunk_size=20)

        self.assertGreater(len(chunks), 0)
        self.assertEqual(chunks[0]["page"], 1)

    def test_empty_pages(self):
        chunks = create_text_chunks([])
        self.assertEqual(chunks, [])


if __name__ == "__main__":
    unittest.main()
