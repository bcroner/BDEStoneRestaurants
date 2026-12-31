import argparse, json, sqlite3
from collections import defaultdict
from pathlib import Path
from .cart import build_grocery_cart
from .catalog import APPETIZERS, BEVERAGES, DESSERTS, GEAR_MANIFEST, MENUS, RECIPES, SEASONALS_AND_SUSHI, dinner_specs, dishes_for
from .menu_docs import render_menu_text
from .nutrition import calculate_nutrition
from .pairings import recommend_pairing
from .scheduler import schedule_breaker_loads
from .standard import HOUSEHOLD_CAPACITY, get_standard_report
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

def build_grababot_payload(conn: sqlite3.Connection, slug: str, diet: str, course_role: str = "single", guests: int = 1) -> dict:
    row = conn.execute(
        "SELECT slug, category, dish, menu_price_usd, home_cost_usd, gear_json, ingredients_json, timeline_json FROM recipes WHERE slug=?",
        (slug,),
    ).fetchone()
    if not row:
        raise SystemExit(f"Unknown slug: {slug}")
    scale = max(1, guests)
    raw_ing = json.loads(row[6])
    scaled_ing = {k: round(v * scale, 2) for k, v in raw_ing.items()}
    return {
        "target_system": "bcroner/GrabABot",
        "kitchen_standard": f"bcroner/SophiesBakeries-Entry-{HOUSEHOLD_CAPACITY}Pax",
        "guests": scale,
        "course_role": course_role,
        "station": row[1],
        "slug": row[0],
        "dish": row[2],
        "menu_price_usd": round(row[3] * scale, 2),
        "home_cost_usd": round(row[4] * scale, 2),
        "diet_profile": diet,
        "nutrition": calculate_nutrition(scaled_ing, diet),
        "pairing": recommend_pairing(row[0], row[2], row[1]),
        "required_gear": json.loads(row[5]),
        "ingredients_g": scaled_ing,
        "execution_schedule": json.loads(row[7]),
    }

