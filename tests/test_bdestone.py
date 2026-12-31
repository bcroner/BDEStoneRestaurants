import json
import unittest
from bdestone.catalog import APPETIZERS, BEVERAGES, DESSERTS, GEAR_MANIFEST, RECIPES
from bdestone.cli import build_grababot_payload, init_db

class TestBDEStone(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = init_db()

    def test_catalog_counts_and_savings(self) -> None:
        self.assertGreaterEqual(len(RECIPES), 17)
        self.assertGreaterEqual(len(GEAR_MANIFEST), 16)
        for r in RECIPES:
            self.assertLess(r["home_cost_usd"], r["menu_price_usd"])
            self.assertIn("gluten_free", r["swaps"])
            self.assertIn("dairy_free", r["swaps"])
            self.assertIn("high_protein", r["swaps"])

    def test_grababot_payload_structure(self) -> None:
        payload = build_grababot_payload(self.conn, "houstons-french-dip", "high_protein", "entree")
        self.assertEqual(payload["target_system"], "bcroner/GrabABot")
        self.assertEqual(payload["kitchen_standard"], "bcroner/SophiesBakeries-Entry")
        self.assertEqual(payload["station"], "kitchen")
        self.assertTrue(len(payload["execution_schedule"]) >= 4)

    def test_categories_seeded(self) -> None:
        cats = {row[0] for row in self.conn.execute("SELECT DISTINCT category FROM recipes")}
        self.assertEqual(cats, {"kitchen", "bar", "appetizer", "dessert"})

if __name__ == "__main__":
    unittest.main()
