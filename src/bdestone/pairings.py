from typing import Any
from .catalog import BEVERAGES, RECIPES_BY_SLUG

PAIRING_MATRIX: dict[str, dict[str, Any]] = {
    "houstons-french-dip": {
        "wine": {
            "bottle": "Stag's Leap Wine Cellars Artemis Cabernet Sauvignon (Napa Valley)",
            "serving_temp_c": 17,
            "steakhouse_glass_usd": 42.00,
            "home_pour_usd": 14.50,
            "notes": "Cassis, graphite, and velvety Rutherford/Stags Leap tannins cut rich marrow au jus.",
        },
        "whiskey": {
            "pour": "Weller Full Proof Kentucky Straight Bourbon (114 Proof)",
            "serving_style": "Neat in Glencairn",
            "steakhouse_pour_usd": 38.00,
            "home_pour_usd": 9.00,
            "notes": "Caramelized oak and dark cherry amplify horseradish cream and roasted prime rib.",
        },
        "cocktail_slug": "hillstone-the-knickerbocker-manhattan",
    },
    "hillstone-hawaiian-ribeye-garlic-toast": {
        "wine": {
            "bottle": "Paso Robles Reserve Cabernet Sauvignon (Adelaida District)",
            "serving_temp_c": 17,
            "steakhouse_glass_usd": 36.00,
            "home_pour_usd": 9.80,
            "notes": "Ripe blackberry and baking spice balance the sweet-savory pineapple-tamari-ginger glaze.",
        },
        "whiskey": {
            "pour": "Redbreast 12 Year Cask Strength Single Pot Still Irish Whiskey",
            "serving_style": "Single large crystal sphere",
            "steakhouse_pour_usd": 34.00,
            "home_pour_usd": 10.50,
            "notes": "Toasted wood, grilled pineapple, and ginger spice mirror the ribeye marinade.",
        },
        "cocktail_slug": "honor-bar-rosie-paloma-highball",
    },
    "rutherford-grill-prime-rib-iron-skillet": {
        "wine": {
            "bottle": "Rutherford Estate Cabernet Sauvignon (Napa Valley Dust)",
            "serving_temp_c": 17,
            "steakhouse_glass_usd": 45.00,
            "home_pour_usd": 15.00,
            "notes": "Signature cocoa-dust minerality locks onto white-oak smoke and aged white cheddar potato.",
        },
        "whiskey": {
            "pour": "Elijah Craig Barrel Proof 12 Year Bourbon",
            "serving_style": "Neat with 3 drops filtered water",
            "steakhouse_pour_usd": 36.00,
            "home_pour_usd": 8.75,
            "notes": "Charred oak smoke and cracked black pepper match the 90s infrared crust.",
        },
        "cocktail_slug": "hillstone-the-knickerbocker-manhattan",
    },
    "honor-bar-ding-crispy-chicken": {
        "wine": {
            "bottle": "Brut Champagne Grand Cru (100% Chardonnay Blanc de Blancs)",
            "serving_temp_c": 8,
            "steakhouse_glass_usd": 34.00,
            "home_pour_usd": 9.50,
            "notes": "High-acid brioche bubbles scrub the palate between crisp potato-starch crust and honey slaw.",
        },
        "whiskey": {
            "pour": "Michter's US*1 Barrel Strength Kentucky Straight Rye",
            "serving_style": "Neat",
            "steakhouse_pour_usd": 35.00,
            "home_pour_usd": 11.00,
            "notes": "Peppery rye spice cuts through cultured butter brioche and buttermilk brine.",
        },
        "cocktail_slug": "honor-bar-frozen-screwdriver",
    },
    "bandera-cornbread-macho-salad": {
        "wine": {
            "bottle": "Sonoma Coast Estate Chardonnay (Lightly Oaked)",
            "serving_temp_c": 11,
            "steakhouse_glass_usd": 28.00,
            "home_pour_usd": 8.20,
            "notes": "Toasted hazelnut and Meyer lemon acidity bridge brown-butter cornbread, dates, and goat cheese.",
        },
        "whiskey": {
            "pour": "High West Rendezvous Straight Rye Whiskey",
            "serving_style": "Large rock",
            "steakhouse_pour_usd": 26.00,
            "home_pour_usd": 7.50,
            "notes": "Sweet corn mash and dried fruit echo Medjool dates and serrano heat.",
        },
        "cocktail_slug": "honor-bar-rosie-paloma-highball",
    },
    "rd-gulfstream-jumbo-lump-crab-cake": {
        "wine": {
            "bottle": "Chablis Premier Cru Montmains (Burgundy)",
            "serving_temp_c": 9,
            "steakhouse_glass_usd": 36.00,
            "home_pour_usd": 11.20,
            "notes": "Crushed oyster-shell salinity elevates sweet colossal jumbo lump crab and miso-kale.",
        },
        "whiskey": {
            "pour": "Hibiki Japanese Harmony Blended Whisky",
            "serving_style": "Highball or neat",
            "steakhouse_pour_usd": 34.00,
            "home_pour_usd": 9.80,
            "notes": "Delicate white-oak floral notes never overpower sweet crab meat.",
        },
        "cocktail_slug": "rd-kitchen-apple-martini",
    },
    "hillstone-thai-steak-noodle-salad": {
        "wine": {
            "bottle": "Alsace Grand Cru Riesling (Off-Dry Kabinett Style)",
            "serving_temp_c": 8,
            "steakhouse_glass_usd": 27.00,
            "home_pour_usd": 7.90,
            "notes": "Electric lime zest and slight residual sweetness tame red-boat fish sauce and Thai basil.",
        },
        "whiskey": {
            "pour": "Nikka From The Barrel Japanese Whisky",
            "serving_style": "Chilled neat",
            "steakhouse_pour_usd": 30.00,
            "home_pour_usd": 8.50,
            "notes": "Vibrant citrus peel and spice complement mango, mint, and chargrilled tenderloin.",
        },
        "cocktail_slug": "honor-bar-rosie-paloma-highball",
    },
    "hillstone-five-nut-brownie": {
        "wine": {
            "bottle": "20-Year Tawny Port (Douro Valley)",
            "serving_temp_c": 14,
            "steakhouse_glass_usd": 26.00,
            "home_pour_usd": 7.40,
            "notes": "Roasted walnut, fig, and caramel mirror all five toasted nuts and 70% Valrhona chocolate.",
        },
        "whiskey": {
            "pour": "Booker's Uncut & Unfiltered Small Batch Bourbon",
            "serving_style": "Neat alongside vanilla bean ice cream",
            "steakhouse_pour_usd": 32.00,
            "home_pour_usd": 9.20,
            "notes": "Intense roasted pecan, vanilla bean, and dark cocoa notes melt into warm brownie.",
        },
        "cocktail_slug": "hillstone-espresso-martini",
    },
    "gulfstream-key-lime-pie": {
        "wine": {
            "bottle": "Sauternes Premier Cru Classé (Bordeaux)",
            "serving_temp_c": 8,
            "steakhouse_glass_usd": 32.00,
            "home_pour_usd": 9.60,
            "notes": "Honeysuckle, apricot, and bright botrytis acidity balance tart Florida key lime custard.",
        },
        "whiskey": {
            "pour": "Glenmorangie Nectar d'Or Sauternes Cask Finish Single Malt",
            "serving_style": "Neat",
            "steakhouse_pour_usd": 29.00,
            "home_pour_usd": 8.40,
            "notes": "Lemon tart, toasted graham crust, and vanilla cream align directly with the pie.",
        },
        "cocktail_slug": "honor-bar-frozen-screwdriver",
    },
    "houstons-hot-fudge-sundae": {
        "wine": {
            "bottle": "Banyuls Grand Cru Grenache Noir (Roussillon)",
            "serving_temp_c": 13,
            "steakhouse_glass_usd": 25.00,
            "home_pour_usd": 7.10,
            "notes": "Purpose-built French fortified red engineered specifically for dark chocolate hot fudge.",
        },
        "whiskey": {
            "pour": "Woodford Reserve Double Oaked Bourbon",
            "serving_style": "Neat",
            "steakhouse_pour_usd": 24.00,
            "home_pour_usd": 6.50,
            "notes": "Heavy toasted-marshmallows, maple candied pecans, and dark fudge synergy.",
        },
        "cocktail_slug": "hillstone-espresso-martini",
    },
}

