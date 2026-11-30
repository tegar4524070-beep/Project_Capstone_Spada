from __future__ import annotations
from .rag import MenuRetriever

TEST_CASES = [
    {"query": "kopi dingin creamy tidak terlalu pahit", "expected": "Iced Latte"},
    {"query": "minuman manis dingin", "expected": "Caramel Macchiato"},
    {"query": "teh hangat lemon", "expected": "Hot Lemon Tea"},
    {"query": "non coffee dingin", "expected": "Chocolate Frappe"},
    {"query": "kopi di bawah 30000", "expected": "Americano"},
]

def retrieval_accuracy(menu):
    r = MenuRetriever(menu)
    hits = 0
    details = []
    for case in TEST_CASES:
        results = r.retrieve(case["query"], k=3)
        names = [x["name"] for x in results]
        hit = case["expected"] in names
        hits += int(hit)
        details.append({**case, "retrieved": names, "hit": hit})
    return hits / len(TEST_CASES), details
