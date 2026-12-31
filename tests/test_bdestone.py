import unittest
from bdestone.cart import build_grocery_cart
from bdestone.catalog import GEAR_MANIFEST, RECIPES
from bdestone.cli import build_grababot_payload, init_db
from bdestone.nutrition import calculate_nutrition

class TestBDEStone(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = init_db()

    def tearDown(self) -> None:
        self.conn.close()

    def test_catalog_counts_and_savings(self) -> None:
        self.assertGreaterEqual(len(RECIPES), 20)
        self.assertGreaterEqual(len(GEAR_MANIFEST), 18)
        for r in RECIPES:
            self.assertLess(r["home_cost_usd"], r["menu_price_usd"])
            self.assertIn("gluten_free", r["swaps"])
            self.assertIn("dairy_free", r["swaps"])
            self.assertIn("high_protein", r["swaps"])

    def test_grababot_payload_structure(self) -> None:
        payload = build_grababot_payload(self.conn, "rd-kitchen-california-roll", "high_protein", "entree")
        self.assertEqual(payload["target_system"], "bcroner/GrabABot")
        self.assertEqual(payload["kitchen_standard"], "bcroner/SophiesBakeries-Entry-8Pax")
        self.assertEqual(payload["station"], "seasonal")
        self.assertTrue(len(payload["execution_schedule"]) >= 3)

    def test_categories_seeded(self) -> None:
        cats = {row[0] for row in self.conn.execute("SELECT DISTINCT category FROM recipes")}
        self.assertEqual(cats, {"kitchen", "bar", "appetizer", "dessert", "seasonal"})

class TestNutritionAndCart(unittest.TestCase):
    def test_nutrition_and_allergen_swaps(self) -> None:
        sample = {"usda_prime_ribeye_g": 400, "cultured_butter_g": 50, "high_extraction_bread_flour_g": 200}
        std = calculate_nutrition(sample, "standard")
        self.assertIn("dairy", std["allergens"])
        self.assertIn("gluten", std["allergens"])
        gf_df = calculate_nutrition(sample, "gluten_free")
        self.assertNotIn("gluten", gf_df["allergens"])

    def test_grocery_cart_exporter(self) -> None:
        cart = build_grocery_cart({"usda_prime_ribeye_g": 900, "fresh_valencia_orange_juice_g": 500}, retailer="erewhon")
        self.assertEqual(cart["retailer_id"], "erewhon")
        self.assertGreater(cart["estimated_cart_total_usd"], 0)
        self.assertEqual(len(cart["items"]), 2)

if __name__ == "__main__":
    unittest.main()

class TestCustomIngestionAndWeb(unittest.TestCase):
    def test_custom_recipe_persists_across_reseed(self) -> None:
        from pathlib import Path
        from bdestone.cli import add_custom_recipe, init_db
        tmp_db = Path("test_custom.sqlite")
        try:
            conn = init_db(tmp_db)
            add_custom_recipe(conn, {
                "slug": "brians-wagyu-tartare",
                "category": "appetizer",
                "concept": "BDEStone Reserve",
                "dish": "A5 Miyazaki Wagyu Tartare & Caviar",
                "menu_price_usd": 42.0,
                "home_cost_usd": 18.0,
                "ingredients_g": {"usda_prime_tenderloin_filet_g": 160, "pasture_egg_yolk_g": 20},
            })
            conn.close()
            conn2 = init_db(tmp_db)
            row = conn2.execute("SELECT dish, is_custom FROM recipes WHERE slug='brians-wagyu-tartare'").fetchone()
            conn2.close()
            self.assertEqual(row, ("A5 Miyazaki Wagyu Tartare & Caviar", 1))
        finally:
            tmp_db.unlink(missing_ok=True)

    def test_web_storefront_template(self) -> None:
        from bdestone.web import HTML_PAGE
        self.assertIn("BDEStoneRestaurants v1.0.0", HTML_PAGE)
        self.assertIn("/api/dinner", HTML_PAGE)

class TestSommelierPairings(unittest.TestCase):
    def test_pairing_recommendations_and_savings(self) -> None:
        from bdestone.pairings import recommend_pairing
        p = recommend_pairing("houstons-french-dip", "Famous French Dip", "kitchen")
        self.assertIn("Stag's Leap", p["wine_pairing"]["bottle"])
        self.assertEqual(p["recommended_bdestone_cocktail_slug"], "hillstone-the-knickerbocker-manhattan")
        self.assertGreater(p["flight_saved_usd"], 40.0)

class TestBatchDinnerTickets(unittest.TestCase):
    def test_dinner_batch_tickets_and_sommelier_card(self) -> None:
        import json, shutil
        from pathlib import Path
        from bdestone.cli import build_grababot_payload, init_db
        from bdestone.ticket import write_dinner_batch_tickets
        conn = init_db()
        specs = [
            ("cocktail", "honor-bar-frozen-screwdriver"),
            ("appetizer", "hillstone-wood-grilled-globe-artichoke"),
            ("overnight_bread", "sophies-bakery-overnight-brioche-cinnamon-roll"),
            ("entree", "houstons-french-dip"),
            ("dessert", "hillstone-five-nut-brownie"),
        ]
        courses = [build_grababot_payload(conn, s, "high_protein", r) for r, s in specs]
        meta = {}
        for _, s in specs:
            row = conn.execute("SELECT concept, swaps_json FROM recipes WHERE slug=?", (s,)).fetchone()
            meta[s] = (row[0], json.loads(row[1]))
        conn.close()
        out_dir = Path("test_dinner_tickets_tmp")
        try:
            res = write_dinner_batch_tickets(courses, meta, out_dir=out_dir, export_pdf=False)
            self.assertEqual(len(res["station_tickets"]), 5)
            card_text = Path(res["sommelier_card"]).read_text(encoding="utf-8")
            self.assertIn("Stag&#x27;s Leap", card_text)
            self.assertIn("20-Year Tawny Port", card_text)
            packet_text = Path(res["full_packet_html"]).read_text(encoding="utf-8")
            self.assertIn("page-break-after:always", packet_text)
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)