DEFAULT_PAIRING: dict[str, Any] = {
    "wine": {
        "bottle": "Stag's Leap Estate Cabernet Sauvignon or Brut Champagne",
        "serving_temp_c": 14,
        "steakhouse_glass_usd": 32.00,
        "home_pour_usd": 9.50,
        "notes": "Balanced structure and crisp acidity tailored for scratch savory and pastry courses.",
    },
    "whiskey": {
        "pour": "Eagle Rare 10 Year Kentucky Straight Bourbon",
        "serving_style": "Neat or large crystal cube",
        "steakhouse_pour_usd": 26.00,
        "home_pour_usd": 6.80,
        "notes": "Toasted almond, honey, and balanced oak finish.",
    },
    "cocktail_slug": "hillstone-espresso-martini",
}

# Pairings for the menu-file dishes, chosen by style (see menus/__init__.py).
# wine, serving C, restaurant glass USD, home pour USD, note | whiskey, style, restaurant, home, note
_STYLES: dict[str, tuple[tuple[str, int, float, float, str], tuple[str, str, float, float, str]]] = {
    "red_meat": (("Napa or Paso Robles Cabernet Sauvignon", 17, 22.0, 7.0, "Firm tannin against fat, salt and char."),
                 ("Small-batch Kentucky bourbon", "Neat", 18.0, 4.5, "Caramel and oak echo the crust.")),
    "poultry": (("Lightly oaked Chardonnay", 11, 16.0, 4.5, "Enough body for pan sauces, enough acid for butter."),
                ("Wheated bourbon", "Large rock", 16.0, 4.0, "Soft and slightly sweet; stays behind the dish.")),
    "pork": (("Dry Riesling or Oregon Pinot Noir", 13, 17.0, 5.0, "Fruit and acid cut glaze and smoke."),
             ("High-rye bourbon", "Neat", 17.0, 4.5, "Spice lifts a sweet glaze.")),
    "seafood": (("Sancerre or Chablis", 9, 18.0, 5.5, "Mineral, high-acid and unoaked."),
                ("Japanese blended whisky", "Highball", 18.0, 5.0, "Light enough not to flatten fish.")),
    "spicy": (("Off-dry Riesling", 8, 15.0, 4.0, "Low alcohol and a little sugar calm chili heat."),
              ("Irish single pot still", "Highball", 16.0, 4.5, "Creamy texture, gentle spice.")),
    "tomato": (("Chianti Classico", 16, 16.0, 4.5, "Sangiovese acidity matches tomato."),
               ("Rye whiskey", "Large rock", 16.0, 4.0, "Dry spice against sweet tomato.")),
    "vegetable": (("Dry rose or Gruner Veltliner", 9, 15.0, 4.0, "Herbal and crisp with greens and cheese."),
                  ("Lowland single malt", "Neat", 17.0, 5.0, "Grassy and light.")),
    "dessert": (("Late-harvest Riesling or tawny port", 10, 15.0, 4.0, "Must be sweeter than the plate."),
                ("Sherry-cask single malt", "Neat", 19.0, 6.0, "Dried fruit and nut with chocolate, caramel and custard.")),
    "bar": (("Brut sparkling wine", 7, 15.0, 4.0, "A drier second round."),
            ("Bourbon", "Neat", 15.0, 4.0, "If the table is moving on to whiskey.")),
}

