"""Loader for the plain-text `.menu` files in this folder.

Format (see docs/ADDING_MENUS.md):

    @ slug | Restaurant that inspired it | Cuisine
    + category | Dish title | menu price in USD
    ingredient grams, ingredient grams, ...      <- grams for ONE guest
    hours_before_serving bot_action Instruction text

Category codes: a appetizer, k kitchen, s seasonal and sushi, d dessert, b bar.
Costs, lead time, gear and diet swaps are derived, never typed in.
"""
import re
from pathlib import Path
from typing import Any

from ..ingredients import DAIRY_FREE_SUBS, GLUTEN_FREE_SUBS, INGREDIENTS, label
from ..scheduler import _active_gear_for_action

CATEGORIES = {"a": "appetizer", "k": "kitchen", "s": "seasonal", "d": "dessert", "b": "bar"}
WASTE_FACTOR = 1.12  # trim, spillage and pan loss added to ingredient cost
HIGH_PROTEIN_TARGET_G = 24.0  # matches the high_protein adjustment in nutrition.py


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def _swap(ingredients: list[str], allergen: str, subs: dict[str, str]) -> str:
    hits = [i for i in ingredients if allergen in INGREDIENTS[i].allergens]
    if not hits:
        return f"No {allergen} ingredients as written; check packaged-product labels"
    return "Swap " + "; ".join(f"{label(i)} for {subs[i]}" for i in hits)


def _main_protein(grams: dict[str, float]) -> str | None:
    garnish = {"bacon", "pancetta", "prosciutto", "soppressata"}  # seasoning meats, not a portion
    mains = [
        i for i in grams
        if i in ("mussels", "tofu")
        or (INGREDIENTS[i].aisle in "MS" and INGREDIENTS[i].protein >= 10 and i not in garnish)
    ]
    return max(mains, key=lambda i: grams[i] * INGREDIENTS[i].protein, default=None)


def _high_protein(grams: dict[str, float], category: str) -> str:
    if category in ("dessert", "bar"):
        return "Serve with 27g unflavored collagen peptides dissolved in water or coffee (+24g protein)"
    main = _main_protein(grams)
    if main is None or INGREDIENTS[main].protein < 10:
        main = "chicken_breast"
    extra = round(HIGH_PROTEIN_TARGET_G / INGREDIENTS[main].protein * 100 / 5) * 5
    return f"Add {extra}g {label(main)} per guest (+24g protein)"


def _pairing_style(grams: dict[str, float], category: str, cuisine: str) -> str:
    if category in ("dessert", "bar"):
        return category
    main = _main_protein(grams)
    if {"chili_paste", "curry_paste", "chili_oil", "gochujang", "cajun_spice", "cayenne", "harissa"} & grams.keys():
        return "spicy"
    if main is None:
        return "vegetable"
    if INGREDIENTS[main].aisle == "S":
        return "seafood"
    if "tomato_passata" in grams:
        return "tomato"
    if main.startswith(("chicken", "half_chicken", "ground_chicken", "tofu")):
        return "poultry"
    if "pork" in main or main == "baby_back_ribs":
        return "pork"
    return "red_meat"


def _build(menu: dict[str, str], category: str, title: str, price: float,
           grams: dict[str, float], steps: list[dict[str, Any]]) -> dict[str, Any]:
    gear: list[str] = []
    for s in steps:
        for g in _active_gear_for_action(s["bot_action"], []):
            if g not in gear:
                gear.append(g)
    if category == "bar":
        gear.append("japanese-bartending-mixology-set")
    cost = sum(INGREDIENTS[i].usd_per_kg * g / 1000 for i, g in grams.items()) * WASTE_FACTOR
    names = list(grams)
    return {
        "slug": f"{menu['slug']}-{_slugify(title.split(' with ')[0])}",
        "menu": menu["slug"],
        "category": category,
        "concept": f"Inspired by {menu['inspired_by']}",
        "dish": title,
        "menu_price_usd": price,
        "home_cost_usd": round(cost, 2),
        "lead_time_hours": max(s["t_minus_h"] for s in steps),
        "gear": gear or ["induction-saucepot-set"],
        "ingredients_g": {f"{i}_g": g for i, g in grams.items()},
        "overnight_timeline": steps,
        "swaps": {
            "gluten_free": _swap(names, "gluten", GLUTEN_FREE_SUBS),
            "dairy_free": _swap(names, "dairy", DAIRY_FREE_SUBS),
            "high_protein": _high_protein(grams, category),
        },
        "pairing_style": _pairing_style(grams, category, menu["cuisine"]),
    }


def parse_menu_text(text: str, source: str = "<menu>") -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    menus: list[dict[str, str]] = []
    dishes: list[dict[str, Any]] = []
    head: tuple[str, str, float] | None = None
    grams: dict[str, float] = {}
    steps: list[dict[str, Any]] = []

    def finish() -> None:
        nonlocal head, grams, steps
        if head is not None:
            if not grams or not steps:
                raise ValueError(f"{head[1]}: needs an ingredient line and at least one step")
            if steps[-1]["t_minus_h"] > 0:
                steps.append({"t_minus_h": 0, "step": "Plate and serve", "bot_action": "slice_and_plate"})
            dishes.append(_build(menus[-1], *head, grams, steps))
        head, grams, steps = None, {}, []

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            if line[0] == "@":
                finish()
                slug, inspired_by, cuisine = (p.strip() for p in line[1:].split("|"))
                menus.append({"slug": slug, "inspired_by": inspired_by, "cuisine": cuisine})
            elif line[0] == "+":
                finish()
                if not menus:
                    raise ValueError("dish appears before any @ menu line")
                code, title, price = (p.strip() for p in line[1:].split("|"))
                head = (CATEGORIES[code], title, float(price))
            elif head is None:
                raise ValueError("line is not inside a dish")
            elif not grams:
                for item in line.split(","):
                    name, amount = item.split()
                    if name not in INGREDIENTS:
                        raise ValueError(f"unknown ingredient {name!r}; add it to ingredients.tsv")
                    if name in grams:
                        raise ValueError(f"ingredient {name!r} listed twice")
                    grams[name] = float(amount)
            else:
                hours, action, step = line.split(" ", 2)
                steps.append({"t_minus_h": int(hours), "step": step, "bot_action": action})
        except (ValueError, KeyError) as exc:
            raise ValueError(f"{source}:{number}: {exc}") from exc
    finish()
    return menus, dishes


def _load_all() -> tuple[dict[str, dict[str, str]], list[dict[str, Any]]]:
    menus: dict[str, dict[str, str]] = {}
    dishes: list[dict[str, Any]] = []
    for path in sorted(Path(__file__).parent.glob("*.menu")):
        file_menus, file_dishes = parse_menu_text(path.read_text(encoding="utf-8"), path.name)
        for m in file_menus:
            if m["slug"] in menus:
                raise ValueError(f"{path.name}: duplicate menu {m['slug']}")
            menus[m["slug"]] = m
        dishes.extend(file_dishes)
    return menus, dishes


MENUS, MENU_RECIPES = _load_all()