class TestSophiesBakeries8PersonStandard(unittest.TestCase):
    def test_all_catalog_primitives_covered(self) -> None:
        from bdestone.catalog import RECIPES
        from bdestone.standard import HOUSEHOLD_CAPACITY, get_standard_report
        rep = get_standard_report(8)
        self.assertEqual(rep["target_household_size"], HOUSEHOLD_CAPACITY)
        covered = {
            p for cap in rep["culinary_capabilities"]
            for p in cap["grababot_primitives"]
        }
        for r in RECIPES:
            for step in r["overnight_timeline"]:
                self.assertIn(step["bot_action"], covered)

    def test_8_guest_scaling(self) -> None:
        from bdestone.cli import build_grababot_payload, init_db
        conn = init_db()
        p1 = build_grababot_payload(conn, "houstons-french-dip", "standard", guests=1)
        p8 = build_grababot_payload(conn, "houstons-french-dip", "standard", guests=8)
        conn.close()
        self.assertEqual(p8["menu_price_usd"], round(p1["menu_price_usd"] * 8, 2))
        self.assertEqual(
            p8["ingredients_g"]["usda_prime_ribeye_roast_g"],
            p1["ingredients_g"]["usda_prime_ribeye_roast_g"] * 8,
        )

class TestBreakerLoadScheduler(unittest.TestCase):
    def test_load_shedding_prevents_subpanel_overload(self) -> None:
        from bdestone.cli import build_grababot_payload, init_db
        from bdestone.scheduler import schedule_breaker_loads
        conn = init_db()
        specs = [
            ("cocktail", "honor-bar-frozen-screwdriver"),
            ("appetizer", "hillstone-wood-grilled-globe-artichoke"),
            ("overnight_bread", "sophies-bakery-overnight-brioche-cinnamon-roll"),
            ("entree", "houstons-french-dip"),
            ("dessert", "hillstone-five-nut-brownie"),
        ]
        courses = [build_grababot_payload(conn, s, "standard", r, guests=8) for r, s in specs]
        conn.close()
        tight = schedule_breaker_loads(courses, subpanel_amps=40)
        self.assertGreaterEqual(tight["load_shed_events_shifted"], 1)
        normal = schedule_breaker_loads(courses, subpanel_amps=100)
        self.assertFalse(normal["breaker_trip_risk"])
