# Adding a menu

Add to a `.menu` file in `src/bdestone/menus/`, or create a new one. No Python needed.

```
@ my-grill | My Grill | American
+ k | Grilled Salmon with Lemon Butter | 29
salmon 190, butter 15, lemon_juice 8, asparagus 90
2 dry_brine Salt the salmon and chill uncovered
0 char_grill Grill to 52C core, or 63C; finish with lemon butter
```

- `@` starts a menu: order code, the restaurant that inspired it, cuisine.
- `+` starts a dish: category, title, menu price. Categories are `a` appetizer, `k` main, `s` sushi and seasonal, `d` dessert, `b` bar.
- The next line lists ingredients in grams **for one guest**. `--guests` scales it.
- Each step is hours before serving, a robot action, then the instruction. List them earliest first.

Order code, home cost, lead time, gear, diet swaps, allergens and drink pairing are worked out for you.

Give each menu at least one appetizer, two mains, one dessert and one drink so `bdestone dinner --menu` works.

**New ingredient?** Add a row to `src/bdestone/ingredients.tsv`. If it contains gluten or dairy, also add a substitute in `ingredients.py`.

**New robot action?** Add it to `ACTION_GEAR` in `scheduler.py` and to a `grababot_primitives` list in `standard.py`.

Then rebuild the menu pages and run the tests:

```bash
python -m bdestone.menu_docs
PYTHONPATH=src python -m unittest discover -s tests
```

Use your own dish names and instructions. Do not copy a restaurant's menu text, trademarked dish names or logos.
