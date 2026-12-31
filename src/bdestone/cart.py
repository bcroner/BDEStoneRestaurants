import math
from typing import Any
from .ingredients import AISLES, DAIRY_FREE_SUBS, GLUTEN_FREE_SUBS, label, lookup

RETAILER_CONFIG = {
    "erewhon": {"store_name": "Erewhon Market", "tier": "Organic / Pasture-Raised / Biodynamic", "price_multiplier": 1.35},
    "whole_foods": {"store_name": "Whole Foods Market (Amazon Prime)", "tier": "365 / Animal Welfare Rated", "price_multiplier": 1.00},
    "instacart": {"store_name": "Instacart Multi-Store Express", "tier": "Chef Bulk & Specialty", "price_multiplier": 1.08},
}

def _aisle_for_key(key: str) -> str:
    if any(w in key for w in ("ribeye", "rib", "tenderloin", "chicken", "marrow", "tallow")):
        return "Butcher & Prime Meats"
    if any(w in key for w in ("crab", "tuna")):
        return "Sustainable Seafood Counter"
    if any(w in key for w in ("butter", "cream", "milk", "gruyere", "parmigiano", "cheddar", "goat", "egg", "ice_cream")):
        return "Dairy, Pasture Eggs & Creamery"
    if any(w in key for w in ("vodka", "tequila", "whiskey", "liqueur", "vermouth", "bitters", "topo_chico")):
        return "Spirits, Mixers & Cellar"
    if any(w in key for w in ("spinach", "kale", "artichoke", "avocado", "lime", "lemon", "orange", "grapefruit", "mango", "tomato", "basil", "ginger", "garlic", "apple", "pineapple", "potato", "cucumber", "cabbage", "chile", "corn")):
        return "Organic Produce"
    return "Artisanal Bakery & Dry Pantry"

def build_grocery_cart(
    aggregated_grams: dict[str, float],
    retailer: str = "whole_foods",
    diet: str = "standard",
    target_dishes: list[str] | None = None,
) -> dict[str, Any]:
    cfg = RETAILER_CONFIG[retailer]
    line_items = []
    for raw_key, grams in sorted(aggregated_grams.items()):
        if raw_key in ("filtered_ice_cubes_g", "kold_draft_ice_g", "filtered_water_g", "ice_g", "water_g"):
            continue
        clean_name = raw_key.removesuffix("_g").replace("_", " ").title()
        known = lookup(raw_key)
        if known is not None:
            name = raw_key.removesuffix("_g")
            subs = {"gluten_free": GLUTEN_FREE_SUBS, "dairy_free": DAIRY_FREE_SUBS}.get(diet, {})
            clean_name = subs.get(name, label(name)).title()
        elif diet == "gluten_free" and "Flour" in clean_name:
            clean_name += " (Certified Gluten-Free 1:1 Blend)"
        elif diet == "dairy_free" and any(d in raw_key for d in ("butter", "cream", "milk", "cheese")):
            clean_name += " (Plant-Based / Dairy-Free Alternative)"

        pack_size_g = 454.0 if grams > 120 else 227.0
        packs = max(1, math.ceil(grams / pack_size_g))
        pack_usd = known.usd_per_kg * pack_size_g / 1000 if known else 4.50
        est_usd = round(packs * pack_usd * cfg["price_multiplier"], 2)

        line_items.append({
            "sku_query": clean_name,
            "aisle": AISLES[known.aisle] if known else _aisle_for_key(raw_key),
            "required_grams": round(grams, 1),
            "package_size_g": int(pack_size_g),
            "quantity_packages": packs,
            "estimated_usd": est_usd,
        })

    return {
        "exporter": "bcroner/BDEStoneRestaurants",
        "retailer_id": retailer,
        "retailer_name": cfg["store_name"],
        "sourcing_tier": cfg["tier"],
        "diet_profile": diet,
        "dishes_included": target_dishes or ["Full Portfolio"],
        "total_packages": sum(i["quantity_packages"] for i in line_items),
        "estimated_cart_total_usd": round(sum(i["estimated_usd"] for i in line_items), 2),
        "items": line_items,
    }
