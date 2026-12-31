"""Ingredient table: macros, allergens, shelf aisle, estimated cost and diet substitutes.

Every ingredient in a `.menu` file must have a row in `ingredients.tsv`, so cost,
nutrition and allergens are looked up rather than guessed from the name.
"""
from pathlib import Path
from typing import NamedTuple

AISLES = {
    "M": "Butcher & Prime Meats",
    "S": "Sustainable Seafood Counter",
    "D": "Dairy, Pasture Eggs & Creamery",
    "P": "Organic Produce",
    "B": "Artisanal Bakery & Dry Pantry",
    "L": "Spirits, Mixers & Cellar",
}

ALLERGENS = {
    "dairy", "egg", "fish", "gluten", "peanuts", "sesame", "shellfish", "soy", "tree_nuts",
}


class Ingredient(NamedTuple):
    kcal: float
    protein: float
    fat: float
    carbs: float
    usd_per_kg: float
    aisle: str
    allergens: tuple[str, ...]


def _load() -> dict[str, Ingredient]:
    table: dict[str, Ingredient] = {}
    text = (Path(__file__).parent / "ingredients.tsv").read_text(encoding="utf-8")
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        name, kcal, protein, fat, carbs, usd, aisle, allergens = line.split()
        if name in table:
            raise ValueError(f"Duplicate ingredient: {name}")
        table[name] = Ingredient(
            float(kcal), float(protein), float(fat), float(carbs), float(usd), aisle,
            () if allergens == "-" else tuple(allergens.split(",")),
        )
    return table


INGREDIENTS = _load()

GLUTEN_FREE_SUBS = {
    "baguette": "gluten-free baguette", "black_vinegar": "rice vinegar with a little molasses",
    "bread_flour": "gluten-free bread flour blend with 2% psyllium", "breadcrumbs": "gluten-free breadcrumbs",
    "brioche_bun": "gluten-free brioche", "chocolate_cookie_crumbs": "gluten-free chocolate cookie crumbs",
    "ciabatta": "gluten-free ciabatta", "couscous": "quinoa", "cracker_crumbs": "gluten-free cracker crumbs",
    "egg_roll_wrapper": "rice paper", "farro": "brown rice", "flour": "gluten-free 1:1 flour blend",
    "flour_tortilla": "corn tortillas", "fresh_pasta": "gluten-free fresh egg pasta",
    "gochujang": "certified gluten-free gochujang", "graham_crumbs": "gluten-free graham crumbs",
    "hoisin": "gluten-free hoisin", "ladyfingers": "gluten-free ladyfingers",
    "lasagna_sheet": "gluten-free lasagna sheets", "oyster_cracker": "gluten-free crackers",
    "panko": "gluten-free panko", "pasta": "gluten-free pasta", "puff_pastry": "gluten-free puff pastry",
    "semolina": "gluten-free pasta flour blend", "sourdough": "gluten-free sourdough",
    "stout_beer": "certified gluten-free stout", "vanilla_wafers": "gluten-free vanilla wafers",
    "wonton_wrapper": "gluten-free dumpling wrappers",
}

DAIRY_FREE_SUBS = {
    "blue_cheese": "dairy-free blue-style cheese", "brie": "dairy-free brie", "brioche_bun": "dairy-free brioche",
    "butter": "plant butter", "buttermilk": "oat milk soured with lemon", "caramel": "coconut-milk caramel",
    "cheddar": "dairy-free cheddar", "condensed_milk": "sweetened condensed coconut milk",
    "cream_cheese": "dairy-free cream cheese", "feta": "dairy-free feta", "fontina": "dairy-free mozzarella",
    "goat_cheese": "dairy-free soft cheese", "gouda": "dairy-free smoked gouda", "gruyere": "dairy-free gruyere-style cheese",
    "heavy_cream": "coconut cream", "jack_cheese": "dairy-free jack", "mascarpone": "dairy-free cream cheese",
    "milk": "oat milk", "mozzarella": "dairy-free mozzarella", "parmesan": "nutritional yeast",
    "provolone": "dairy-free provolone", "puff_pastry": "oil-based puff pastry", "ricotta": "dairy-free ricotta",
    "sour_cream": "dairy-free sour cream", "vanilla_ice_cream": "coconut vanilla ice cream",
    "vanilla_wafers": "dairy-free vanilla wafers", "white_chocolate": "dairy-free white chocolate",
}


def lookup(key: str) -> Ingredient | None:
    """Return the row for a catalog key such as `heavy_cream_g`, or None if it has none."""
    return INGREDIENTS.get(key.removesuffix("_g"))


def label(name: str) -> str:
    return name.replace("_", " ")
