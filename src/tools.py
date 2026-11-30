from __future__ import annotations
import json
import pandas as pd

class MenuTools:
    def __init__(self, menu: pd.DataFrame):
        self.menu = menu
        self.orders = []

    def search_menu(self, keyword: str = ""):
        text = self.menu.astype(str).agg(" ".join, axis=1).str.lower()
        mask = text.str.contains(keyword.lower(), na=False) if keyword else True
        rows = self.menu[mask].copy()
        return rows[["name", "category", "price", "taste", "temperature", "available"]].to_dict("records")

    def check_availability(self, menu_name: str):
        rows = self.menu[self.menu["name"].str.lower() == menu_name.lower()]
        if rows.empty:
            return {"found": False, "message": "Menu tidak ditemukan."}
        row = rows.iloc[0]
        return {"found": True, "name": row["name"], "available": bool(row["available"]), "price": int(row["price"])}

    def create_order(self, menu_name: str, quantity: int):
        rows = self.menu[self.menu["name"].str.lower() == menu_name.lower()]
        if rows.empty:
            return {"success": False, "message": "Menu tidak ditemukan."}
        row = rows.iloc[0]
        if not bool(row["available"]):
            return {"success": False, "message": "Menu sedang tidak tersedia."}
        quantity = max(1, min(int(quantity), 10))
        total = int(row["price"]) * quantity
        order = {"menu": row["name"], "quantity": quantity, "total": total}
        self.orders.append(order)
        return {"success": True, **order}

    def execute(self, name: str, arguments: dict):
        if name == "search_menu":
            return self.search_menu(arguments.get("keyword", ""))
        if name == "check_availability":
            return self.check_availability(arguments["menu_name"])
        if name == "create_order":
            return self.create_order(arguments["menu_name"], arguments["quantity"])
        return {"error": "Tool tidak dikenal."}


def tool_schemas():
    return [
        {
            "type": "function",
            "name": "search_menu",
            "description": "Mencari menu berdasarkan kata kunci.",
            "parameters": {
                "type": "object",
                "properties": {"keyword": {"type": "string"}},
                "required": ["keyword"],
                "additionalProperties": False,
            },
            "strict": True,
        },
        {
            "type": "function",
            "name": "check_availability",
            "description": "Memeriksa apakah satu menu tersedia dan harganya.",
            "parameters": {
                "type": "object",
                "properties": {"menu_name": {"type": "string"}},
                "required": ["menu_name"],
                "additionalProperties": False,
            },
            "strict": True,
        },
        {
            "type": "function",
            "name": "create_order",
            "description": "Membuat pesanan setelah pengguna memberikan konfirmasi eksplisit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "menu_name": {"type": "string"},
                    "quantity": {"type": "integer", "minimum": 1, "maximum": 10},
                },
                "required": ["menu_name", "quantity"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    ]
