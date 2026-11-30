from src.data import load_menu
from src.evaluation import retrieval_accuracy

score, details = retrieval_accuracy(load_menu())
print(f"Retrieval Hit@3: {score:.0%}")
for row in details:
    print(row)
