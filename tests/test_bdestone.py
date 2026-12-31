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
        self.assertEqual(payload["kitchen_standard"], "bcroner/SophiesBakeries-Entry")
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
