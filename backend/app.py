from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from services.ai import explain_with_gemini, gemini_status
from services.recommendations import categorize_recommendations
from services.shops import (
    get_shop_by_id,
    get_tirunelveli_shops,
    public_shop,
    resolve_menu,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "shops.json"
SUPPORTED_BUDGETS = {50, 100, 150, 250, 500, 750, 1000}


def create_app() -> Flask:
    load_dotenv(BASE_DIR / ".env")

    app = Flask(__name__)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": "*"
            }
        }
    )

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "location": "Tirunelveli",
            "gemini": gemini_status(),
        })

    @app.get("/api/gemini/status")
    def gemini_config_status():
        return jsonify(gemini_status())

    @app.get("/api/shops")
    def shops():
        tirunelveli_shops = get_tirunelveli_shops(DATA_PATH)

        return jsonify([
            public_shop(shop)
            for shop in tirunelveli_shops
        ])

    @app.get("/api/shops/<shop_id>")
    def shop_detail(shop_id: str):
        shop = get_shop_by_id(DATA_PATH, shop_id)

        if not shop:
            return jsonify({
                "error": "Shop not found in Tirunelveli"
            }), 404

        return jsonify(public_shop(shop))

    @app.post("/api/recommendations")
    def recommendations():
        payload = request.get_json(silent=True) or {}

        shop_id = payload.get("shopId")
        try:
            budget = int(payload.get("budget", 0))
        except (TypeError, ValueError):
            return jsonify({
                "error": "Budget must be one of Rs.50, Rs.100, Rs.150, Rs.250, Rs.500, Rs.750, Rs.1000"
            }), 400

        if budget not in SUPPORTED_BUDGETS:
            return jsonify({
                "error": "Budget must be one of Rs.50, Rs.100, Rs.150, Rs.250, Rs.500, Rs.750, Rs.1000"
            }), 400

        shop = get_shop_by_id(DATA_PATH, shop_id)

        if not shop:
            return jsonify({
                "error": "Shop not found in Tirunelveli"
            }), 404

        menu = resolve_menu(shop)

        result = categorize_recommendations(menu, budget)

        explanation = explain_with_gemini(
            public_shop(shop),
            budget,
            result["recommendations"]
        )

        return jsonify({
            "shop": public_shop(shop),
            "budget": budget,
            "recommendations": result["recommendations"],
            "allCombinations": result["allCombinations"],
            "explanation": explanation,
        })

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
