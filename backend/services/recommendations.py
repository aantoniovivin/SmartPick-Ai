from itertools import combinations


HEALTHY_KEYWORDS = {
    "fruit",
    "juice",
    "lime",
    "lemon",
    "veg",
    "salad",
    "idli",
    "dosa",
    "hand sanitizer",
    "notebook",
    "reusable",
    "tea",
    "tote",
    "water",
}

LIMIT_KEYWORDS = {
    "cake",
    "black forest",
    "coke",
    "popcorn",
    "nachos",
    "samosa",
    "puff",
    "roll",
    "burger",
    "biryani",
    "fries",
    "chocolate",
    "coffee",
    "donut",
}

MAX_COMBO_SIZE = 5
MAX_RETURNED_COMBOS = 300


def enrich_item(item: dict) -> dict:
    name = item["name"]
    lowered = name.lower()
    health_score = int(item.get("healthScore", 6))

    if any(keyword in lowered for keyword in HEALTHY_KEYWORDS):
        health_score += 2

    if any(keyword in lowered for keyword in LIMIT_KEYWORDS):
        health_score -= 2

    health_score = max(1, min(10, health_score))

    if health_score >= 8:
        label = "Healthy"
        note = "lighter choice"
    elif health_score >= 5:
        label = "Okay"
        note = "fine in moderation"
    else:
        label = "Treat"
        note = "less healthy"

    return {
        "name": name,
        "price": int(item["price"]),
        "healthScore": health_score,
        "healthLabel": label,
        "healthNote": note,
        "details": item.get("details", ""),
        "ingredients": item.get("ingredients", []),
        "bestFor": item.get("bestFor", ""),
        "caution": item.get("caution", ""),
        "tags": item.get("tags", []),
    }


def combo_signature(combo: dict | None) -> tuple:
    if not combo:
        return ()
    return tuple(sorted(item["name"] for item in combo["items"]))


def combo_health_label(score: float) -> str:
    if score >= 7.5:
        return "Healthier choice"
    if score >= 5:
        return "Moderate choice"
    return "Treat choice"


def generate_combinations(menu: list[dict], budget: int) -> list[dict]:
    results = []
    normalized_menu = [item for item in menu if 0 < int(item.get("price", 0)) <= budget]

    for size in range(1, min(len(normalized_menu), MAX_COMBO_SIZE) + 1):
        for combo_items in combinations(normalized_menu, size):
            total = sum(int(item["price"]) for item in combo_items)
            if total <= budget:
                taste = sum(int(item.get("tasteScore", 5)) for item in combo_items)
                value = sum(int(item.get("valueScore", 5)) for item in combo_items)
                health = sum(enrich_item(item)["healthScore"] for item in combo_items)
                health_average = round(health / len(combo_items), 1)
                results.append(
                    {
                        "items": [
                            enrich_item(item)
                            for item in combo_items
                        ],
                        "total": total,
                        "remaining": budget - total,
                        "tasteScore": taste,
                        "valueScore": value,
                        "healthScore": health_average,
                        "healthLabel": combo_health_label(health_average),
                        "itemCount": len(combo_items),
                    }
                )

    return sorted(results, key=lambda combo: (combo["total"], -combo["healthScore"], combo["tasteScore"]))


def _pick_best_taste(combos: list[dict], budget: int) -> dict:
    return max(
        combos,
        key=lambda combo: (
            combo["total"] / budget,
            combo["tasteScore"],
            combo["itemCount"],
        ),
    )


def _pick_healthy_choice(combos: list[dict], budget: int) -> dict:
    return max(
        combos,
        key=lambda combo: (
            combo["healthScore"],
            combo["valueScore"],
            combo["total"] / budget,
            combo["tasteScore"],
        ),
    )


def _pick_budget_saver(combos: list[dict]) -> dict:
    return min(
        combos,
        key=lambda combo: (
            combo["total"],
            -combo["valueScore"],
            -combo["tasteScore"],
        ),
    )


def _pick_balanced(combos: list[dict], budget: int) -> dict:
    return max(
        combos,
        key=lambda combo: (
            combo["valueScore"] + combo["tasteScore"],
            combo["itemCount"],
            -abs((budget * 0.75) - combo["total"]),
        ),
    )


def _pick_treat_choice(combos: list[dict], budget: int) -> dict:
    return max(
        combos,
        key=lambda combo: (
            combo["tasteScore"],
            combo["total"] / budget,
            -combo["healthScore"],
            combo["itemCount"],
        ),
    )


def _pick_distinct(combos: list[dict], picker, used: set[tuple], *args) -> dict | None:
    available = [combo for combo in combos if combo_signature(combo) not in used]

    if not available:
        return None

    picked = picker(available, *args)
    used.add(combo_signature(picked))
    return picked


def categorize_recommendations(menu: list[dict], budget: int) -> dict:
    combos = generate_combinations(menu, budget)

    if not combos:
        return {
            "allCombinations": [],
            "recommendations": {
                "healthyChoice": None,
                "bestTaste": None,
                "budgetSaver": None,
                "balanced": None,
                "treatChoice": None,
            },
        }

    used = set()
    healthy_choice = _pick_distinct(combos, _pick_healthy_choice, used, budget)
    best_taste = _pick_distinct(combos, _pick_best_taste, used, budget)
    budget_saver = _pick_distinct(combos, _pick_budget_saver, used)
    balanced = _pick_distinct(combos, _pick_balanced, used, budget)
    treat_choice = _pick_distinct(combos, _pick_treat_choice, used, budget)

    return {
        "allCombinations": combos[:MAX_RETURNED_COMBOS],
        "recommendations": {
            "healthyChoice": healthy_choice,
            "bestTaste": best_taste,
            "budgetSaver": budget_saver,
            "balanced": balanced,
            "treatChoice": treat_choice,
        },
    }