def _style_pairing(slug: str) -> dict[str, Any] | None:
    recipe = RECIPES_BY_SLUG.get(slug)
    if recipe is None or "pairing_style" not in recipe:
        return None
    wine, whiskey = _STYLES[recipe["pairing_style"]]
    cocktail = next(b["slug"] for b in BEVERAGES if b["menu"] == recipe["menu"])
    return {
        "wine": dict(zip(("bottle", "serving_temp_c", "steakhouse_glass_usd", "home_pour_usd", "notes"), wine)),
        "whiskey": dict(zip(("pour", "serving_style", "steakhouse_pour_usd", "home_pour_usd", "notes"), whiskey)),
        "cocktail_slug": cocktail,
    }

def recommend_pairing(slug: str, dish: str, category: str) -> dict[str, Any]:
    spec = PAIRING_MATRIX.get(slug) or _style_pairing(slug) or DEFAULT_PAIRING
    wine = spec["wine"]
    whiskey = spec["whiskey"]
    total_menu = wine["steakhouse_glass_usd"] + whiskey["steakhouse_pour_usd"]
    total_home = wine["home_pour_usd"] + whiskey["home_pour_usd"]
    return {
        "slug": slug,
        "dish": dish,
        "category": category,
        "wine_pairing": wine,
        "whiskey_pairing": whiskey,
        "recommended_bdestone_cocktail_slug": spec["cocktail_slug"],
        "flight_menu_usd": round(total_menu, 2),
        "flight_home_usd": round(total_home, 2),
        "flight_saved_usd": round(total_menu - total_home, 2),
    }
