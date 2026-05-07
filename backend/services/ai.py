import os


def _combo_text(combo: dict | None) -> str:
    if not combo:
        return "No combo available"
    names = " + ".join(item["name"] for item in combo["items"])
    return f"{names} for Rs.{combo['total']} ({combo.get('healthLabel', 'choice')})"


def fallback_explanation(shop: dict, budget: int, recommendations: dict) -> str:
    healthy = _combo_text(recommendations.get("healthyChoice"))
    best = _combo_text(recommendations.get("bestTaste"))
    saver = _combo_text(recommendations.get("budgetSaver"))
    treat = _combo_text(recommendations.get("treatChoice"))
    return (
        f"For {shop['name']} with a Rs.{budget} budget, healthier pick is {healthy}. "
        f"Best taste is {best}. Budget saver is {saver}. Full flavor pick is {treat}."
    )


def gemini_status() -> dict:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    return {
        "configured": bool(api_key),
        "keyLength": len(api_key),
        "model": model_name,
        "sdkInstalled": _is_gemini_sdk_installed(),
    }


def _is_gemini_sdk_installed() -> bool:
    try:
        import google.generativeai  # noqa: F401
    except Exception:
        return False
    return True


def explain_with_gemini(shop: dict, budget: int, recommendations: dict) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    if not api_key:
        return fallback_explanation(shop, budget, recommendations)

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        prompt = (
            "Explain these shopping recommendations in simple friendly language. "
            "Keep it under 95 words. Use rupee amounts. Mention why AI helps here, which choice is healthier, and which is the fuller flavor pick. "
            "Do not give medical advice. "
            f"Shop: {shop['name']} ({shop['category']}). Budget: Rs.{budget}. "
            f"Reason to use AI: {shop.get('whyUseAI', 'It compares budget, health, and taste tradeoffs quickly')}. "
            f"Healthy Choice: {_combo_text(recommendations.get('healthyChoice'))}. "
            f"Best Taste: {_combo_text(recommendations.get('bestTaste'))}. "
            f"Budget Saver: {_combo_text(recommendations.get('budgetSaver'))}. "
            f"Balanced: {_combo_text(recommendations.get('balanced'))}. "
            f"Full Flavor Pick: {_combo_text(recommendations.get('treatChoice'))}."
        )
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return fallback_explanation(shop, budget, recommendations)
