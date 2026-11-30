from __future__ import annotations
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

class MenuRetriever:
    """Lightweight local vector retrieval for the menu knowledge base.

    This keeps the capstone runnable locally without a paid vector database.
    The retrieved chunks are injected into the generation prompt (RAG).
    """
    def __init__(self, menu: pd.DataFrame):
        self.menu = menu.reset_index(drop=True).copy()
        self.menu["document"] = self.menu.apply(self._row_to_text, axis=1)
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        self.matrix = self.vectorizer.fit_transform(self.menu["document"])

    @staticmethod
    def _row_to_text(row) -> str:
        return (
            f"{row['name']}. Kategori: {row['category']}. "
            f"Harga: {int(row['price'])} rupiah. Rasa: {row['taste']}. "
            f"Suhu: {row['temperature']}. Deskripsi: {row['description']}. "
            f"Tersedia: {row['available']}."
        )

    def retrieve(self, query: str, k: int = 4):
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix)[0]
        # Lightweight constraint-aware reranking for common price requests.
        m = re.search(r"(?:di bawah|dibawah|kurang dari|maksimal)\s*(?:rp\s*)?(\d+(?:[.,]\d+)?)", query.lower())
        if m:
            limit = int(float(m.group(1).replace(".", "").replace(",", "")))
            prices = self.menu["price"].astype(int).to_numpy()
            scores = scores + ((prices <= limit) * 0.15)
        order = scores.argsort()[::-1][:k]
        results = []
        for idx in order:
            row = self.menu.iloc[int(idx)]
            results.append({
                "name": row["name"],
                "category": row["category"],
                "price": int(row["price"]),
                "taste": row["taste"],
                "temperature": row["temperature"],
                "description": row["description"],
                "available": bool(row["available"]),
                "score": float(scores[idx]),
            })
        return results
