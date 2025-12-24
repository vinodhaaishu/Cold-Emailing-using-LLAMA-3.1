import pandas as pd
import chromadb
import uuid


class Portfolio:
    def __init__(self, file_path=r"C:\Users\kavya\Desktop\email_generator\data\my_portfolio.csv"):
        self.file_path = file_path
        self.data = pd.read_csv(file_path)

        # Persistent vector DB
        self.chroma_client = chromadb.PersistentClient(path="vectorstore")
        self.collection = self.chroma_client.get_or_create_collection(name="portfolio")

    def load_portfolio(self):
        """Load portfolio data into ChromaDB if it's empty."""
        if not self.collection.count():
            for _, row in self.data.iterrows():
                self.collection.add(
                    documents=[str(row["Techstack"])],
                    metadatas={"links": str(row["Links"])},
                    ids=[str(uuid.uuid4())]
                )

    def query_links(self, skills):
        """Query ChromaDB for portfolio links related to given skills."""
        if not skills:
            return []

        result = self.collection.query(query_texts=skills, n_results=2)
        metadatas = result.get("metadatas", [])

        links = []
        for group in metadatas:  # group = list of metadata dicts
            for item in group:
                if isinstance(item, dict) and "links" in item:
                    links.append(item["links"])

        return links
