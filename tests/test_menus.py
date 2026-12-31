import unittest
from pathlib import Path

from bdestone.cart import build_grocery_cart
from bdestone.catalog import MENUS, RECIPES, RECIPES_BY_SLUG, dinner_specs, dishes_for
from bdestone.cli import build_grababot_payload, init_db
from bdestone.ingredients import AISLES, ALLERGENS, DAIRY_FREE_SUBS, GLUTEN_FREE_SUBS, INGREDIENTS
from bdestone.menu_docs import all_pages
from bdestone.menus import MENU_RECIPES, parse_menu_text
from bdestone.nutrition import calculate_nutrition
from bdestone.pairings import recommend_pairing
from bdestone.scheduler import APPLIANCE_LOADS, schedule_breaker_loads


def steps_text(recipe: dict) -> str:
    return " ".join(s["step"] for s in recipe["overnight_timeline"])


class TestMenuFiles(unittest.TestCase):
    def test_slugs_unique(self) -> None:
        self.assertGreaterEqual(len(MENUS), 51)
        self.assertEqual(len(RECIPES), len(RECIPES_BY_SLUG))

    def test_every_menu_makes_a_full_dinner(self) -> None:
        for menu in MENUS:
            slugs = [s for _, s in dinner_specs(menu)]
            self.assertEqual(len(set(slugs)), 5, menu)
            self.assertTrue(all(RECIPES_BY_SLUG[s]["menu"] == menu for s in slugs))

    def test_timelines_run_forward_to_service(self) -> None:
        for r in MENU_RECIPES:
            hours = [s["t_minus_h"] for s in r["overnight_timeline"]]
            self.assertEqual(hours, sorted(hours, reverse=True), r["slug"])
            self.assertEqual(hours[-1], 0, r["slug"])
            self.assertEqual(r["lead_time_hours"], hours[0])

    def test_poultry_and_ground_meat_state_safe_temperatures(self) -> None:
        poultry = {"chicken_breast_g", "chicken_thigh_g", "chicken_wing_g", "half_chicken_g", "ground_chicken_g"}
        ground = {"ground_beef_g", "ground_pork_g", "ground_bison_g", "italian_sausage_g"}
        for r in MENU_RECIPES:
            keys = r["ingredients_g"].keys()
            if keys & poultry:
                self.assertIn("74C", steps_text(r), r["slug"])
            if keys & ground:
                self.assertRegex(steps_text(r), "7[14]C", r["slug"])

    def test_errors_name_the_line(self) -> None:
        bad = "@ x | X | American\n+ k | Dish | 10\nunobtainium 5\n0 char_grill Cook"
        with self.assertRaisesRegex(ValueError, "x.menu:3: unknown ingredient"):
            parse_menu_text(bad, "x.menu")

    def test_generated_pages_are_current(self) -> None:
        out = Path(__file__).parent.parent / "docs" / "menus"
        for name, text in all_pages().items():
            self.assertEqual((out / name).read_text(encoding="utf-8"), text, f"{name}: run python -m bdestone.menu_docs")


class TestIngredients(unittest.TestCase):
    def test_rows_are_valid_and_have_substitutes(self) -> None:
        for name, row in INGREDIENTS.items():
            self.assertIn(row.aisle, AISLES, name)
            self.assertLessEqual(set(row.allergens), ALLERGENS, name)
            self.assertLessEqual(row.protein + row.fat + row.carbs, 101, name)
            if "gluten" in row.allergens:
                self.assertIn(name, GLUTEN_FREE_SUBS)
            if "dairy" in row.allergens:
                self.assertIn(name, DAIRY_FREE_SUBS)

    def test_allergens_reach_the_payload(self) -> None:
        conn = init_db()
        p = build_grababot_payload(conn, "cheesecake-factory-miso-glazed-salmon", "standard")
        conn.close()
        self.assertEqual(p["nutrition"]["allergens"], ["dairy", "fish", "soy"])

    def test_keyword_fallback_uses_most_specific_match(self) -> None:
        self.assertEqual(calculate_nutrition({"cultured_buttermilk_g": 100})["calories_kcal"], 40.0)
        self.assertEqual(calculate_nutrition({"koshihikari_sushi_rice_g": 100})["calories_kcal"], 130.0)
        self.assertEqual(calculate_nutrition({"fresh_key_lime_juice_g": 100})["calories_kcal"], 45.0)
        self.assertEqual(calculate_nutrition({"filtered_ice_cubes_g": 100, "ice_g": 50})["calories_kcal"], 0)

    def test_cart_applies_diet_substitutes(self) -> None:
        items = build_grocery_cart({"pasta_g": 100, "ice_g": 100}, diet="gluten_free")["items"]
        self.assertEqual([i["sku_query"] for i in items], ["Gluten-Free Pasta"])


class TestMenuDinner(unittest.TestCase):
    def test_all_menus_schedule_and_pair(self) -> None:
        conn = init_db()
        for menu in MENUS:
            courses = [build_grababot_payload(conn, s, "standard", r, guests=8) for r, s in dinner_specs(menu)]
            self.assertTrue(schedule_breaker_loads(courses)["windows"])
        conn.close()
        for r in MENU_RECIPES:
            self.assertLessEqual(set(r["gear"]) - {"japanese-bartending-mixology-set"}, set(APPLIANCE_LOADS), r["slug"])
            cocktail = recommend_pairing(r["slug"], r["dish"], "kitchen")["recommended_bdestone_cocktail_slug"]
            self.assertIn(cocktail, {d["slug"] for d in dishes_for(r["menu"])})


if __name__ == "__main__":
    unittest.main()
