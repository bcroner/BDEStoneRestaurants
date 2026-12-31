"""Render the catalog as readable menus. Run `python -m bdestone.menu_docs` to rebuild docs/menus/."""
from pathlib import Path

from .catalog import APPETIZERS, BEVERAGES, DESSERTS, MENUS, dishes_for
from .ingredients import label
from .nutrition import calculate_nutrition

DISCLAIMER = (
    "Home-cook tributes, not the restaurants' own recipes, and not yet test-cooked. "
    "Restaurant names only say what inspired each menu; there is no affiliation or endorsement. "
    "Prices, costs, nutrition and allergens are estimates; check product labels. "
    "Rare steak, seared tuna and raw shellfish carry a higher risk of foodborne illness."
)
SECTIONS = ("Starters", "Mains", "Desserts", "Bar")


def _sections(menu: str) -> dict[str, list[dict]]:
    index = {r["slug"]: s for b, s in ((APPETIZERS, "Starters"), (DESSERTS, "Desserts"), (BEVERAGES, "Bar")) for r in b}
    out: dict[str, list[dict]] = {s: [] for s in SECTIONS}
    for r in dishes_for(menu):
        out[index.get(r["slug"], "Mains")].append(r)
    return out


def render_menu_text(menu: str) -> str:
    lines = [f"=== Inspired by {MENUS[menu]['inspired_by']} ({MENUS[menu]['cuisine']}) ==="]
    for section, dishes in _sections(menu).items():
        if dishes:
            lines.append(f"\n{section}")
        for r in dishes:
            lead = f", start {r['lead_time_hours']}h ahead" if r['lead_time_hours'] else ""
            lines.append(f"  {r['dish']}  ${r['menu_price_usd']:.0f} (home ${r['home_cost_usd']:.2f}{lead})")
            lines.append(f"    {r['slug']}")
    return "\n".join(lines)


def render_menu_markdown(menu: str) -> str:
    m = MENUS[menu]
    lines = [f"# Inspired by {m['inspired_by']}", "", f"{m['cuisine']}. Amounts are for one guest.", "", f"_{DISCLAIMER}_"]
    for section, dishes in _sections(menu).items():
        if dishes:
            lines += ["", f"## {section}"]
        for r in dishes:
            n = calculate_nutrition(r["ingredients_g"])
            lines += [
                "", f"### {r['dish']}", "",
                f"Menu about ${r['menu_price_usd']:.0f}, home about ${r['home_cost_usd']:.2f}. "
                f"{n['calories_kcal']:.0f} kcal, {n['protein_g']:.0f} g protein. "
                f"Allergens: {', '.join(a.replace('_', ' ') for a in n['allergens']) or 'none listed'}.", "",
                "**Ingredients:** " + ", ".join(f"{label(k.removesuffix('_g'))} {v:g} g" for k, v in r["ingredients_g"].items()), "",
            ]
            for s in r["overnight_timeline"]:
                when = "At service" if s["t_minus_h"] == 0 else f"{s['t_minus_h']} h before"
                lines.append(f"1. **{when}:** {s['step']}.")
            lines += [
                "", f"- Gluten-free: {r['swaps']['gluten_free']}.", f"- Dairy-free: {r['swaps']['dairy_free']}.",
                f"- High-protein: {r['swaps']['high_protein']}.", f"- Order code: `{r['slug']}`",
            ]
    return "\n".join(lines) + "\n"


def render_index() -> str:
    lines = ["# Menus", "", DISCLAIMER, "", "| Inspired by | Cuisine | Dishes | Order code |", "|---|---|---|---|"]
    for slug, m in MENUS.items():
        lines.append(f"| [{m['inspired_by']}]({slug}.md) | {m['cuisine']} | {len(dishes_for(slug))} | `{slug}` |")
    return "\n".join(lines) + "\n"


def all_pages() -> dict[str, str]:
    return {"README.md": render_index(), **{f"{slug}.md": render_menu_markdown(slug) for slug in MENUS}}


if __name__ == "__main__":
    out = Path("docs/menus")
    out.mkdir(parents=True, exist_ok=True)
    for name, text in all_pages().items():
        (out / name).write_text(text, encoding="utf-8")
    print(f"Wrote {len(all_pages())} pages to {out}")
