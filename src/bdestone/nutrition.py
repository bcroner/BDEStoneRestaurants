import re
from typing import Any
from .ingredients import lookup

# Nutrient density per 100g: (kcal, protein_g, fat_g, carbs_g, allergens)
NUTRIENT_PROFILES: list[tuple[str, tuple[float, float, float, float, list[str]]]] = [
    ("ribeye", (291.0, 24.0, 21.0, 0.0, [])),
    ("standing_rib", (291.0, 24.0, 21.0, 0.0, [])),
    ("tenderloin", (218.0, 26.0, 12.0, 0.0, [])),
    ("chicken", (172.0, 25.0, 7.5, 0.0, [])),
    ("crab", (97.0, 19.0, 1.5, 0.0, ["shellfish"])),
    ("tuna", (130.0, 28.0, 1.0, 0.0, ["fish"])),
    ("fish_sauce", (35.0, 5.0, 0.0, 3.6, ["fish"])),
    ("butter", (717.0, 0.9, 81.0, 0.1, ["dairy"])),
    ("cream_cheese", (342.0, 6.0, 34.0, 4.1, ["dairy"])),
    ("creme_fraiche", (345.0, 2.4, 36.0, 2.7, ["dairy"])),
    ("whipping_cream", (340.0, 2.1, 36.0, 2.8, ["dairy"])),
    ("condensed_milk", (321.0, 7.9, 8.7, 54.4, ["dairy"])),
    ("buttermilk", (40.0, 3.3, 0.9, 4.8, ["dairy"])),
    ("milk", (61.0, 3.2, 3.3, 4.8, ["dairy"])),
    ("gruyere", (413.0, 30.0, 32.0, 0.4, ["dairy"])),
    ("parmigiano", (431.0, 38.0, 29.0, 4.1, ["dairy"])),
    ("cheddar", (403.0, 25.0, 33.0, 1.3, ["dairy"])),
    ("goat_cheese", (364.0, 22.0, 30.0, 0.1, ["dairy"])),
    ("ice_cream", (207.0, 3.5, 11.0, 24.0, ["dairy", "egg"])),
    ("egg_yolk", (322.0, 15.9, 26.5, 3.6, ["egg"])),
    ("egg", (143.0, 12.6, 9.5, 0.7, ["egg"])),
    ("kewpie", (680.0, 1.5, 75.0, 1.0, ["egg", "soy"])),
    ("flour", (364.0, 10.3, 1.0, 76.0, ["gluten"])),
    ("graham", (423.0, 6.7, 10.0, 76.0, ["gluten"])),
    ("panko", (395.0, 13.0, 2.0, 78.0, ["gluten"])),
    ("sourdough", (270.0, 9.0, 1.0, 53.0, ["gluten"])),
    ("levain", (180.0, 6.0, 0.5, 36.0, ["gluten"])),
    ("tamari", (60.0, 10.5, 0.1, 5.6, ["soy"])),
    ("miso", (199.0, 11.7, 6.0, 26.5, ["soy"])),
    ("cashew", (553.0, 18.2, 43.8, 30.2, ["tree_nuts"])),
    ("walnut", (654.0, 15.2, 65.2, 13.7, ["tree_nuts"])),
    ("pecan", (691.0, 9.2, 72.0, 13.9, ["tree_nuts"])),
    ("almond", (579.0, 21.2, 49.9, 21.6, ["tree_nuts"])),
    ("hazelnut", (628.0, 15.0, 60.8, 16.7, ["tree_nuts"])),
    ("macadamia", (718.0, 7.9, 75.8, 13.8, ["tree_nuts"])),
    ("peanut", (567.0, 25.8, 49.2, 16.1, ["peanuts"])),
    ("sesame", (573.0, 17.7, 49.7, 23.4, ["sesame"])),
    ("chocolate", (598.0, 7.8, 42.6, 45.9, [])),
    ("sugar", (387.0, 0.0, 0.0, 100.0, [])),
    ("syrup", (260.0, 0.0, 0.0, 67.0, [])),
    ("honey", (304.0, 0.3, 0.0, 82.4, [])),
    ("agave", (310.0, 0.1, 0.5, 76.0, [])),
    ("vodka", (231.0, 0.0, 0.0, 0.0, [])),
    ("tequila", (231.0, 0.0, 0.0, 0.0, [])),
    ("whiskey", (250.0, 0.0, 0.0, 0.1, [])),
    ("liqueur", (310.0, 0.1, 0.0, 38.0, [])),
    ("vermouth", (155.0, 0.0, 0.0, 14.0, [])),
    ("rice", (130.0, 2.7, 0.3, 28.0, [])),
    ("noodle", (109.0, 0.2, 0.1, 25.0, [])),
    ("cornmeal", (370.0, 8.1, 3.6, 79.0, [])),
    ("tortilla", (218.0, 5.7, 2.8, 44.6, [])),
    ("potato", (77.0, 2.0, 0.1, 17.0, [])),
    ("tallow", (902.0, 0.0, 100.0, 0.0, [])),
    ("olive_oil", (884.0, 0.0, 100.0, 0.0, [])),
    ("avocado", (160.0, 2.0, 14.7, 8.5, [])),
    ("artichoke", (47.0, 3.3, 0.2, 10.5, [])),
    ("kale", (49.0, 4.3, 0.9, 8.8, [])),
    ("spinach", (23.0, 2.9, 0.4, 3.6, [])),
    ("juice", (45.0, 0.7, 0.2, 10.4, [])),
    ("chico_soda", (0.0, 0.0, 0.0, 0.0, [])),
]
DEFAULT_PROFILE = (65.0, 2.0, 1.5, 10.0, [])
ICE_OR_WATER = re.compile(r"(^|_)(ice|ice_cubes|water)_g$")

def _profile_for(item: str) -> tuple[float, float, float, float, set[str]]:
    row = lookup(item)
    if row is not None:
        return row.kcal, row.protein, row.fat, row.carbs, set(row.allergens)
    hits = [(k, p) for k, p in NUTRIENT_PROFILES if k in item]
    # The most specific keyword sets the macros ("buttermilk", not "butter");
    # allergens are the union, so "panko_or_almond" reports both.
    macros = max(hits, key=lambda h: len(h[0]))[1] if hits else DEFAULT_PROFILE
    return *macros[:4], {a for _, p in hits for a in p[4]}

def calculate_nutrition(ingredients_g: dict[str, float], diet: str = "standard") -> dict[str, Any]:
    total_g = 0.0
    kcal = protein = fat = carbs = 0.0
    allergens: set[str] = set()

    for item, grams in ingredients_g.items():
        if ICE_OR_WATER.search(item):
            total_g += grams
            continue
        total_g += grams
        profile = _profile_for(item)
        factor = grams / 100.0
        kcal += profile[0] * factor
        protein += profile[1] * factor
        fat += profile[2] * factor
        carbs += profile[3] * factor
        allergens.update(profile[4])

    if diet == "gluten_free":
        allergens.discard("gluten")
    elif diet == "dairy_free":
        allergens.discard("dairy")
    elif diet == "high_protein":
        protein += 24.0
        kcal += 110.0

    return {
        "diet_profile": diet,
        "total_weight_g": round(total_g, 1),
        "calories_kcal": round(kcal, 1),
        "protein_g": round(protein, 1),
        "fat_g": round(fat, 1),
        "carbs_g": round(carbs, 1),
        "kcal_per_100g": round((kcal / total_g * 100.0) if total_g > 0 else 0.0, 1),
        "allergens": sorted(allergens),
    }
