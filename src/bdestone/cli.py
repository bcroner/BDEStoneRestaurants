import argparse, json, sqlite3
from collections import defaultdict
from pathlib import Path
from .catalog import APPETIZERS, BEVERAGES, DESSERTS, GEAR_MANIFEST, RECIPES, SEASONALS_AND_SUSHI
from .stream import stream_dinner_batch, stream_recipe

DB_PATH = Path("bdestone.sqlite")
BEVERAGE_SLUGS = {b["slug"] for b in BEVERAGES}
DESSERT_SLUGS = {d["slug"] for d in DESSERTS}
APPETIZER_SLUGS = {a["slug"] for a in APPETIZERS}
SEASONAL_SLUGS = {s["slug"] for s in SEASONALS_AND_SUSHI}

def get_category(slug: str) -> str:
    if slug in BEVERAGE_SLUGS:
        return "bar"
    if slug in APPETIZER_SLUGS:
        return "appetizer"
    if slug in DESSERT_SLUGS:
        return "dessert"
    if slug in SEASONAL_SLUGS:
        return "seasonal"
    return "kitchen"

def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS recipes")
    conn.execute("""
        CREATE TABLE recipes (
            slug TEXT PRIMARY KEY, category TEXT, concept TEXT, dish TEXT,
            menu_price_usd REAL, home_cost_usd REAL, lead_time_hours INTEGER,
            gear_json TEXT, ingredients_json TEXT, timeline_json TEXT, swaps_json TEXT
        )
    """)
    conn.executemany(
        "INSERT INTO recipes VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                r["slug"],
                get_category(r["slug"]),
                r["concept"], r["dish"], r["menu_price_usd"], r["home_cost_usd"],
                r["lead_time_hours"], json.dumps(r["gear"]), json.dumps(r["ingredients_g"]),
                json.dumps(r["overnight_timeline"]), json.dumps(r["swaps"]),
            )
            for r in RECIPES
        ],
    )
    conn.commit()
    return conn

def build_grababot_payload(conn: sqlite3.Connection, slug: str, diet: str, course_role: str = "single") -> dict:
    row = conn.execute(
        "SELECT slug, category, dish, menu_price_usd, home_cost_usd, gear_json, ingredients_json, timeline_json FROM recipes WHERE slug=?",
        (slug,),
    ).fetchone()
    if not row:
        raise SystemExit(f"Unknown slug: {slug}")
    return {
        "target_system": "bcroner/GrabABot",
        "kitchen_standard": "bcroner/SophiesBakeries-Entry",
        "course_role": course_role,
        "station": row[1],
        "slug": row[0],
        "dish": row[2],
        "menu_price_usd": row[3],
        "home_cost_usd": row[4],
        "diet_profile": diet,
        "required_gear": json.loads(row[5]),
        "ingredients_g": json.loads(row[6]),
        "execution_schedule": json.loads(row[7]),
    }

def main() -> None:
    parser = argparse.ArgumentParser(prog="bdestone")
    parser.add_argument("command", choices=["seed", "list", "bar", "appetizer", "dessert", "seasonal", "prep", "shop", "grababot", "gear", "stream", "dinner"])
    parser.add_argument("--slug", default="rd-kitchen-california-roll")
    parser.add_argument("--cocktail", default="honor-bar-frozen-screwdriver")
    parser.add_argument("--appetizer", default="hillstone-wood-grilled-globe-artichoke")
    parser.add_argument("--bread", default="sophies-bakery-overnight-brioche-cinnamon-roll")
    parser.add_argument("--entree", default="hillstone-thai-steak-noodle-salad")
    parser.add_argument("--dessert", default="hillstone-five-nut-brownie")
    parser.add_argument("--diet", choices=["standard", "gluten_free", "dairy_free", "high_protein"], default="standard")
    parser.add_argument("--udp-host", default="127.0.0.1")
    parser.add_argument("--udp-port", type=int, default=5570)
    parser.add_argument("--ws-port", type=int, default=8765)
    parser.add_argument("--speed", type=float, default=18000.0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    conn = init_db()

    if args.command == "gear":
        print("SophiesBakeries Entry-Level + GrabABot Full Station Gear:")
        for g in GEAR_MANIFEST:
            print(f"  - {g}")
    elif args.command in ("list", "bar", "appetizer", "dessert", "seasonal"):
        where = f"WHERE category='{args.command}'" if args.command != "list" else ""
        for cat, c, d, m, h, lt in conn.execute(f"SELECT category, concept, dish, menu_price_usd, home_cost_usd, lead_time_hours FROM recipes {where}"):
            print(f"[{cat.upper()} | {c}] {d} ({lt}h lead): menu ${m:.2f} -> home ${h:.2f} (save ${m-h:.2f})")
    elif args.command == "prep":
        row = conn.execute("SELECT dish, ingredients_json, timeline_json, swaps_json FROM recipes WHERE slug=?", (args.slug,)).fetchone()
        dish, ing, tl, swaps = row[0], json.loads(row[1]), json.loads(row[2]), json.loads(row[3])
        print(f"=== {dish} | Diet: {args.diet} ===")
        if args.diet != "standard":
            print(f"SWAP: {swaps[args.diet]}")
        for k, v in ing.items():
            print(f"  {k}: {v}g")
        print("Execution Schedule:")
        for step in tl:
            print(f"  T-{step['t_minus_h']:02d}h [{step['bot_action']}]: {step['step']}")
    elif args.command == "shop":
        totals = defaultdict(float)
        for (ing_json,) in conn.execute("SELECT ingredients_json FROM recipes"):
            for k, v in json.loads(ing_json).items():
                totals[k] += v
        print("Full Portfolio Weekly Shopping List (grams):")
        for k, v in sorted(totals.items()):
            print(f"  {k}: {v:g}g")
    elif args.command == "grababot":
        print(json.dumps(build_grababot_payload(conn, args.slug, args.diet), indent=2))
    elif args.command == "stream":
        payload = build_grababot_payload(conn, args.slug, args.diet)
        stream_recipe(payload, udp_host=args.udp_host, udp_port=args.udp_port, ws_port=args.ws_port, speed=args.speed)
    elif args.command == "dinner":
        course_specs = [
            ("cocktail", args.cocktail),
            ("appetizer", args.appetizer),
            ("overnight_bread", args.bread),
            ("entree", args.entree),
            ("dessert", args.dessert),
        ]
        courses = [build_grababot_payload(conn, slug, args.diet, role) for role, slug in course_specs]
        menu_total = sum(c["menu_price_usd"] for c in courses)
        home_total = sum(c["home_cost_usd"] for c in courses)
        print(f"=== 5-Course Hillstone-Killer Dinner | Diet: {args.diet} ===")
        for c in courses:
            print(f"  [{c['course_role'].upper()}] {c['dish']} (menu ${c['menu_price_usd']:.2f} -> home ${c['home_cost_usd']:.2f})")
        print(f"Total Menu Value: ${menu_total:.2f} | Home Cost: ${home_total:.2f} | Saved: ${menu_total - home_total:.2f}")
        if not args.dry_run:
            stream_dinner_batch(courses, udp_host=args.udp_host, udp_port=args.udp_port, ws_port=args.ws_port, speed=args.speed)

if __name__ == "__main__":
    main()
