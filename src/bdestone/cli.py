import argparse, json, sqlite3
from collections import defaultdict
from pathlib import Path
from .cart import build_grocery_cart
from .catalog import APPETIZERS, BEVERAGES, DESSERTS, GEAR_MANIFEST, RECIPES, SEASONALS_AND_SUSHI
from .nutrition import calculate_nutrition
from .pairings import recommend_pairing
from .stream import stream_dinner_batch, stream_recipe
from .ticket import write_dinner_batch_tickets, write_station_ticket
from .web import serve_storefront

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

def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            slug TEXT PRIMARY KEY, category TEXT, concept TEXT, dish TEXT,
            menu_price_usd REAL, home_cost_usd REAL, lead_time_hours INTEGER,
            gear_json TEXT, ingredients_json TEXT, timeline_json TEXT, swaps_json TEXT,
            is_custom INTEGER DEFAULT 0
        )
    """)
    cols = {row[1] for row in conn.execute("PRAGMA table_info(recipes)")}
    if "is_custom" not in cols:
        conn.execute("ALTER TABLE recipes ADD COLUMN is_custom INTEGER DEFAULT 0")
    conn.execute("DELETE FROM recipes WHERE is_custom = 0")
    conn.executemany(
        "INSERT OR REPLACE INTO recipes VALUES (?,?,?,?,?,?,?,?,?,?,?,0)",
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

def add_custom_recipe(conn: sqlite3.Connection, recipe: dict) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO recipes VALUES (?,?,?,?,?,?,?,?,?,?,?,1)",
        (
            recipe["slug"],
            recipe.get("category", "kitchen"),
            recipe.get("concept", "Custom Home Concept"),
            recipe["dish"],
            float(recipe["menu_price_usd"]),
            float(recipe["home_cost_usd"]),
            int(recipe.get("lead_time_hours", 2)),
            json.dumps(recipe.get("gear", ["heavy-gauge-cast-iron-skillet"])),
            json.dumps(recipe["ingredients_g"]),
            json.dumps(recipe.get("overnight_timeline", [{"t_minus_h": 0, "step": "Cook and plate custom dish", "bot_action": "skillet_sear"}])),
            json.dumps(recipe.get("swaps", {"gluten_free": "Use GF pantry staples", "dairy_free": "Use olive oil/plant butter", "high_protein": "Increase primary protein by 80g"})),
        ),
    )
    conn.commit()

def build_grababot_payload(conn: sqlite3.Connection, slug: str, diet: str, course_role: str = "single") -> dict:
    row = conn.execute(
        "SELECT slug, category, dish, menu_price_usd, home_cost_usd, gear_json, ingredients_json, timeline_json FROM recipes WHERE slug=?",
        (slug,),
    ).fetchone()
    if not row:
        raise SystemExit(f"Unknown slug: {slug}")
    ing = json.loads(row[6])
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
        "nutrition": calculate_nutrition(ing, diet),
        "pairing": recommend_pairing(row[0], row[2], row[1]),
        "required_gear": json.loads(row[5]),
        "ingredients_g": ing,
        "execution_schedule": json.loads(row[7]),
    }

def main() -> None:
    parser = argparse.ArgumentParser(prog="bdestone")
    parser.add_argument("command", choices=["seed", "list", "bar", "appetizer", "dessert", "seasonal", "prep", "shop", "nutrition", "cart", "grababot", "gear", "stream", "dinner", "add", "serve", "ticket", "pair"])
    parser.add_argument("--slug", default="houstons-french-dip")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--tickets", action="store_true")
    parser.add_argument("--out-dir", default="tickets")
    parser.add_argument("--pdf", action="store_true")
    parser.add_argument("--dish", default="")
    parser.add_argument("--concept", default="Custom BDEStone Concept")
    parser.add_argument("--category", choices=["kitchen", "bar", "appetizer", "dessert", "seasonal"], default="kitchen")
    parser.add_argument("--menu-price", type=float, default=32.0)
    parser.add_argument("--home-cost", type=float, default=11.5)
    parser.add_argument("--lead-hours", type=int, default=2)
    parser.add_argument("--ingredients-json", default="")
    parser.add_argument("--json-file", default="")
    parser.add_argument("--retailer", choices=["erewhon", "whole_foods", "instacart"], default="erewhon")
    parser.add_argument("--cocktail", default="honor-bar-frozen-screwdriver")
    parser.add_argument("--appetizer", default="hillstone-wood-grilled-globe-artichoke")
    parser.add_argument("--bread", default="sophies-bakery-overnight-brioche-cinnamon-roll")
    parser.add_argument("--entree", default="hillstone-thai-steak-noodle-salad")
    parser.add_argument("--dessert", default="hillstone-five-nut-brownie")
    parser.add_argument("--diet", choices=["standard", "gluten_free", "dairy_free", "high_protein"], default="standard")
    parser.add_argument("--http-host", default="127.0.0.1")
    parser.add_argument("--http-port", type=int, default=8080)
    parser.add_argument("--udp-host", default="127.0.0.1")
    parser.add_argument("--udp-port", type=int, default=5570)
    parser.add_argument("--ws-port", type=int, default=8765)
    parser.add_argument("--speed", type=float, default=18000.0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    conn = init_db()

    if args.command == "pair":
        if args.all:
            rows = conn.execute("SELECT slug, dish, category FROM recipes WHERE category != 'bar'").fetchall()
            print(json.dumps([recommend_pairing(s, d, c) for s, d, c in rows], indent=2))
        else:
            row = conn.execute("SELECT slug, dish, category FROM recipes WHERE slug=?", (args.slug,)).fetchone()
            if not row:
                raise SystemExit(f"Unknown slug: {args.slug}")
            print(json.dumps(recommend_pairing(row[0], row[1], row[2]), indent=2))
    elif args.command == "ticket":
        row = conn.execute("SELECT concept, swaps_json FROM recipes WHERE slug=?", (args.slug,)).fetchone()
        if not row:
            raise SystemExit(f"Unknown slug: {args.slug}")
        payload = build_grababot_payload(conn, args.slug, args.diet)
        html_path, pdf_path = write_station_ticket(payload, json.loads(row[1]), row[0], out_dir=Path(args.out_dir), export_pdf=args.pdf)
        print(f"Generated station prep ticket HTML: {html_path}")
        if pdf_path:
            print(f"Generated station prep ticket PDF:  {pdf_path}")
    elif args.command == "add":
        if args.json_file:
            recipe = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
        else:
            if not args.dish or not args.ingredients_json:
                raise SystemExit("Provide --json-file OR --slug, --dish, and --ingredients-json")
            recipe = {
                "slug": args.slug,
                "category": args.category,
                "concept": args.concept,
                "dish": args.dish,
                "menu_price_usd": args.menu_price,
                "home_cost_usd": args.home_cost,
                "lead_time_hours": args.lead_hours,
                "ingredients_g": json.loads(args.ingredients_json),
            }
        add_custom_recipe(conn, recipe)
        print(f"Added custom recipe [{recipe['slug']}]: {recipe['dish']}")
    elif args.command == "serve":
        conn.close()
        serve_storefront(
            conn_factory=init_db,
            payload_builder=build_grababot_payload,
            host=args.http_host,
            port=args.http_port,
            udp_host=args.udp_host,
            udp_port=args.udp_port,
            ws_port=args.ws_port,
            speed=args.speed,
        )
        return
    elif args.command == "gear":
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
        nut = calculate_nutrition(ing, args.diet)
        print(f"=== {dish} | Diet: {args.diet} ===")
        print(f"NUTRITION: {nut['calories_kcal']} kcal | P: {nut['protein_g']}g | F: {nut['fat_g']}g | C: {nut['carbs_g']}g | Allergens: {', '.join(nut['allergens']) or 'none'}")
        if args.diet != "standard":
            print(f"SWAP: {swaps[args.diet]}")
        for k, v in ing.items():
            print(f"  {k}: {v}g")
        print("Execution Schedule:")
        for step in tl:
            print(f"  T-{step['t_minus_h']:02d}h [{step['bot_action']}]: {step['step']}")
    elif args.command == "nutrition":
        row = conn.execute("SELECT dish, ingredients_json FROM recipes WHERE slug=?", (args.slug,)).fetchone()
        out = {"slug": args.slug, "dish": row[0], **calculate_nutrition(json.loads(row[1]), args.diet)}
        print(json.dumps(out, indent=2))
    elif args.command == "cart":
        totals = defaultdict(float)
        dishes = []
        for dish, ing_json in conn.execute("SELECT dish, ingredients_json FROM recipes"):
            dishes.append(dish)
            for k, v in json.loads(ing_json).items():
                totals[k] += v
        print(json.dumps(build_grocery_cart(dict(totals), retailer=args.retailer, diet=args.diet, target_dishes=dishes), indent=2))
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
        total_kcal = sum(c["nutrition"]["calories_kcal"] for c in courses)
        total_prot = sum(c["nutrition"]["protein_g"] for c in courses)
        print(f"=== 5-Course Hillstone-Killer Dinner | Diet: {args.diet} ===")
        for c in courses:
            print(f"  [{c['course_role'].upper()}] {c['dish']} ({c['nutrition']['calories_kcal']} kcal, {c['nutrition']['protein_g']}g P) | menu ${c['menu_price_usd']:.2f} -> home ${c['home_cost_usd']:.2f}")
        print(f"Totals: {total_kcal:.0f} kcal | {total_prot:.1f}g Protein | Menu ${menu_total:.2f} -> Home ${home_total:.2f} (Saved ${menu_total - home_total:.2f})")

        if args.tickets:
            course_meta = {}
            for _, slug in course_specs:
                m_row = conn.execute("SELECT concept, swaps_json FROM recipes WHERE slug=?", (slug,)).fetchone()
                course_meta[slug] = (m_row[0], json.loads(m_row[1]))
            printed = write_dinner_batch_tickets(courses, course_meta, out_dir=Path(args.out_dir), export_pdf=args.pdf)
            print(f"[TICKETS] Printed {len(printed['station_tickets'])} station tickets + Sommelier Card -> {printed['full_packet_html']}")
            if printed["full_packet_pdf"]:
                print(f"[TICKETS] Combined PDF Packet -> {printed['full_packet_pdf']}")

        if not args.dry_run:
            stream_dinner_batch(courses, udp_host=args.udp_host, udp_port=args.udp_port, ws_port=args.ws_port, speed=args.speed)
    conn.close()

if __name__ == "__main__":
    main()