def main() -> None:
    p = argparse.ArgumentParser(prog="bdestone")
    cmds = [
        "seed", "list", "bar", "appetizer", "dessert", "seasonal",
        "prep", "shop", "nutrition", "cart", "grababot", "gear",
        "menus", "menu", "standard", "schedule", "stream", "dinner", "add", "serve", "ticket", "pair",
    ]
    p.add_argument("command", choices=cmds)
    p.add_argument("--slug", default="houstons-french-dip")
    p.add_argument("--menu", default="", choices=["", *MENUS], metavar="MENU", help="limit to one restaurant menu; see `bdestone menus`")
    p.add_argument("--guests", type=int, default=HOUSEHOLD_CAPACITY)
    p.add_argument("--subpanel-amps", type=int, default=100)
    p.add_argument("--json", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--tickets", action="store_true")
    p.add_argument("--out-dir", default="tickets")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--dish", default="")
    p.add_argument("--concept", default="Custom BDEStone Concept")
    p.add_argument("--category", default="kitchen")
    p.add_argument("--menu-price", type=float, default=32.0)
    p.add_argument("--home-cost", type=float, default=11.5)
    p.add_argument("--lead-hours", type=int, default=2)
    p.add_argument("--ingredients-json", default="")
    p.add_argument("--json-file", default="")
    p.add_argument("--retailer", default="erewhon")
    p.add_argument("--cocktail", default="honor-bar-frozen-screwdriver")
    p.add_argument("--appetizer", default="hillstone-wood-grilled-globe-artichoke")
    p.add_argument("--bread", default="sophies-bakery-overnight-brioche-cinnamon-roll")
    p.add_argument("--entree", default="hillstone-thai-steak-noodle-salad")
    p.add_argument("--dessert", default="hillstone-five-nut-brownie")
    p.add_argument("--diet", default="standard")
    p.add_argument("--http-host", default="127.0.0.1")
    p.add_argument("--http-port", type=int, default=8080)
    p.add_argument("--udp-host", default="127.0.0.1")
    p.add_argument("--udp-port", type=int, default=5570)
    p.add_argument("--ws-port", type=int, default=8765)
    p.add_argument("--speed", type=float, default=18000.0)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    conn = init_db()

    in_menu = {r["slug"] for r in dishes_for(args.menu)} if args.menu else None

    def dinner_courses() -> list[tuple[str, str]]:
        if args.menu:
            return dinner_specs(args.menu)
        return [
            ("cocktail", args.cocktail),
            ("appetizer", args.appetizer),
            ("overnight_bread", args.bread),
            ("entree", args.entree),
            ("dessert", args.dessert),
        ]

    if args.command == "menus":
        for m in MENUS.values():
            print(f"{m['slug']:24} {m['inspired_by']} | {m['cuisine']} | {len(dishes_for(m['slug']))} dishes")
    elif args.command == "menu":
        print(render_menu_text(args.menu or "cheesecake-factory"))
    elif args.command == "standard":
        rep = get_standard_report(args.guests)
        if args.json:
            print(json.dumps(rep, indent=2))
        else:
            print(f"=== {rep['standard_id']} ({rep['target_household_size']} Pax) ===")
            print(f"Electrical: {rep['facility_utilities']['electrical_service']}")
            print(f"Ventilation: {rep['facility_utilities']['ventilation_cfr']}")
            for cap in rep["culinary_capabilities"]:
                print(f"\n{cap['domain']}")
                print(f"  Hardware: {cap['hardware_spec']}")
                print(f"  Status:   {cap['commercial_existence']}")
                print(f"  Bots:     {', '.join(cap['grababot_primitives'])}")
    elif args.command == "schedule":
        specs = dinner_courses()
        courses = [build_grababot_payload(conn, s, args.diet, r, guests=args.guests) for r, s in specs]
        sched = schedule_breaker_loads(courses, subpanel_amps=args.subpanel_amps)
        if args.json:
            print(json.dumps(sched, indent=2))
        else:
            print(f"=== 240V Subpanel Load-Shedding Schedule ({args.subpanel_amps}A Panel | NEC 80% Limit: {sched['nec_continuous_limit_amps']}A) ===")
            print(f"Peak L1: {sched['peak_leg_l1_amps']}A | Peak L2: {sched['peak_leg_l2_amps']}A | Shifted Loads: {sched['load_shed_events_shifted']} | Trip Risk: {sched['breaker_trip_risk']}")
            for w in sched["windows"]:
                print(f"  T-{w['t_minus_h']:02d}h: {w['total_watts']}W (L1={w['leg_l1_amps']}A, L2={w['leg_l2_amps']}A) | OK={w['within_nec_80pct_limit']}")
                for t in w["active_tasks"]:
                    shift_note = f" [SHIFTED from T-{t['load_shed_shifted_from_h']:02d}h]" if t["load_shed_shifted_from_h"] is not None else ""
                    print(f"    - [{t['course_role'].upper()}] {t['bot_action']} ({t['watts']}W){shift_note}")
    elif args.command == "pair":
        if args.all:
            rows = conn.execute(
                "SELECT slug, dish, category FROM recipes WHERE category != 'bar'"
            ).fetchall()
            print(json.dumps([recommend_pairing(s, d, c) for s, d, c in rows], indent=2))
        else:
            row = conn.execute(
                "SELECT slug, dish, category FROM recipes WHERE slug=?", (args.slug,)
            ).fetchone()
            if not row:
                raise SystemExit(f"Unknown slug: {args.slug}")
            print(json.dumps(recommend_pairing(row[0], row[1], row[2]), indent=2))
    elif args.command == "ticket":
        row = conn.execute(
            "SELECT concept, swaps_json FROM recipes WHERE slug=?", (args.slug,)
        ).fetchone()
        if not row:
            raise SystemExit(f"Unknown slug: {args.slug}")
        payload = build_grababot_payload(conn, args.slug, args.diet, guests=args.guests)
        html_p, pdf_p = write_station_ticket(
            payload, json.loads(row[1]), row[0],
            out_dir=Path(args.out_dir), export_pdf=args.pdf,
        )
        print(f"Generated station prep ticket HTML ({args.guests} guests): {html_p}")
        if pdf_p:
            print(f"Generated station prep ticket PDF:  {pdf_p}")
    elif args.command == "add":
        if args.json_file:
            recipe = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
        else:
            if not args.dish or not args.ingredients_json:
                raise SystemExit("Provide --json-file OR --slug, --dish, --ingredients-json")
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
            host=args.http_host, port=args.http_port,
            udp_host=args.udp_host, udp_port=args.udp_port,
            ws_port=args.ws_port, speed=args.speed,
        )
        return
    elif args.command == "gear":
        print(f"SophiesBakeries ({HOUSEHOLD_CAPACITY}-Pax) + GrabABot Full Gear:")
        for g in GEAR_MANIFEST:
            print(f"  - {g}")
    elif args.command in ("list", "bar", "appetizer", "dessert", "seasonal"):
        where = f"WHERE category='{args.command}'" if args.command != "list" else ""
        sql = f"SELECT category, concept, dish, menu_price_usd, home_cost_usd, lead_time_hours, slug FROM recipes {where}"
        for cat, c, d, m, h, lt, slug in conn.execute(sql):
            if in_menu is not None and slug not in in_menu:
                continue
            print(f"[{cat.upper()} | {c}] {d} ({lt}h): ${m:.2f} -> ${h:.2f} (save ${m-h:.2f})")
    elif args.command == "prep":
        row = conn.execute(
            "SELECT dish, ingredients_json, timeline_json, swaps_json FROM recipes WHERE slug=?",
            (args.slug,),
        ).fetchone()
        dish, raw_ing, tl, swaps = row[0], json.loads(row[1]), json.loads(row[2]), json.loads(row[3])
        ing = {k: round(v * max(1, args.guests), 2) for k, v in raw_ing.items()}
        nut = calculate_nutrition(ing, args.diet)
        print(f"=== {dish} | Guests: {args.guests} | Diet: {args.diet} ===")
        print(f"NUTRITION: {nut['calories_kcal']} kcal | P:{nut['protein_g']}g F:{nut['fat_g']}g C:{nut['carbs_g']}g")
        if args.diet != "standard":
            print(f"SWAP: {swaps[args.diet]}")
        for k, v in ing.items():
            print(f"  {k}: {v:g}g")
        for step in tl:
            print(f"  T-{step['t_minus_h']:02d}h [{step['bot_action']}]: {step['step']}")
    elif args.command == "nutrition":
        row = conn.execute(
            "SELECT dish, ingredients_json FROM recipes WHERE slug=?", (args.slug,)
        ).fetchone()
        ing = {k: round(v * max(1, args.guests), 2) for k, v in json.loads(row[1]).items()}
        out = {"slug": args.slug, "dish": row[0], "guests": args.guests, **calculate_nutrition(ing, args.diet)}
        print(json.dumps(out, indent=2))
    elif args.command == "cart":
        totals = defaultdict(float)
        dishes = []
        scale = max(1, args.guests)
        for dish, ing_json, slug in conn.execute("SELECT dish, ingredients_json, slug FROM recipes"):
            if in_menu is not None and slug not in in_menu:
                continue
            dishes.append(dish)
            for k, v in json.loads(ing_json).items():
                totals[k] += v * scale
        cart = build_grocery_cart(dict(totals), retailer=args.retailer, diet=args.diet, target_dishes=dishes)
        print(json.dumps(cart, indent=2))
    elif args.command == "shop":
        totals = defaultdict(float)
        scale = max(1, args.guests)
        for ing_json, slug in conn.execute("SELECT ingredients_json, slug FROM recipes"):
            if in_menu is not None and slug not in in_menu:
                continue
            for k, v in json.loads(ing_json).items():
                totals[k] += v * scale
        print(f"{MENUS[args.menu]['inspired_by'] if args.menu else 'Full Portfolio'} Shopping List ({args.guests} guests, grams):")
        for k, v in sorted(totals.items()):
            print(f"  {k}: {v:g}g")
    elif args.command == "grababot":
        print(json.dumps(build_grababot_payload(conn, args.slug, args.diet, guests=args.guests), indent=2))
    elif args.command == "stream":
        payload = build_grababot_payload(conn, args.slug, args.diet, guests=args.guests)
        stream_recipe(payload, udp_host=args.udp_host, udp_port=args.udp_port, ws_port=args.ws_port, speed=args.speed)
    elif args.command == "dinner":
        specs = dinner_courses()
        courses = [build_grababot_payload(conn, s, args.diet, r, guests=args.guests) for r, s in specs]
        m_tot = sum(c["menu_price_usd"] for c in courses)
        h_tot = sum(c["home_cost_usd"] for c in courses)
        kcal = sum(c["nutrition"]["calories_kcal"] for c in courses)
        prot = sum(c["nutrition"]["protein_g"] for c in courses)
        print(f"=== 5-Course Dinner ({args.guests} Guests) | Diet: {args.diet} ===")
        for c in courses:
            print(f"  [{c['course_role'].upper()}] {c['dish']} | ${c['menu_price_usd']:.2f} -> ${c['home_cost_usd']:.2f}")
        print(f"Totals: {kcal:.0f} kcal | {prot:.1f}g P | Menu ${m_tot:.2f} -> Home ${h_tot:.2f} (Saved ${m_tot - h_tot:.2f})")
        if args.tickets:
            meta = {}
            for _, s in specs:
                mr = conn.execute("SELECT concept, swaps_json FROM recipes WHERE slug=?", (s,)).fetchone()
                meta[s] = (mr[0], json.loads(mr[1]))
            printed = write_dinner_batch_tickets(courses, meta, out_dir=Path(args.out_dir), export_pdf=args.pdf)
            print(f"[TICKETS] Packet -> {printed['full_packet_html']}")
        if not args.dry_run:
            stream_dinner_batch(courses, udp_host=args.udp_host, udp_port=args.udp_port, ws_port=args.ws_port, speed=args.speed)
    conn.close()

if __name__ == "__main__":
    main()
