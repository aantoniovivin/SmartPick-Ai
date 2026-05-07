import json
from pathlib import Path


TIRUNELVELI_CITY = "tirunelveli"

DEFAULT_MENUS = {
    "bakery": [
        {"name": "Puff", "price": 25, "tasteScore": 8, "valueScore": 8},
        {"name": "Cake Slice", "price": 50, "tasteScore": 9, "valueScore": 7},
        {"name": "Tea", "price": 15, "tasteScore": 6, "valueScore": 9},
    ],
    "theatre": [
        {"name": "Popcorn", "price": 120, "tasteScore": 8, "valueScore": 5},
        {"name": "Coke", "price": 90, "tasteScore": 7, "valueScore": 5},
        {"name": "Nachos", "price": 160, "tasteScore": 9, "valueScore": 4},
    ],
    "restaurant": [
        {"name": "Biryani", "price": 150, "tasteScore": 9, "valueScore": 8},
        {"name": "Burger", "price": 100, "tasteScore": 7, "valueScore": 7},
        {"name": "Juice", "price": 40, "tasteScore": 7, "valueScore": 9},
    ],
    "mall": [
        {"name": "Cotton T-Shirt", "price": 299, "tasteScore": 7, "valueScore": 8, "healthScore": 7},
        {"name": "Budget Earphones", "price": 399, "tasteScore": 8, "valueScore": 8, "healthScore": 6},
        {"name": "Cafe Cold Coffee", "price": 120, "tasteScore": 8, "valueScore": 6, "healthScore": 4},
    ],
}


def load_shops(data_path: Path) -> list[dict]:
    with data_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def is_tirunelveli_shop(shop: dict) -> bool:
    return (
        shop.get("city", "").strip().lower() == TIRUNELVELI_CITY
        and shop.get("state", "").strip().lower() == "tamil nadu"
        and shop.get("country", "").strip().lower() == "india"
    )


def get_tirunelveli_shops(data_path: Path) -> list[dict]:
    return [shop for shop in load_shops(data_path) if is_tirunelveli_shop(shop)]


def get_shop_by_id(data_path: Path, shop_id: str) -> dict | None:
    for shop in get_tirunelveli_shops(data_path):
        if shop.get("id") == shop_id:
            return shop
    return None


def resolve_menu(shop: dict) -> list[dict]:
    menu = shop.get("menu") or []
    if menu:
        return menu
    return DEFAULT_MENUS.get(shop.get("category"), [])


def public_shop(shop: dict) -> dict:
    menu = resolve_menu(shop)
    return {
        "id": shop["id"],
        "name": shop["name"],
        "category": shop["category"],
        "city": shop["city"],
        "state": shop["state"],
        "area": shop.get("area", ""),
        "rating": shop.get("rating"),
        "priceBand": shop.get("priceBand", ""),
        "summary": shop.get("summary", ""),
        "whyUseAI": shop.get("whyUseAI", ""),
        "popularFor": shop.get("popularFor", []),
        "menuAvailable": bool(shop.get("menu")),
        "menu": menu,
    }
