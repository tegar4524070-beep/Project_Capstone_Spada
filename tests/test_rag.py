from src.data import load_menu
from src.rag import MenuRetriever

def test_retrieval_returns_menu_items():
    r = MenuRetriever(load_menu())
    result = r.retrieve("kopi dingin creamy", k=4)
    assert result
    assert any(x["name"] == "Iced Latte" for x in result)
